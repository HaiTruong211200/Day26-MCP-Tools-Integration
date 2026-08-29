"""Manual smoke test that calls both research-paper tools directly."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

from dotenv import load_dotenv


PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))
load_dotenv(PROJECT_DIR / ".env")

from tools import get_paper_details, search_papers  # noqa: E402


def print_json(title: str, payload: object) -> None:
    print(f"\n===== {title} =====")
    print(json.dumps(payload, ensure_ascii=False, indent=2))


async def main() -> int:
    parser = argparse.ArgumentParser(description="Call the paper-search tools without Codex.")
    parser.add_argument(
        "query",
        nargs="?",
        default="large language models in education",
        help="Research topic to search for.",
    )
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--from-year", type=int)
    parser.add_argument("--to-year", type=int)
    parser.add_argument("--open-access", action="store_true")
    parser.add_argument(
        "--sort-by",
        choices=("relevance", "newest", "citations"),
        default="relevance",
    )
    args = parser.parse_args()

    search_result = await search_papers(
        query=args.query,
        limit=args.limit,
        from_year=args.from_year,
        to_year=args.to_year,
        open_access_only=args.open_access,
        sort_by=args.sort_by,
    )
    print_json("search_papers", search_result)

    if not search_result.get("ok"):
        return 1

    papers = search_result.get("papers") or []
    if not papers:
        print("\nKhông có kết quả nên bỏ qua get_paper_details.")
        return 0

    paper_id = papers[0].get("paper_id")
    if not paper_id:
        print("\nKết quả đầu tiên không có paper_id.")
        return 1

    details_result = await get_paper_details(paper_id)
    print_json(f"get_paper_details({paper_id})", details_result)
    return 0 if details_result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))

