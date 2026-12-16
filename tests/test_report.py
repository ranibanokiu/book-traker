"""Automated unit tests for the reusable calculation functions in report.py.

All tests use small, self-contained lists of made-up book dictionaries rather
than reading the scraped books.json file.
"""

from pathlib import Path

import pytest

from report import (
    average_price,
    count_books,
    count_five_star_books,
    find_cheapest_book,
    main,
    summarize_by_category,
)

SAMPLE_BOOKS = [
    {
        "title": "Wandering the Alps",
        "category": "Travel",
        "price": 20.00,
        "rating": 5,
        "in_stock": True,
    },
    {
        "title": "Clues in the Fog",
        "category": "Mystery",
        "price": 12.50,
        "rating": 3,
        "in_stock": True,
    },
    {
        "title": "Atoms Explained",
        "category": "Science",
        "price": 15.50,
        "rating": 5,
        "in_stock": False,
    },
    {
        "title": "Midnight Alibi",
        "category": "Mystery",
        "price": 32.00,
        "rating": 4,
        "in_stock": True,
    },
]


def test_total_book_count():
    """Verify count_books returns the exact number of books in the list."""
    assert count_books(SAMPLE_BOOKS) == 4


def test_average_price():
    """Verify average_price computes the mean price across all books."""
    # (20.00 + 12.50 + 15.50 + 32.00) / 4 = 80.00 / 4 = 20.00
    assert average_price(SAMPLE_BOOKS) == pytest.approx(20.00)


def test_cheapest_book():
    """Verify find_cheapest_book identifies the book with the lowest price."""
    cheapest = find_cheapest_book(SAMPLE_BOOKS)
    assert cheapest is not None
    assert cheapest["title"] == "Clues in the Fog"
    assert cheapest["price"] == 12.50


def test_five_star_book_count():
    """Verify count_five_star_books counts only books with rating == 5."""
    assert count_five_star_books(SAMPLE_BOOKS) == 2


def test_zero_five_star_books():
    """Verify count_five_star_books returns 0 when no book has a 5-star rating."""
    books_without_five_stars = [
        {
            "title": "Rainy Roadtrip",
            "category": "Travel",
            "price": 18.00,
            "rating": 2,
            "in_stock": True,
        },
        {
            "title": "Quiet Detective",
            "category": "Mystery",
            "price": 24.00,
            "rating": 4,
            "in_stock": True,
        },
    ]
    assert count_five_star_books(books_without_five_stars) == 0


def test_summarize_by_category():
    """Verify summarize_by_category calculates per-category counts and averages."""
    summary = summarize_by_category(SAMPLE_BOOKS)
    assert summary["Travel"]["count"] == 1
    assert summary["Travel"]["average_price"] == pytest.approx(20.00)
    assert summary["Mystery"]["count"] == 2
    assert summary["Mystery"]["average_price"] == pytest.approx(22.25)
    assert summary["Science"]["count"] == 1
    assert summary["Science"]["average_price"] == pytest.approx(15.50)


def test_missing_file_handled_gracefully(tmp_path: Path, capsys):
    """Verify main() prints a helpful message without crashing when books.json is missing."""
    missing_file = tmp_path / "does_not_exist.json"
    exit_code = main(missing_file)
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Could not find" in captured.out
    assert "Traceback" not in captured.out
    assert "Traceback" not in captured.err
