"""Version 2 of paper search with category filtering and explicit response metadata."""

from typing import Any, Literal

from clients import ArxivClient, PaperSearchError


async def search_papers_v2(
    query: str,
    max_results: int = 10,
    categories: list[str] | None = None,
    from_year: int | None = None,
    to_year: int | None = None,
    include_abstract: bool = False,
    sort_by: Literal["relevance", "newest", "citations"] = "relevance",
) -> dict[str, Any]:
    """Search arXiv papers with category filtering; v1 remains available for old clients.

    Args:
        query: Research topic or keywords.
        max_results: Number of matching results, from 1 to 50.
        categories: Optional arXiv categories such as cs.AI or cs.CL.
        from_year: Earliest publication year.
        to_year: Latest publication year.
        include_abstract: Include abstracts in each result when true.
        sort_by: Relevance or newest; citations is accepted for v1 compatibility.
    """
    client = ArxivClient()
    try:
        result = await client.search_papers(
            query=query, limit=max_results, from_year=from_year,
            to_year=to_year, open_access_only=True, sort_by=sort_by,
        )
        wanted = {category.lower() for category in (categories or [])}
        papers = result.get("papers", [])
        if wanted:
            papers = [p for p in papers if wanted.intersection({str(c).lower() for c in p.get("topics", [])})]
        if not include_abstract:
            papers = [{key: value for key, value in paper.items() if key != "abstract"} for paper in papers]
        result.update({"api_version": "2.0", "capabilities_used": ["category_filter", "abstract_toggle"], "papers": papers[:max_results], "returned_count": min(len(papers), max_results)})
        return result
    except PaperSearchError as exc:
        return exc.as_dict()
    finally:
        await client.close()

