"""Read server://info directly through MCP, without an LLM."""

from __future__ import annotations

import asyncio
import json
import os

import httpx2
from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


load_dotenv()


async def main() -> None:
    url = os.getenv("MCP_URL", "http://127.0.0.1:8085/mcp")
    token = os.getenv("MCP_AUTH_TOKEN") or os.getenv("RESEARCH_MCP_TOKEN")
    if not token:
        raise SystemExit("Thiếu MCP_AUTH_TOKEN hoặc RESEARCH_MCP_TOKEN trong môi trường/.env")

    async with httpx2.AsyncClient(headers={"Authorization": f"Bearer {token}"}) as http_client:
        async with streamable_http_client(url, http_client=http_client) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.read_resource("server://info")
                for content in result.contents:
                    if hasattr(content, "text"):
                        try:
                            print(json.dumps(json.loads(content.text), ensure_ascii=False, indent=2))
                        except json.JSONDecodeError:
                            print(content.text)
                    else:
                        print(content)


if __name__ == "__main__":
    asyncio.run(main())
