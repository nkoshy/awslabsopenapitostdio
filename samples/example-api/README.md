# Example API MCP Server

A simple example API for testing

**Version:** 1.0.0

## Overview

This MCP server was automatically generated from an OpenAPI specification for Example API.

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
API_BASE_URL = "https://localhost:8000"
```

### Adding Authentication

To add authentication, modify the `client` initialization in `server.py`:

```python
# Bearer token
client = httpx.Client(
    base_url=API_BASE_URL,
    headers={"Authorization": "Bearer YOUR_TOKEN"},
    timeout=30.0,
)

# API Key
client = httpx.Client(
    base_url=API_BASE_URL,
    headers={"X-API-Key": "YOUR_API_KEY"},
    timeout=30.0,
)
```

## API Operations

This server exposes the following operations:

- `listUsers`: List all users
- `createUser`: Create a new user
- `getUserById`: Get a user by ID
- `updateUser`: Update a user
- `deleteUser`: Delete a user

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
