# OpenAPI to MCP Code Generator

Generate Model Context Protocol (MCP) server code from OpenAPI specifications.

This project is a fork of [awslabs/mcp openapi-mcp-server](https://github.com/awslabs/mcp/tree/main/src/openapi-mcp-server) modified to **generate MCP server code** instead of serving dynamically over stdio.

## Overview

Instead of dynamically creating MCP tools at runtime, this tool generates complete, standalone Python code for MCP servers based on OpenAPI specifications. This approach provides:

- **Standalone code**: Generate fully functional MCP server code that can be version controlled
- **Customization**: Easily modify generated code to add custom logic, error handling, or authentication
- **Transparency**: See exactly what tools and operations are being created
- **No runtime dependencies**: Generated servers only need fastmcp and httpx

## Installation

```bash
pip install -e .
```

Or install dependencies directly:

```bash
pip install httpx pydantic loguru prance pyyaml
```

## Usage

### Basic Usage

Generate an MCP server from a remote OpenAPI specification:

```bash
openapi-mcp-codegen \
    --spec-url https://petstore3.swagger.io/api/v3/openapi.json \
    --output-dir ./my-petstore-server
```

Generate from a local OpenAPI file:

```bash
openapi-mcp-codegen \
    --spec-path ./path/to/openapi.yaml \
    --output-dir ./my-api-server
```

### Advanced Options

```bash
openapi-mcp-codegen \
    --spec-url https://api.example.com/openapi.json \
    --api-name "My Custom API" \
    --api-url https://api.example.com \
    --output-dir ./generated-server \
    --debug
```

### Command Line Options

- `--spec-url URL`: URL to fetch the OpenAPI specification from
- `--spec-path PATH`: Local file path to the OpenAPI specification
- `--api-name NAME`: Custom name for the API (defaults to OpenAPI spec title)
- `--api-url URL`: Base URL for API requests (defaults to server URL in spec)
- `--output-dir DIR`: Directory for generated files (default: `./generated`)
- `--output-format FORMAT`: Output format, currently only `python` (default: `python`)
- `--no-auth`: Skip authentication code generation
- `--no-types`: Skip type definitions generation
- `--generate-tests`: Generate test files (not yet implemented)
- `--debug`: Enable debug logging

## Generated Output

The generator creates the following files:

```
generated/
├── server.py         # Main MCP server with tool definitions
├── types.py          # Type definitions from OpenAPI schemas
├── requirements.txt  # Python dependencies
└── README.md         # Usage documentation
```

### Running Generated Server

After generation:

```bash
cd generated/
pip install -r requirements.txt
python server.py
```

### Customizing Generated Code

The generated `server.py` file can be modified to:

1. **Add authentication**:
```python
client = httpx.Client(
    base_url=API_BASE_URL,
    headers={"Authorization": "Bearer YOUR_TOKEN"},
    timeout=30.0,
)
```

2. **Add error handling**:
```python
@mcp.tool()
def my_operation(param: str) -> Dict[str, Any]:
    try:
        response = client.get(f"/path/{param}")
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        return {"error": str(e)}
```

3. **Add custom logic**:
```python
@mcp.tool()
def enhanced_operation(param: str) -> Dict[str, Any]:
    # Pre-processing
    param = param.strip().lower()

    # API call
    response = client.get(f"/path/{param}")
    response.raise_for_status()
    data = response.json()

    # Post-processing
    return transform_data(data)
```

## Sample Generated Code

Check out the `samples/` directory for a complete example of generated MCP server code. The sample includes:
- A simple User API OpenAPI specification
- Generated server with 5 CRUD operation tools
- Type definitions with Pydantic models
- Complete documentation

You can run the sample directly:
```bash
cd samples/example-api
pip install -r requirements.txt
python server.py
```

## Examples

### Example 1: Petstore API

```bash
openapi-mcp-codegen \
    --spec-url https://petstore3.swagger.io/api/v3/openapi.json \
    --output-dir ./petstore-server
```

This generates a complete MCP server for the Petstore API with tools for managing pets, orders, and users.

### Example 2: Local OpenAPI File

```bash
openapi-mcp-codegen \
    --spec-path ./my-api-spec.yaml \
    --api-url https://my-api.example.com \
    --output-dir ./my-server
```

### Example 3: Custom Configuration

```bash
openapi-mcp-codegen \
    --spec-url https://api.example.com/openapi.json \
    --api-name "Example API v2" \
    --output-dir ./example-api-v2 \
    --debug
```

## Differences from Original Project

This project is based on the AWS Labs `openapi-mcp-server` but with key differences:

| Feature | Original (awslabs/mcp) | This Project |
|---------|----------------------|--------------|
| **Operation Mode** | Dynamic runtime server | Code generation |
| **Output** | Stdio-based MCP server | Standalone Python files |
| **Customization** | Limited to configuration | Full code editing |
| **Dependencies** | Requires original package | Generated code is standalone |
| **Use Case** | Quick prototyping | Production deployments |

## Development

### Project Structure

```
awslabs/
└── openapi_mcp_codegen/
    ├── __init__.py
    ├── generator.py      # Main CLI entry point
    ├── codegen.py        # Code generation logic
    ├── api/
    │   ├── __init__.py
    │   └── config.py     # Configuration management
    └── utils/
        ├── __init__.py
        └── openapi.py    # OpenAPI parsing utilities
```

### Running Tests

```bash
pytest
```

## License

Apache License 2.0 - See LICENSE file for details.

Based on the AWS Labs MCP OpenAPI Server project.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Acknowledgments

This project is based on the excellent work by AWS Labs on the [Model Context Protocol OpenAPI Server](https://github.com/awslabs/mcp/tree/main/src/openapi-mcp-server)