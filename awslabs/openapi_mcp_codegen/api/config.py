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
"""Configuration module for the OpenAPI MCP Code Generator."""

import os
from awslabs.openapi_mcp_codegen import get_caller_info, logger
from dataclasses import dataclass
from typing import Any


@dataclass
class Config:
    """Configuration for the OpenAPI MCP Code Generator."""

    # API information
    api_name: str = 'awslabs-openapi-mcp-codegen'
    api_base_url: str = 'https://localhost:8000'
    api_spec_url: str = ''
    api_spec_path: str = ''

    # Output configuration
    output_dir: str = './generated'
    output_format: str = 'python'  # python, typescript (future)

    # Code generation options
    generate_auth: bool = True
    generate_types: bool = True
    generate_tests: bool = False

    # Server configuration (for reference, not used in generation)
    debug: bool = False
    version: str = '0.1.0'


def load_config(args: Any = None) -> Config:
    """Load configuration from arguments and environment variables.

    Args:
        args: Command line arguments

    Returns:
        Config: Configuration object

    """
    logger.debug('Loading configuration')

    # Get caller information for debugging
    caller_info = get_caller_info()
    logger.debug(f'Called from {caller_info}')

    # Create default config
    config = Config()

    # Load from environment variables
    env_vars = {
        # API information
        'API_NAME': (lambda v: setattr(config, 'api_name', v)),
        'API_BASE_URL': (lambda v: setattr(config, 'api_base_url', v)),
        'API_SPEC_URL': (lambda v: setattr(config, 'api_spec_url', v)),
        'API_SPEC_PATH': (lambda v: setattr(config, 'api_spec_path', v)),
        # Output configuration
        'OUTPUT_DIR': (lambda v: setattr(config, 'output_dir', v)),
        'OUTPUT_FORMAT': (lambda v: setattr(config, 'output_format', v)),
        # Code generation options
        'GENERATE_AUTH': (lambda v: setattr(config, 'generate_auth', v.lower() == 'true')),
        'GENERATE_TYPES': (lambda v: setattr(config, 'generate_types', v.lower() == 'true')),
        'GENERATE_TESTS': (lambda v: setattr(config, 'generate_tests', v.lower() == 'true')),
        # Debug
        'DEBUG': (lambda v: setattr(config, 'debug', v.lower() == 'true')),
    }

    # Load environment variables
    env_loaded = {}
    for key, setter in env_vars.items():
        if key in os.environ:
            env_value = os.environ[key]
            setter(env_value)
            env_loaded[key] = env_value

    if env_loaded:
        logger.debug(
            f'Loaded {len(env_loaded)} environment variables: {", ".join(env_loaded.keys())}'
        )

    # Load from arguments
    if args:
        if hasattr(args, 'api_name') and args.api_name:
            logger.debug(f'Setting API name from arguments: {args.api_name}')
            config.api_name = args.api_name

        if hasattr(args, 'api_url') and args.api_url:
            logger.debug(f'Setting API base URL from arguments: {args.api_url}')
            config.api_base_url = args.api_url

        if hasattr(args, 'spec_url') and args.spec_url:
            logger.debug(f'Setting API spec URL from arguments: {args.spec_url}')
            config.api_spec_url = args.spec_url

        if hasattr(args, 'spec_path') and args.spec_path:
            logger.debug(f'Setting API spec path from arguments: {args.spec_path}')
            config.api_spec_path = args.spec_path

        if hasattr(args, 'output_dir') and args.output_dir:
            logger.debug(f'Setting output directory from arguments: {args.output_dir}')
            config.output_dir = args.output_dir

        if hasattr(args, 'output_format') and args.output_format:
            logger.debug(f'Setting output format from arguments: {args.output_format}')
            config.output_format = args.output_format

        if hasattr(args, 'debug') and args.debug:
            logger.debug('Setting debug mode from arguments')
            config.debug = True

        if hasattr(args, 'generate_auth') and not args.generate_auth:
            logger.debug('Disabling auth generation from arguments')
            config.generate_auth = False

        if hasattr(args, 'generate_types') and not args.generate_types:
            logger.debug('Disabling type generation from arguments')
            config.generate_types = False

        if hasattr(args, 'generate_tests') and args.generate_tests:
            logger.debug('Enabling test generation from arguments')
            config.generate_tests = True

    # Log final configuration details
    logger.info(f'Configuration loaded: API name={config.api_name}, output={config.output_dir}')

    return config
