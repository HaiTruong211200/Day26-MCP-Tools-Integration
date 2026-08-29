"""Implementation of the get_paper_details tool."""

from typing import Any

from clients import ArxivClient, PaperSearchError


async def get_paper_details(paper_id: str) -> dict[str, Any]:
    """Get complete metadata for one paper using an OpenAlex Work ID or DOI.

    Args:
        paper_id: An ID such as W2741809807, an OpenAlex URL, a DOI, or a DOI URL.
    """
    client = ArxivClient()
    try:
        return await client.get_paper_details(paper_id)
    except PaperSearchError as exc:
        return exc.as_dict()
    finally:
        await client.close()
