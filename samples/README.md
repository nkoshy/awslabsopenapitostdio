# Sample Generated MCP Servers

This directory contains example MCP servers generated using the openapi-mcp-codegen tool.

## Example API

The `example-api/` directory contains a complete MCP server generated from the `example-api.json` OpenAPI specification.

### What's Included

- **example-api.json** - The source OpenAPI 3.0 specification
- **server.py** - Generated MCP server with 5 tools (CRUD operations for users)
- **types.py** - Pydantic models generated from OpenAPI schemas
- **requirements.txt** - Python dependencies needed to run the server
- **README.md** - Usage instructions for the generated server

### API Operations

The generated server exposes the following MCP tools:

1. `list_users` - List all users with optional pagination
2. `create_user` - Create a new user
3. `get_user_by_id` - Get a specific user by ID
4. `update_user` - Update an existing user
5. `delete_user` - Delete a user

### Running the Example

```bash
cd samples/example-api
pip install -r requirements.txt
python server.py
```

### How This Was Generated

This example was generated using:

```bash
openapi-mcp-codegen \
    --spec-path ./example-api.json \
    --output-dir ./generated-example \
    --debug
```

### Customizing the Generated Code

You can modify `server.py` to:
- Add authentication (Bearer tokens, API keys, etc.)
- Add custom error handling
- Add request/response validation
- Add logging and monitoring
- Implement business logic around API calls

See the main README.md for more customization examples.
