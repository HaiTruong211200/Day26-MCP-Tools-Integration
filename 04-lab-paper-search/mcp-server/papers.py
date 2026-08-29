import os
import httpx
import xml.etree.ElementTree as ET
from fastmcp import FastMCP
from dotenv import load_dotenv
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

load_dotenv()
mcp = FastMCP("research-papers")
ARXIV_API = "https://export.arxiv.org/api/query"
NS = {"a": "http://www.w3.org/2005/Atom"}

@mcp.tool()
async def search_papers(query: str, limit: int = 5) -> list[dict]:
    """Search arXiv papers by topic and return title, authors, abstract and links."""
    if not query.strip():
        raise ValueError("query must not be empty")
    limit = max(1, min(limit, 20))
    params = {"search_query": f'all:"{query.strip()}"', "start": 0,
              "max_results": limit, "sortBy": "relevance", "sortOrder": "descending"}
    async with httpx.AsyncClient(timeout=30, headers={"User-Agent": "paper-search-lab/1.0"}) as client:
        response = await client.get(ARXIV_API, params=params)
        response.raise_for_status()
    root = ET.fromstring(response.text)
    papers = []
    for entry in root.findall("a:entry", NS):
        link = next((x.attrib.get("href") for x in entry.findall("a:link", NS)
                     if x.attrib.get("type") == "application/pdf"), None)
        papers.append({"id": (entry.findtext("a:id", namespaces=NS) or "").rsplit("/", 1)[-1],
                       "title": " ".join((entry.findtext("a:title", namespaces=NS) or "").split()),
                       "authors": [a.findtext("a:name", namespaces=NS) for a in entry.findall("a:author", NS)],
                       "published": entry.findtext("a:published", namespaces=NS),
                       "abstract": " ".join((entry.findtext("a:summary", namespaces=NS) or "").split()),
                       "categories": [x.attrib.get("term") for x in entry.findall("a:category", NS)],
                       "pdf_url": link})
    return papers

@mcp.tool()
async def search_papers_advanced(query: str, limit: int = 5, category: str = "",
                                 from_year: int = 0, to_year: int = 0) -> list[dict]:
    """Advanced arXiv search with optional category and publication-year filters."""
    papers = await search_papers(query, min(limit, 20))
    return [p for p in papers
            if (not category or category.lower() in p.get("categories", []))
            and (not from_year or int((p.get("published") or "0000")[:4]) >= from_year)
            and (not to_year or int((p.get("published") or "9999")[:4]) <= to_year)]

@mcp.tool()
async def get_paper_details(arxiv_id: str) -> dict:
    """Fetch the full abstract and metadata for one arXiv identifier or URL."""
    identifier = arxiv_id.rstrip('/').rsplit('/', 1)[-1].removesuffix('.pdf')
    params = {"id_list": identifier, "max_results": 1}
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(ARXIV_API, params=params)
        response.raise_for_status()
    root = ET.fromstring(response.text)
    entry = root.find("a:entry", NS)
    if entry is None:
        return {"error": f"Không tìm thấy bài báo: {identifier}"}
    return {"id": identifier, "title": " ".join((entry.findtext("a:title", namespaces=NS) or "").split()),
            "authors": [a.findtext("a:name", namespaces=NS) for a in entry.findall("a:author", NS)],
            "abstract": " ".join((entry.findtext("a:summary", namespaces=NS) or "").split()),
            "published": entry.findtext("a:published", namespaces=NS),
            "categories": [x.attrib.get("term") for x in entry.findall("a:category", NS)],
            "pdf_url": f"https://arxiv.org/pdf/{identifier}"}

@mcp.resource("server://info")
def server_info() -> str:
    return '{"name":"research-papers","version":"2.0.0","source":"arXiv","advanced_search":true,"paper_details":true}'

@mcp.tool()
async def health_check() -> str:
    """Check that the research paper MCP server is running."""
    return "research-papers MCP server is running"

if __name__ == "__main__":
    # FastMCP exposes its ASGI app; wrap it with a small static bearer-token guard.
    expected = os.getenv("MCP_AUTH_TOKEN", "").strip()
    if not expected:
        raise RuntimeError("MCP_AUTH_TOKEN must be set")
    app = mcp.http_app()
    class BearerGuard(BaseHTTPMiddleware):
        async def dispatch(self, request, call_next):
            if request.headers.get("authorization") != f"Bearer {expected}":
                return JSONResponse({"error": "invalid_token", "message": "Authentication required"}, status_code=401)
            return await call_next(request)
    app.add_middleware(BearerGuard)
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8085")))
