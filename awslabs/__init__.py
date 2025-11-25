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
"""AWS Labs OpenAPI to MCP Code Generator."""

import inspect
import sys
from loguru import logger

# Configure logger
logger.remove()
logger.add(sys.stderr, level='INFO')

__all__ = ['logger', 'get_caller_info']


def get_caller_info():
    """Get information about the caller of the current function."""
    frame = inspect.currentframe()
    if frame is None:
        return 'Unknown caller'

    caller_frame = frame.f_back
    if caller_frame is None:
        return 'Unknown caller'

    return f"{caller_frame.f_code.co_filename}:{caller_frame.f_lineno}"
