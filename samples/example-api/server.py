"""
Generated MCP Server for Example API

A simple example API for testing

This file was automatically generated from an OpenAPI specification.
"""

import httpx
from fastmcp import FastMCP
from typing import Any, Dict, Optional

# Create the MCP server
mcp = FastMCP(
    name="example_api",
    instructions="A simple example API for testing",
)

# API Configuration
API_BASE_URL = "https://localhost:8000"

# Create HTTP client with connection pooling
client = httpx.Client(
    base_url=API_BASE_URL,
    timeout=30.0,
    limits=httpx.Limits(max_connections=100, max_keepalive_connections=20),
)


@mcp.tool()
def list_users(limit: Optional[int] = None) -> Dict[str, Any]:
    """List all users

    Retrieve a list of all users in the system

    Args:
        limit: Maximum number of users to return

    Returns:
        Dict[str, Any]: API response
    """
    # Make API request
    # Build query parameters
    params = {}
    if limit is not None:
        params['limit'] = limit

    response = client.get(
        f"/users", params=params
    )
    response.raise_for_status()
    return response.json()


@mcp.tool()
def create_user(body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Create a new user

    Create a new user in the system

    Args:
        body: Request body data

    Returns:
        Dict[str, Any]: API response
    """
    # Make API request
    response = client.post(
        f"/users",
        json=body
    )
    response.raise_for_status()
    return response.json()


@mcp.tool()
def get_user_by_id(userId: str) -> Dict[str, Any]:
    """Get a user by ID

    Retrieve a specific user by their ID

    Args:
        userId: The ID of the user

    Returns:
        Dict[str, Any]: API response
    """
    # Make API request
    response = client.get(
        f"/users/{userId}"
    )
    response.raise_for_status()
    return response.json()


@mcp.tool()
def update_user(userId: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Update a user

    Update an existing user's information

    Args:
        userId: The ID of the user
        body: Request body data

    Returns:
        Dict[str, Any]: API response
    """
    # Make API request
    response = client.put(
        f"/users/{userId}",
        json=body
    )
    response.raise_for_status()
    return response.json()


@mcp.tool()
def delete_user(userId: str) -> Dict[str, Any]:
    """Delete a user

    Delete a user from the system

    Args:
        userId: The ID of the user

    Returns:
        Dict[str, Any]: API response
    """
    # Make API request
    response = client.delete(
        f"/users/{userId}"
    )
    response.raise_for_status()
    return response.json()



if __name__ == "__main__":
    # Run the server
    mcp.run()
