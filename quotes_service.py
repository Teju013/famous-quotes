"""Quote loading, validation, metadata extraction, and filtering utilities."""

from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path
from typing import Any

DEFAULT_DATA_PATH = Path(__file__).resolve().parent / "data" / "quotes.json"


def load_quotes(data_path: Path | None = None) -> list[dict[str, Any]]:
    """Load and validate the quotes dataset from JSON."""
    path = Path(data_path) if data_path is not None else DEFAULT_DATA_PATH
    with path.open("r", encoding="utf-8") as handle:
        raw_quotes = json.load(handle)

    if not isinstance(raw_quotes, list) or not raw_quotes:
        raise ValueError("Quotes dataset must be a non-empty JSON array.")

    seen_ids: set[int] = set()
    validated: list[dict[str, Any]] = []

    for index, item in enumerate(raw_quotes):
        if not isinstance(item, dict):
            raise ValueError(f"Quote at index {index} must be an object.")

        quote_id = item.get("id")
        text = str(item.get("text", "")).strip()
        author = str(item.get("author", "")).strip()
        categories = item.get("categories")

        if not isinstance(quote_id, int) or quote_id in seen_ids:
            raise ValueError(f"Invalid or duplicate quote id at index {index}: {quote_id!r}")
        if not text:
            raise ValueError(f"Quote {quote_id} is missing non-empty text.")
        if not author:
            raise ValueError(f"Quote {quote_id} is missing an author.")
        if not isinstance(categories, list) or not categories:
            raise ValueError(f"Quote {quote_id} must define at least one category.")

        cleaned_categories = [str(cat).strip() for cat in categories if str(cat).strip()]
        if not cleaned_categories:
            raise ValueError(f"Quote {quote_id} has only empty category names.")

        seen_ids.add(quote_id)
        validated.append(
            {
                "id": quote_id,
                "text": text,
                "author": author,
                "categories": cleaned_categories,
            }
        )

    return validated


def get_metadata(quotes: list[dict[str, Any]]) -> dict[str, Any]:
    """Return sorted category counts, sorted unique authors, and total count."""
    category_counts: Counter[str] = Counter()
    authors_set: set[str] = set()

    for quote in quotes:
        authors_set.add(quote["author"])
        for category in quote["categories"]:
            category_counts[category] += 1

    categories = [
        {"name": name, "count": category_counts[name]}
        for name in sorted(category_counts.keys(), key=str.casefold)
    ]
    authors = sorted(authors_set, key=str.casefold)

    return {
        "total_quotes": len(quotes),
        "categories": categories,
        "authors": authors,
    }


def filter_quotes(
    quotes: list[dict[str, Any]],
    author: str = "",
    categories: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Filter quotes by author substring and/or matching categories (OR across categories)."""
    author_query = author.strip().casefold()
    selected_categories = {
        cat.strip().casefold() for cat in (categories or []) if cat and cat.strip()
    }

    results: list[dict[str, Any]] = []
    for quote in quotes:
        if author_query and author_query not in quote["author"].casefold():
            continue

        if selected_categories:
            quote_cats = {cat.casefold() for cat in quote["categories"]}
            if not (selected_categories & quote_cats):
                continue

        results.append(quote)

    return results


def pick_random_quote(
    quotes: list[dict[str, Any]],
    exclude_id: int | None = None,
) -> dict[str, Any] | None:
    """Pick a random quote, avoiding exclude_id when alternatives exist."""
    if not quotes:
        return None

    if exclude_id is not None and len(quotes) > 1:
        candidates = [quote for quote in quotes if quote["id"] != exclude_id]
        if candidates:
            return random.choice(candidates)

    return random.choice(quotes)
