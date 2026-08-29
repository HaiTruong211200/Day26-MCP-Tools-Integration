"""Implementation of the search_papers tool."""

from typing import Any, Literal

from clients import ArxivClient, PaperSearchError


async def search_papers(
    query: str,
    limit: int = 10,
    from_year: int | None = None,
    to_year: int | None = None,
    open_access_only: bool = False,
    sort_by: Literal["relevance", "newest", "citations"] = "relevance",
) -> dict[str, Any]:
    """Search scholarly papers by topic with optional filters.

    Args:
        query: Research topic or keywords written in natural language.
        limit: Number of results to return, from 1 to 50.
        from_year: Earliest publication year to include.
        to_year: Latest publication year to include.
        open_access_only: Return only open-access works when true.
        sort_by: Rank by relevance, newest publication date, or citation count.
    """
    client = ArxivClient()
    try:
        return await client.search_papers(
            query=query,
            limit=limit,
            from_year=from_year,
            to_year=to_year,
            open_access_only=open_access_only,
            sort_by=sort_by,
        )
    except PaperSearchError as exc:
        return exc.as_dict()
    finally:
        await client.close()
