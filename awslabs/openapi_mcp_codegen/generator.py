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
"""Main generator script for OpenAPI to MCP code generation."""

import argparse
import sys
from awslabs.openapi_mcp_codegen import logger
from awslabs.openapi_mcp_codegen.api.config import Config, load_config
from awslabs.openapi_mcp_codegen.codegen import MCPCodeGenerator
from awslabs.openapi_mcp_codegen.utils.openapi import extract_api_name_from_spec, load_openapi_spec


def generate_mcp_server(config: Config) -> bool:
    """Generate MCP server code from OpenAPI specification.

    Args:
        config: Configuration object

    Returns:
        bool: True if generation succeeded, False otherwise

    """
    try:
        # Load OpenAPI spec
        if not config.api_spec_url and not config.api_spec_path:
            logger.error('No API spec URL or path provided')
            return False

        logger.info('Loading OpenAPI specification...')
        openapi_spec = load_openapi_spec(url=config.api_spec_url, path=config.api_spec_path)

        # Extract API name from spec if not provided
        if not config.api_name or config.api_name == 'awslabs-openapi-mcp-codegen':
            api_name = extract_api_name_from_spec(openapi_spec)
            if api_name:
                config.api_name = api_name
                logger.info(f'Using API name from spec: {api_name}')

        # Validate API base URL
        if not config.api_base_url:
            # Try to extract from OpenAPI spec
            servers = openapi_spec.get('servers', [])
            if servers and len(servers) > 0:
                config.api_base_url = servers[0].get('url', '')
                logger.info(f'Using API base URL from spec: {config.api_base_url}')
            else:
                logger.error('No API base URL provided and none found in spec')
                return False

        # Create code generator
        logger.info(f'Generating MCP server for {config.api_name}')
        generator = MCPCodeGenerator(
            openapi_spec=openapi_spec, api_name=config.api_name, api_base_url=config.api_base_url
        )

        # Generate code
        if config.output_format == 'python':
            generated_files = generator.generate_python_server(config.output_dir)
            logger.info(f'Successfully generated {len(generated_files)} files:')
            for file_path in generated_files:
                logger.info(f'  - {file_path}')
            return True
        else:
            logger.error(f'Unsupported output format: {config.output_format}')
            return False

    except Exception as e:
        logger.error(f'Error generating MCP server: {e}')
        import traceback

        logger.debug(traceback.format_exc())
        return False


def main():
    """Main entry point for the generator CLI."""
    parser = argparse.ArgumentParser(
        description='Generate MCP server code from OpenAPI specifications. This tool creates a complete MCP server implementation that can be used to expose API operations as MCP tools.'
    )

    # API configuration
    parser.add_argument('--api-name', help='Name of the API (default: extracted from spec)')
    parser.add_argument('--api-url', help='Base URL of the API (default: extracted from spec)')
    parser.add_argument(
        '--spec-url', help='URL of the OpenAPI specification (e.g., https://example.com/openapi.json)'
    )
    parser.add_argument(
        '--spec-path',
        help='Local path to the OpenAPI specification file (e.g., ./openapi.yaml)',
    )

    # Output configuration
    parser.add_argument(
        '--output-dir',
        default='./generated',
        help='Directory to write generated files (default: ./generated)',
    )
    parser.add_argument(
        '--output-format',
        choices=['python'],
        default='python',
        help='Output format for generated code (default: python)',
    )

    # Generation options
    parser.add_argument(
        '--no-auth', dest='generate_auth', action='store_false', help='Skip authentication generation'
    )
    parser.add_argument(
        '--no-types', dest='generate_types', action='store_false', help='Skip type generation'
    )
    parser.add_argument('--generate-tests', action='store_true', help='Generate test files')

    # Debug
    parser.add_argument('--debug', action='store_true', help='Enable debug logging')

    args = parser.parse_args()

    # Configure logging
    logger.remove()
    log_level = 'DEBUG' if args.debug else 'INFO'
    logger.add(sys.stderr, level=log_level)

    # Validate inputs
    if not args.spec_url and not args.spec_path:
        logger.error('Error: Either --spec-url or --spec-path must be provided')
        parser.print_help()
        sys.exit(1)

    # Load configuration
    logger.info('Loading configuration...')
    config = load_config(args)

    # Generate MCP server
    success = generate_mcp_server(config)

    if success:
        logger.info('Code generation completed successfully!')
        logger.info(f'Generated files are in: {config.output_dir}')
        logger.info(f'To run the server: cd {config.output_dir} && python server.py')
        sys.exit(0)
    else:
        logger.error('Code generation failed')
        sys.exit(1)


if __name__ == '__main__':
    main()
