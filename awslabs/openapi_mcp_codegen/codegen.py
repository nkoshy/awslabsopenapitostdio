# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Code generator for creating MCP servers from OpenAPI specifications."""

import re
from awslabs.openapi_mcp_codegen import logger
from pathlib import Path
from typing import Any, Dict, List, Optional


class MCPCodeGenerator:
    """Generator for creating MCP server code from OpenAPI specifications."""

    def __init__(self, openapi_spec: Dict[str, Any], api_name: str, api_base_url: str):
        """Initialize the code generator.

        Args:
            openapi_spec: The OpenAPI specification
            api_name: Name of the API
            api_base_url: Base URL of the API

        """
        self.spec = openapi_spec
        self.api_name = api_name
        self.api_base_url = api_base_url
        self.generated_files = []

    def generate_python_server(self, output_dir: str) -> List[str]:
        """Generate a Python MCP server from the OpenAPI specification.

        Args:
            output_dir: Directory to write generated files

        Returns:
            List[str]: List of generated file paths

        """
        logger.info(f'Generating Python MCP server for {self.api_name}')

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Generate main server file
        server_file = self._generate_server_file(output_path)
        self.generated_files.append(server_file)

        # Generate types file
        types_file = self._generate_types_file(output_path)
        self.generated_files.append(types_file)

        # Generate README
        readme_file = self._generate_readme(output_path)
        self.generated_files.append(readme_file)

        # Generate requirements
        requirements_file = self._generate_requirements(output_path)
        self.generated_files.append(requirements_file)

        logger.info(f'Generated {len(self.generated_files)} files in {output_dir}')

        return self.generated_files

    def _generate_server_file(self, output_path: Path) -> str:
        """Generate the main server Python file.

        Args:
            output_path: Output directory path

        Returns:
            str: Path to generated file

        """
        logger.debug('Generating server file')

        # Extract paths and operations
        paths = self.spec.get('paths', {})
        operations = []

        for path, path_item in paths.items():
            for method in ['get', 'post', 'put', 'patch', 'delete']:
                if method in path_item:
                    operation = path_item[method]
                    operation_id = operation.get(
                        'operationId', f'{method}_{path.replace("/", "_").strip("_")}'
                    )
                    operations.append(
                        {
                            'method': method,
                            'path': path,
                            'operation_id': operation_id,
                            'summary': operation.get('summary', ''),
                            'description': operation.get('description', ''),
                            'parameters': operation.get('parameters', []),
                            'request_body': operation.get('requestBody'),
                            'responses': operation.get('responses', {}),
                        }
                    )

        # Generate server code
        code = self._generate_server_code(operations)

        # Write to file
        server_file = output_path / 'server.py'
        server_file.write_text(code)

        logger.info(f'Generated server file: {server_file}')
        return str(server_file)

    def _generate_server_code(self, operations: List[Dict[str, Any]]) -> str:
        """Generate the server Python code.

        Args:
            operations: List of API operations

        Returns:
            str: Generated Python code

        """
        # Generate tool functions
        tool_functions = []
        for op in operations:
            tool_func = self._generate_tool_function(op)
            tool_functions.append(tool_func)

        tools_code = '\n\n'.join(tool_functions)

        # Get API title and description
        api_title = self.spec.get('info', {}).get('title', self.api_name)
        api_description = self.spec.get('info', {}).get(
            'description', f'MCP server for {api_title}'
        )

        code = f'''"""
Generated MCP Server for {api_title}

{api_description}

This file was automatically generated from an OpenAPI specification.
"""

import httpx
from fastmcp import FastMCP
from typing import Any, Dict, Optional

# Create the MCP server
mcp = FastMCP(
    name="{self._sanitize_name(api_title)}",
    instructions="{api_description[:200]}",
)

# API Configuration
API_BASE_URL = "{self.api_base_url}"

# Create HTTP client with connection pooling
client = httpx.Client(
    base_url=API_BASE_URL,
    timeout=30.0,
    limits=httpx.Limits(max_connections=100, max_keepalive_connections=20),
)


{tools_code}


if __name__ == "__main__":
    # Run the server
    mcp.run()
'''

        return code

    def _generate_tool_function(self, operation: Dict[str, Any]) -> str:
        """Generate a tool function for an API operation.

        Args:
            operation: Operation details

        Returns:
            str: Generated function code

        """
        op_id = operation['operation_id']
        method = operation['method'].upper()
        path = operation['path']
        summary = operation.get('summary', '')
        description = operation.get('description', summary)
        parameters = operation.get('parameters', [])

        # Generate function parameters
        func_params = []
        param_docs = []

        # Path parameters
        path_params = [p for p in parameters if p.get('in') == 'path']
        for param in path_params:
            param_name = param['name']
            param_type = self._map_openapi_type_to_python(param.get('schema', {}))
            required = param.get('required', False)
            param_desc = param.get('description', '')

            if required:
                func_params.append(f'{param_name}: {param_type}')
            else:
                func_params.append(f'{param_name}: Optional[{param_type}] = None')

            param_docs.append(f'        {param_name}: {param_desc}')

        # Query parameters
        query_params = [p for p in parameters if p.get('in') == 'query']
        for param in query_params:
            param_name = param['name']
            param_type = self._map_openapi_type_to_python(param.get('schema', {}))
            required = param.get('required', False)
            param_desc = param.get('description', '')

            if required:
                func_params.append(f'{param_name}: {param_type}')
            else:
                func_params.append(f'{param_name}: Optional[{param_type}] = None')

            param_docs.append(f'        {param_name}: {param_desc}')

        # Request body
        if operation.get('request_body'):
            func_params.append('body: Optional[Dict[str, Any]] = None')
            param_docs.append('        body: Request body data')

        func_params_str = ', '.join(func_params) if func_params else ''
        param_docs_str = '\n'.join(param_docs) if param_docs else '        None'

        # Build the function
        func_name = self._sanitize_function_name(op_id)

        # Build query params dict
        query_params_code = ''
        if query_params:
            query_param_names = [p['name'] for p in query_params]
            query_params_code = f'''
    # Build query parameters
    params = {{}}
'''
            for pname in query_param_names:
                query_params_code += f'''    if {pname} is not None:
        params['{pname}'] = {pname}
'''

        # Build path with parameters
        path_with_params = path
        for param in path_params:
            pname = param['name']
            path_with_params = path_with_params.replace(f'{{{pname}}}', f'{{{pname}}}')

        # Build request code
        if method in ['GET', 'DELETE']:
            request_code = f'''
    # Make API request{query_params_code}
    response = client.{method.lower()}(
        f"{path_with_params}"{', params=params' if query_params else ''}
    )
    response.raise_for_status()
    return response.json()
'''
        else:
            request_code = f'''
    # Make API request{query_params_code}
    response = client.{method.lower()}(
        f"{path_with_params}",
        json=body{', params=params' if query_params else ''}
    )
    response.raise_for_status()
    return response.json()
'''

        code = f'''@mcp.tool()
def {func_name}({func_params_str}) -> Dict[str, Any]:
    """{summary}

    {description}

    Args:
{param_docs_str}

    Returns:
        Dict[str, Any]: API response
    """{request_code}'''

        return code

    def _generate_types_file(self, output_path: Path) -> str:
        """Generate types/models file.

        Args:
            output_path: Output directory path

        Returns:
            str: Path to generated file

        """
        logger.debug('Generating types file')

        # Extract schemas from components
        schemas = self.spec.get('components', {}).get('schemas', {})

        if not schemas:
            # Create empty types file
            code = '''"""
Type definitions for the API.

This file was automatically generated from an OpenAPI specification.
"""

from typing import Any, Dict, List, Optional

# Add custom types here as needed
'''
        else:
            # Generate Pydantic models
            models = []
            for schema_name, schema in schemas.items():
                model_code = self._generate_pydantic_model(schema_name, schema)
                models.append(model_code)

            models_code = '\n\n'.join(models)

            code = f'''"""
Type definitions for the API.

This file was automatically generated from an OpenAPI specification.
"""

from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional


{models_code}
'''

        types_file = output_path / 'types.py'
        types_file.write_text(code)

        logger.info(f'Generated types file: {types_file}')
        return str(types_file)

    def _generate_pydantic_model(self, name: str, schema: Dict[str, Any]) -> str:
        """Generate a Pydantic model from a schema.

        Args:
            name: Model name
            schema: Schema definition

        Returns:
            str: Generated model code

        """
        properties = schema.get('properties', {})
        required = schema.get('required', [])
        description = schema.get('description', '')

        fields = []
        for prop_name, prop_schema in properties.items():
            prop_type = self._map_openapi_type_to_python(prop_schema)
            prop_desc = prop_schema.get('description', '')
            is_required = prop_name in required

            if is_required:
                field_def = f"    {prop_name}: {prop_type} = Field(..., description='{prop_desc}')"
            else:
                field_def = (
                    f"    {prop_name}: Optional[{prop_type}] = Field(None, description='{prop_desc}')"
                )

            fields.append(field_def)

        fields_code = '\n'.join(fields) if fields else '    pass'

        code = f'''class {name}(BaseModel):
    """{description}"""
{fields_code}
'''

        return code

    def _generate_readme(self, output_path: Path) -> str:
        """Generate README file.

        Args:
            output_path: Output directory path

        Returns:
            str: Path to generated file

        """
        api_title = self.spec.get('info', {}).get('title', self.api_name)
        api_description = self.spec.get('info', {}).get('description', '')
        api_version = self.spec.get('info', {}).get('version', '1.0.0')

        content = f'''# {api_title} MCP Server

{api_description}

**Version:** {api_version}

## Overview

This MCP server was automatically generated from an OpenAPI specification for {api_title}.

## Installation

1. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Running the Server

```bash
python server.py
```

### Configuration

Set the API base URL if different from the default:

```python
# In server.py
API_BASE_URL = "{self.api_base_url}"
```

### Adding Authentication

To add authentication, modify the `client` initialization in `server.py`:

```python
# Bearer token
client = httpx.Client(
    base_url=API_BASE_URL,
    headers={{"Authorization": "Bearer YOUR_TOKEN"}},
    timeout=30.0,
)

# API Key
client = httpx.Client(
    base_url=API_BASE_URL,
    headers={{"X-API-Key": "YOUR_API_KEY"}},
    timeout=30.0,
)
```

## API Operations

This server exposes the following operations:

'''

        # List operations
        paths = self.spec.get('paths', {})
        for path, path_item in paths.items():
            for method in ['get', 'post', 'put', 'patch', 'delete']:
                if method in path_item:
                    operation = path_item[method]
                    op_id = operation.get('operationId', f'{method}_{path}')
                    summary = operation.get('summary', '')
                    content += f'- `{op_id}`: {summary}\n'

        content += '''
## Development

### Project Structure

- `server.py` - Main MCP server implementation
- `types.py` - Type definitions and models
- `requirements.txt` - Python dependencies

### Extending the Server

You can extend the generated server by:

1. Adding custom tools in `server.py`
2. Adding authentication logic
3. Adding error handling and validation
4. Adding logging and monitoring

## License

See the original API documentation for licensing information.
'''

        readme_file = output_path / 'README.md'
        readme_file.write_text(content)

        logger.info(f'Generated README: {readme_file}')
        return str(readme_file)

    def _generate_requirements(self, output_path: Path) -> str:
        """Generate requirements.txt file.

        Args:
            output_path: Output directory path

        Returns:
            str: Path to generated file

        """
        content = '''# Generated MCP Server Requirements
fastmcp>=2.10.2
httpx>=0.28.1
pydantic>=2.11.7
'''

        requirements_file = output_path / 'requirements.txt'
        requirements_file.write_text(content)

        logger.info(f'Generated requirements: {requirements_file}')
        return str(requirements_file)

    def _sanitize_name(self, name: str) -> str:
        """Sanitize a name for use as an identifier.

        Args:
            name: Input name

        Returns:
            str: Sanitized name

        """
        # Remove special characters and spaces
        sanitized = re.sub(r'[^a-zA-Z0-9_]', '_', name)
        # Remove leading digits
        sanitized = re.sub(r'^[0-9]+', '', sanitized)
        return sanitized.lower()

    def _sanitize_function_name(self, name: str) -> str:
        """Sanitize a function name.

        Args:
            name: Input name

        Returns:
            str: Sanitized function name

        """
        # Convert camelCase to snake_case
        name = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        name = re.sub('([a-z0-9])([A-Z])', r'\1_\2', name).lower()
        # Remove special characters
        name = re.sub(r'[^a-zA-Z0-9_]', '_', name)
        # Remove leading digits
        name = re.sub(r'^[0-9]+', '', name)
        return name

    def _map_openapi_type_to_python(self, schema: Dict[str, Any]) -> str:
        """Map an OpenAPI type to a Python type.

        Args:
            schema: OpenAPI schema

        Returns:
            str: Python type string

        """
        type_mapping = {
            'string': 'str',
            'integer': 'int',
            'number': 'float',
            'boolean': 'bool',
            'array': 'List[Any]',
            'object': 'Dict[str, Any]',
        }

        schema_type = schema.get('type', 'object')
        return type_mapping.get(schema_type, 'Any')
