"""Offline competitor price report for Book Tracker.

Reads scraped book records from books.json and calculates summary metrics
without calling Firecrawl, external APIs, or any AI service.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

DEFAULT_DATA_FILE = Path(__file__).resolve().parent / "books.json"


def load_books(filepath: Path | str = DEFAULT_DATA_FILE) -> list[dict[str, Any]]:
    """Load and return the list of book dictionaries from a JSON file."""
    path = Path(filepath)
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON list of books in {path.name}.")
    return data


def count_books(books: list[dict[str, Any]]) -> int:
    """Return the total number of books."""
    return len(books)


def average_price(books: list[dict[str, Any]]) -> float:
    """Return the average price across all books (0.0 if the list is empty)."""
    if not books:
        return 0.0
    total_price = sum(book["price"] for book in books)
    return total_price / len(books)


def find_cheapest_book(books: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Return the book dictionary with the lowest price, or None if empty."""
    if not books:
        return None
    return min(books, key=lambda book: book["price"])


def count_five_star_books(books: list[dict[str, Any]]) -> int:
    """Return the number of books with a 5-star rating."""
    return sum(1 for book in books if book["rating"] == 5)


def summarize_by_category(books: list[dict[str, Any]]) -> dict[str, dict[str, float | int]]:
    """Return book count and average price for each category."""
    grouped_prices: dict[str, list[float]] = defaultdict(list)
    for book in books:
        grouped_prices[book["category"]].append(book["price"])

    summary: dict[str, dict[str, float | int]] = {}
    for category, prices in grouped_prices.items():
        summary[category] = {
            "count": len(prices),
            "average_price": sum(prices) / len(prices),
        }
    return summary


def format_report(books: list[dict[str, Any]]) -> str:
    """Build a human-readable report string from a list of book dictionaries."""
    total = count_books(books)
    avg = average_price(books)
    cheapest = find_cheapest_book(books)
    five_star_count = count_five_star_books(books)
    category_summary = summarize_by_category(books)

    lines = [
        "=== Book Tracker: Competitor Price Report ===",
        "",
        f"Total books:      {total}",
        f"Average price:    £{avg:.2f}",
    ]

    if cheapest is not None:
        lines.append(f"Cheapest book:    {cheapest['title']} (£{cheapest['price']:.2f})")
    else:
        lines.append("Cheapest book:    N/A")

    lines.extend(
        [
            f"Five-star books:  {five_star_count}",
            "",
            "Category Breakdown:",
            f"{'Category':<15} | {'Books':>5} | {'Average Price':>13}",
            f"{'-' * 15}-+-{'-' * 5}-+-{'-' * 13}",
        ]
    )

    for category, stats in category_summary.items():
        price_str = f"£{stats['average_price']:.2f}"
        lines.append(f"{category:<15} | {stats['count']:>5} | {price_str:>13}")

    lines.append(f"{'-' * 15}-+-{'-' * 5}-+-{'-' * 13}")
    all_price_str = f"£{avg:.2f}"
    lines.append(f"{'All':<15} | {total:>5} | {all_price_str:>13}")

    return "\n".join(lines)


def main(filepath: Path | str = DEFAULT_DATA_FILE) -> int:
    """Load books.json and print the offline price report."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    path = Path(filepath)
    try:
        books = load_books(path)
    except FileNotFoundError:
        print(f"Error: Could not find '{path.name}' at {path}.")
        print("To restore or regenerate books.json:")
        print("  1. Restore it from Git: git checkout -- books.json")
        print(
            "  2. Or re-collect it via Firecrawl MCP (Map https://books.toscrape.com "
            "first, then Scrape the Travel, Mystery, and Science category pages)."
        )
        return 1
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"Error: Could not read valid book data from '{path.name}': {exc}")
        return 1

    print(format_report(books))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
