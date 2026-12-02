"""Unit and API endpoint tests for the Famous Quotes web application."""

from __future__ import annotations

import unittest

from app import create_app
from quotes_service import load_quotes


class TestQuotesDatasetAndApi(unittest.TestCase):
    """Verify dataset integrity, service logic, and Flask routes."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.app = create_app()
        cls.app.config["TESTING"] = True
        cls.client = cls.app.test_client()
        cls.quotes = load_quotes()

    def test_dataset_has_exactly_100_unique_quotes(self) -> None:
        self.assertEqual(len(self.quotes), 100)
        ids = [q["id"] for q in self.quotes]
        texts = [q["text"].casefold() for q in self.quotes]
        self.assertEqual(len(set(ids)), 100)
        self.assertEqual(len(set(texts)), 100)
        for quote in self.quotes:
            self.assertTrue(quote["text"])
            self.assertTrue(quote["author"])
            self.assertGreaterEqual(len(quote["categories"]), 1)

    def test_home_page_renders(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("Words Worth Remembering", html)
        self.assertIn("styles.css", html)
        self.assertIn("app.js", html)

    def test_metadata_endpoint(self) -> None:
        response = self.client.get("/api/metadata")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["total_quotes"], 100)
        self.assertGreaterEqual(len(data["categories"]), 8)
        self.assertGreater(len(data["authors"]), 20)
        category_names = [item["name"] for item in data["categories"]]
        self.assertEqual(category_names, sorted(category_names, key=str.casefold))
        self.assertEqual(data["authors"], sorted(data["authors"], key=str.casefold))

    def test_quotes_unfiltered(self) -> None:
        response = self.client.get("/api/quotes")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["total"], 100)
        self.assertEqual(len(data["quotes"]), 100)

    def test_filter_by_author_case_insensitive_partial(self) -> None:
        response = self.client.get("/api/quotes?author=einstein")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertGreaterEqual(data["total"], 2)
        for quote in data["quotes"]:
            self.assertIn("einstein", quote["author"].casefold())

    def test_filter_by_single_and_multiple_categories(self) -> None:
        single_resp = self.client.get("/api/quotes?category=Science")
        self.assertEqual(single_resp.status_code, 200)
        single_data = single_resp.get_json()
        self.assertGreater(single_data["total"], 0)
        for quote in single_data["quotes"]:
            self.assertIn("Science", quote["categories"])

        multi_resp = self.client.get("/api/quotes?category=Science&category=Kindness")
        self.assertEqual(multi_resp.status_code, 200)
        multi_data = multi_resp.get_json()
        self.assertGreater(multi_data["total"], single_data["total"])
        for quote in multi_data["quotes"]:
            self.assertTrue(
                "Science" in quote["categories"] or "Kindness" in quote["categories"]
            )

        comma_resp = self.client.get("/api/quotes?category=Science,Kindness")
        self.assertEqual(comma_resp.status_code, 200)
        self.assertEqual(comma_resp.get_json()["total"], multi_data["total"])

    def test_combined_author_and_category_filter(self) -> None:
        response = self.client.get("/api/quotes?author=Einstein&category=Creativity")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertGreaterEqual(data["total"], 1)
        for quote in data["quotes"]:
            self.assertIn("Einstein", quote["author"])
            self.assertIn("Creativity", quote["categories"])

    def test_random_quote_and_exclude_id(self) -> None:
        first_resp = self.client.get("/api/quotes/random?author=Einstein")
        self.assertEqual(first_resp.status_code, 200)
        first_data = first_resp.get_json()
        first_id = first_data["quote"]["id"]
        self.assertGreater(first_data["matching_count"], 1)

        for _ in range(10):
            next_resp = self.client.get(
                f"/api/quotes/random?author=Einstein&exclude_id={first_id}"
            )
            self.assertEqual(next_resp.status_code, 200)
            next_data = next_resp.get_json()
            self.assertNotEqual(next_data["quote"]["id"], first_id)
            self.assertIn("Einstein", next_data["quote"]["author"])

    def test_random_quote_single_match_ignores_exclude_id(self) -> None:
        # Neil deGrasse Tyson has exactly 1 quote in the dataset.
        matches = self.client.get("/api/quotes?author=Neil%20deGrasse%20Tyson").get_json()
        self.assertEqual(matches["total"], 1)
        only_id = matches["quotes"][0]["id"]

        resp = self.client.get(
            f"/api/quotes/random?author=Neil%20deGrasse%20Tyson&exclude_id={only_id}"
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["quote"]["id"], only_id)

    def test_random_quote_no_matches_returns_404(self) -> None:
        response = self.client.get("/api/quotes/random?author=NonExistentAuthorXYZ")
        self.assertEqual(response.status_code, 404)
        self.assertIn("error", response.get_json())


if __name__ == "__main__":
    unittest.main()
