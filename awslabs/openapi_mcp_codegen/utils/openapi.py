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
"""Utilities for working with OpenAPI specifications."""

import httpx
import json
from awslabs.openapi_mcp_codegen import logger
from pathlib import Path
from typing import Any, Dict, Optional


def extract_api_name_from_spec(spec: Dict[str, Any]) -> Optional[str]:
    """Extract the API name from an OpenAPI specification.

    Args:
        spec: The OpenAPI specification dictionary

    Returns:
        Optional[str]: The API name extracted from the specification, or None if not found

    """
    if not spec or not isinstance(spec, dict):
        logger.warning('Invalid OpenAPI spec format')
        return None

    # Extract from info.title
    if 'info' in spec and isinstance(spec['info'], dict) and 'title' in spec['info']:
        return spec['info']['title']

    logger.debug('No API name found in OpenAPI spec')
    return None


# Try to import prance, but don't fail if it's not installed
try:
    from prance import ResolvingParser

    PRANCE_AVAILABLE = True
except ImportError:
    PRANCE_AVAILABLE = False
    logger.warning('Prance library not found. Reference resolution will be limited.')


def load_openapi_spec(url: str = '', path: str = '') -> Dict[str, Any]:
    """Load an OpenAPI specification from a URL or file path.

    If prance is available, it will be used to resolve references in the OpenAPI spec.
    Otherwise, falls back to basic JSON/YAML parsing.

    Args:
        url: URL to the OpenAPI specification
        path: Path to the OpenAPI specification file

    Returns:
        Dict[str, Any]: The parsed OpenAPI specification

    Raises:
        ValueError: If neither url nor path are provided
        FileNotFoundError: If the file at path does not exist
        httpx.HTTPError: If there's an HTTP error when fetching the spec

    """
    if not url and not path:
        logger.error('Neither URL nor path provided')
        raise ValueError('Either url or path must be provided')

    # Load from URL
    if url:
        logger.info(f'Fetching OpenAPI spec from URL: {url}')
        response = httpx.get(url, timeout=30.0)
        response.raise_for_status()

        if PRANCE_AVAILABLE:
            logger.info('Using prance for reference resolution')
            # Save to temp file for prance
            import tempfile

            with tempfile.NamedTemporaryFile(
                mode='w', suffix='.json', delete=False
            ) as temp_file:
                temp_path = temp_file.name
                json.dump(response.json(), temp_file)

            try:
                parser = ResolvingParser(temp_path)
                spec = parser.specification
                Path(temp_path).unlink(missing_ok=True)
                return spec
            except Exception as e:
                logger.warning(f'Failed to parse with prance: {e}. Falling back to basic parsing.')
                Path(temp_path).unlink(missing_ok=True)
                return response.json()
        else:
            return response.json()

    # Load from file
    if path:
        spec_path = Path(path)
        if not spec_path.exists():
            logger.error(f'OpenAPI spec file not found: {path}')
            raise FileNotFoundError(f'File not found: {path}')

        logger.info(f'Loading OpenAPI spec from file: {path}')

        if PRANCE_AVAILABLE:
            logger.info('Using prance for reference resolution')
            try:
                parser = ResolvingParser(path)
                return parser.specification
            except Exception as e:
                logger.warning(f'Failed to parse with prance: {e}. Falling back to basic parsing.')

        # Basic parsing
        with open(spec_path, 'r') as f:
            content = f.read()
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # Try YAML
                try:
                    import yaml

                    return yaml.safe_load(content)
                except ImportError:
                    logger.error('YAML parsing requires pyyaml to be installed')
                    raise ImportError(
                        "Required dependency 'pyyaml' not installed. Install it with: pip install pyyaml"
                    )
                except Exception as yaml_err:
                    logger.error(f'Failed to parse YAML: {yaml_err}')
                    raise ValueError(f'Invalid YAML: {yaml_err}')

    raise ValueError('Neither url nor path provided')
