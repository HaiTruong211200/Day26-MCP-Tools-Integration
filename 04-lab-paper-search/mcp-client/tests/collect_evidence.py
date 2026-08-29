"""Run end-to-end MCP checks and save submission artifacts under evidence/."""

import asyncio
import json
import os
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

CLIENT_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = CLIENT_DIR.parent
EVIDENCE_DIR = PROJECT_DIR / "evidence"
load_dotenv(CLIENT_DIR / ".env")

URL = os.getenv("MCP_SERVER_URL", "http://localhost:8085/mcp")
TOKEN = os.getenv("MCP_AUTH_TOKEN", "")
ACCEPT = "application/json, text/event-stream"


def serializable(value: Any) -> Any:
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")
    return str(value)


def save(name: str, value: Any) -> None:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    path = EVIDENCE_DIR / name
    if isinstance(value, str):
        path.write_text(value, encoding="utf-8")
    else:
        path.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=serializable), encoding="utf-8")
    print(f"[saved] {path}")


async def auth_check(name: str, authorization: str | None, expected_status: int) -> None:
    headers = {"Accept": ACCEPT, "Content-Type": "application/json"}
    if authorization:
        headers["Authorization"] = authorization
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "evidence-client", "version": "1.0.0"},
        },
    }
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post(URL, headers=headers, json=payload)
    artifact = {
        "request": {"url": URL, "authorization": "present" if authorization else "missing"},
        "expected_status": expected_status,
        "actual_status": response.status_code,
        "passed": response.status_code == expected_status,
        "response_headers": dict(response.headers),
        "response_body": response.text,
    }
    save(name, artifact)
    if response.status_code != expected_status:
        raise AssertionError(f"{name}: expected {expected_status}, got {response.status_code}")


async def mcp_checks() -> None:
    if not TOKEN:
        raise RuntimeError("MCP_AUTH_TOKEN is missing from mcp-client/.env")
    async with httpx.AsyncClient(headers={"Authorization": f"Bearer {TOKEN}"}, timeout=60) as client:
        async with streamable_http_client(URL, http_client=client) as (read, write, get_session_id):
            async with ClientSession(read, write) as session:
                initialized = await session.initialize()
                save("mcp-initialize.json", {
                    "passed": True,
                    "session_id": get_session_id(),
                    "result": serializable(initialized),
                })

                resource = await session.read_resource("server://info")
                save("mcp-server-info.json", {"passed": True, "result": serializable(resource)})

                tools = await session.list_tools()
                save("mcp-list-tools.json", {"passed": True, "result": serializable(tools)})
                save("mcp-metadata-before-tools.json", {
                    "passed": True,
                    "ordered_steps": ["initialize", "read_resource:server://info", "list_tools"],
                    "metadata": serializable(resource),
                    "available_tools": [tool.name for tool in tools.tools],
                })

                search = await session.call_tool("search_papers", {
                    "query": "large language models in education", "limit": 5
                })
                save("mcp-search-papers.json", {"passed": not search.isError, "result": serializable(search)})

                advanced = await session.call_tool("search_papers_advanced", {
                    "query": "machine learning", "limit": 5,
                    "category": "cs.LG", "from_year": 2023, "to_year": 2026
                })
                save("mcp-advanced-search.json", {"passed": not advanced.isError, "result": serializable(advanced)})

                details = await session.call_tool("get_paper_details", {"arxiv_id": "1706.03762"})
                save("mcp-paper-details.json", {"passed": not details.isError, "result": serializable(details)})

async def main() -> int:
    failures: list[str] = []
    checks = [
        ("auth-missing.json", None, 401),
        ("auth-invalid.json", "Bearer definitely-wrong-token", 401),
    ]
    for name, auth, status in checks:
        try:
            await auth_check(name, auth, status)
        except Exception as exc:
            failures.append(f"{name}: {exc}")
    try:
        await mcp_checks()
    except Exception as exc:
        failures.append(f"MCP checks: {type(exc).__name__}: {exc}")

    summary = {"passed": not failures, "server_url": URL, "failures": failures}
    save("test-summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
