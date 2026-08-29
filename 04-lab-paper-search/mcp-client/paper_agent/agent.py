import asyncio
import json
import logging
import os

import httpx
from dotenv import load_dotenv
from google.adk import Agent
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset, StreamableHTTPConnectionParams
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

load_dotenv()
url = os.getenv("MCP_SERVER_URL", "http://localhost:8085/mcp")
token = os.getenv("MCP_AUTH_TOKEN", "")
headers = {"Authorization": f"Bearer {token}"} if token else {}


async def read_server_metadata() -> str:
    """Read MCP metadata before the agent receives tools or chooses one."""
    async with httpx.AsyncClient(headers=headers, timeout=30) as client:
        async with streamable_http_client(url, http_client=client) as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.read_resource("server://info")
                return result.contents[0].text


try:
    server_metadata = asyncio.run(read_server_metadata())
    logging.getLogger(__name__).info(
        "Loaded MCP metadata before tool selection: %s", server_metadata
    )
except Exception as exc:
    server_metadata = json.dumps({"metadata_error": str(exc)}, ensure_ascii=False)
    logging.getLogger(__name__).warning("Could not preload MCP metadata: %s", exc)

paper_tools = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=url, timeout=60.0, headers=headers
    )
)

root_agent = Agent(
    name="paper_agent",
    model=os.getenv("GEMINI_MODEL", "gemini-3.7-flash"),
    instruction=(
        "Bạn là agent tìm bài báo arXiv bằng MCP. Metadata của MCP server đã được "
        f"đọc trước khi chọn tool: {server_metadata}. "
        "Dựa vào capability trong metadata để chọn search_papers, "
        "search_papers_advanced hoặc get_paper_details phù hợp."
    ),
    tools=[paper_tools],
)
