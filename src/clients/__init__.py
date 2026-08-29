"""External data-source clients."""

from .arxiv_client import ArxivClient, PaperSearchError

OpenAlexClient = ArxivClient

__all__ = ["ArxivClient", "OpenAlexClient", "PaperSearchError"]
