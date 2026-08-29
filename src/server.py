"""Convenient entry point for the Research Paper Discovery MCP server."""

from dotenv import load_dotenv
import os


load_dotenv()

from mcp_server.app import mcp


if __name__ == "__main__":
    transport = os.getenv("MCP_TRANSPORT", "streamable-http").lower()
    if transport == "stdio":
        mcp.run(transport="stdio")
    elif transport == "streamable-http":
        mcp.run(
            transport="streamable-http",
            host=os.getenv("MCP_HOST", "127.0.0.1"),
            port=int(os.getenv("MCP_PORT", "8085")),
        )
    else:
        raise ValueError("MCP_TRANSPORT must be 'stdio' or 'streamable-http'")
