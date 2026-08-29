"""Async client for the public arXiv Atom API."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any
from urllib.parse import quote
from xml.etree import ElementTree as ET

import httpx

ARXIV_API_URL = "https://export.arxiv.org/api/query"
ARXIV_ABS_URL = "https://arxiv.org/abs/"
ARXIV_PDF_URL = "https://arxiv.org/pdf/"
ATOM = "http://www.w3.org/2005/Atom"
ARXIV = "http://arxiv.org/schemas/atom"
VALID_SORT_OPTIONS = {"relevance", "newest", "citations"}


class PaperSearchError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code, self.message = code, message

    def as_dict(self) -> dict[str, Any]:
        return {"ok": False, "error": {"code": self.code, "message": self.message}}


def _text(node: ET.Element, path: str) -> str | None:
    value = node.findtext(path, namespaces={"a": ATOM, "arxiv": ARXIV})
    return value.strip() if value else None


def _normalize_id(value: str) -> str:
    value = value.strip()
    value = re.sub(r"^arxiv:", "", value, flags=re.I)
    value = re.sub(r"^https?://arxiv.org/(?:abs|pdf)/", "", value, flags=re.I)
    return value.removesuffix(".pdf")


def _to_paper(entry: ET.Element) -> dict[str, Any]:
    paper_id = _normalize_id(_text(entry, "a:id") or "")
    published = _text(entry, "a:published")
    authors = [_text(n, "a:name") for n in entry.findall("a:author", {"a": ATOM})]
    categories = [n.attrib.get("term") for n in entry.findall("a:category", {"a": ATOM})]
    links = {n.attrib.get("rel"): n.attrib.get("href") for n in entry.findall("a:link", {"a": ATOM})}
    return {
        "paper_id": paper_id,
        "title": " ".join((_text(entry, "a:title") or "").split()),
        "authors": [a for a in authors if a],
        "publication_year": int(published[:4]) if published and published[:4].isdigit() else None,
        "publication_date": published[:10] if published else None,
        "venue": "arXiv",
        "doi": _text(entry, "arxiv:doi"),
        "citation_count": None,
        "is_open_access": True,
        "abstract": " ".join((_text(entry, "a:summary") or "").split()) or None,
        "topics": [c for c in categories if c],
        "pdf_url": ARXIV_PDF_URL + quote(paper_id),
        "landing_page_url": ARXIV_ABS_URL + quote(paper_id),
    }


class ArxivClient:
    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(timeout=30.0, headers={"User-Agent": "research-paper-mcp/1.0"})

    async def close(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def _query(self, params: dict[str, str]) -> ET.Element:
        try:
            response = await self._client.get(ARXIV_API_URL, params=params)
            response.raise_for_status()
            return ET.fromstring(response.text)
        except httpx.HTTPStatusError as exc:
            raise PaperSearchError("UPSTREAM_API_ERROR", f"arXiv HTTP {exc.response.status_code}.") from exc
        except (httpx.HTTPError, ET.ParseError) as exc:
            detail = str(exc).strip() or repr(exc)
            raise PaperSearchError("UPSTREAM_API_ERROR", f"Không thể kết nối arXiv ({type(exc).__name__}: {detail}).") from exc

    async def search_papers(self, query: str, limit: int = 10, from_year: int | None = None,
                            to_year: int | None = None, open_access_only: bool = False,
                            sort_by: str = "relevance") -> dict[str, Any]:
        query = query.strip()
        if not query:
            raise PaperSearchError("INVALID_QUERY", "query không được để trống.")
        if not 1 <= limit <= 50:
            raise PaperSearchError("INVALID_LIMIT", "limit phải nằm trong khoảng 1 đến 50.")
        year = datetime.now(timezone.utc).year + 1
        if from_year is not None and not 1000 <= from_year <= year:
            raise PaperSearchError("INVALID_YEAR_RANGE", "from_year không hợp lệ.")
        if to_year is not None and not 1000 <= to_year <= year:
            raise PaperSearchError("INVALID_YEAR_RANGE", "to_year không hợp lệ.")
        if from_year and to_year and from_year > to_year:
            raise PaperSearchError("INVALID_YEAR_RANGE", "from_year không được lớn hơn to_year.")
        if sort_by not in VALID_SORT_OPTIONS:
            raise PaperSearchError("INVALID_SORT_OPTION", "sort_by phải là relevance, newest hoặc citations.")
        api_sort = "submittedDate" if sort_by == "newest" else "relevance"
        # arXiv's query grammar treats unqualified spaces as separate clauses;
        # quote the full phrase so a natural-language topic stays focused.
        terms = [term for term in re.findall(r"[\\w-]+", query) if term]
        if len(terms) > 1:
            search_query = f'all:"{" ".join(terms)}"'
        else:
            search_query = f"all:{query}"
        root = await self._query({"search_query": search_query, "start": "0", "max_results": str(min(50, limit * 3)), "sortBy": api_sort, "sortOrder": "descending"})
        papers = [_to_paper(e) for e in root.findall("a:entry", {"a": ATOM})]
        papers = [p for p in papers if (from_year is None or (p["publication_year"] or 0) >= from_year) and (to_year is None or (p["publication_year"] or 9999) <= to_year)][:limit]
        return {"ok": True, "query": query, "source": "arxiv", "total_available": len(papers), "returned_count": len(papers), "papers": papers}

    async def get_paper_details(self, paper_id: str) -> dict[str, Any]:
        normalized = _normalize_id(paper_id)
        if not re.match(r"^(?:\d{4}\.\d{4,5}(?:v\d+)?|[a-z-]+(?:\.[A-Z]{2})?/\d{7}(?:v\d+)?)$", normalized, re.I):
            raise PaperSearchError("INVALID_PAPER_ID", "paper_id phải là arXiv ID hoặc URL arXiv hợp lệ.")
        root = await self._query({"id_list": normalized, "max_results": "1"})
        entries = root.findall("a:entry", {"a": ATOM})
        if not entries:
            raise PaperSearchError("PAPER_NOT_FOUND", "Không tìm thấy bài báo trên arXiv.")
        return {"ok": True, "paper": _to_paper(entries[0])}
