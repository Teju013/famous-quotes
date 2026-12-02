"""Flask web application for browsing and searching 100 famous quotes."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from flask import Flask, jsonify, render_template, request

from quotes_service import (
    filter_quotes,
    get_metadata,
    load_quotes,
    pick_random_quote,
)


def _parse_category_params(raw_values: list[str]) -> list[str]:
    """Normalize repeated and comma-separated category query parameters."""
    categories: list[str] = []
    for value in raw_values:
        for part in value.split(","):
            cleaned = part.strip()
            if cleaned:
                categories.append(cleaned)
    return categories


def create_app(data_path: Path | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__)
    quotes: list[dict[str, Any]] = load_quotes(data_path)
    metadata = get_metadata(quotes)

    @app.get("/")
    def index() -> str:
        """Render the main quotes explorer page."""
        return render_template("index.html")

    @app.get("/api/metadata")
    def api_metadata():
        """Return total quote count, available categories, and authors."""
        return jsonify(metadata)

    @app.get("/api/quotes")
    def api_quotes():
        """Return all quotes matching optional author and category filters."""
        author = request.args.get("author", "")
        categories = _parse_category_params(request.args.getlist("category"))
        matched = filter_quotes(quotes, author=author, categories=categories)
        return jsonify({"quotes": matched, "total": len(matched)})

    @app.get("/api/quotes/random")
    def api_random_quote():
        """Return a random quote matching optional author and category filters."""
        author = request.args.get("author", "")
        categories = _parse_category_params(request.args.getlist("category"))
        exclude_id = request.args.get("exclude_id", type=int)

        matched = filter_quotes(quotes, author=author, categories=categories)
        selected = pick_random_quote(matched, exclude_id=exclude_id)
        if selected is None:
            return (
                jsonify({"error": "No quotes match the current search criteria."}),
                404,
            )

        return jsonify({"quote": selected, "matching_count": len(matched)})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
