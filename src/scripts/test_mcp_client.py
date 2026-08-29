"""End-to-end MCP client smoke test over Streamable HTTP."""

from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

import httpx2
from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


PROJECT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_DIR / ".env")


async def main() -> None:
    url = os.getenv("MCP_URL", "http://127.0.0.1:8085/mcp")
    token = os.getenv("MCP_AUTH_TOKEN") or os.getenv("RESEARCH_MCP_TOKEN")
    if not token:
        raise SystemExit("Thiếu MCP_AUTH_TOKEN hoặc RESEARCH_MCP_TOKEN.")

    async with httpx2.AsyncClient(headers={"Authorization": f"Bearer {token}"}) as http_client:
        async with streamable_http_client(url, http_client=http_client) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                listed = await session.list_tools()
                print("===== list_tools =====")
                print(json.dumps({"tools": [tool.name for tool in listed.tools]}, ensure_ascii=False, indent=2))

                result = await session.call_tool(
                    "search_papers",
                    {"query": "large language models in education", "limit": 5},
                )
                print("\n===== call_tool(search_papers) =====")
                for content in result.content:
                    if hasattr(content, "text"):
                        print(content.text)
                    else:
                        print(content)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f"MCP client error: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise

