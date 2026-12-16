# Book Tracker

An offline Python reporting tool and structured dataset for comparing bookshop prices against a competitor website ([Books to Scrape](https://books.toscrape.com)).

---

## Project Purpose

A bookshop owner wants to benchmark their book prices against a competitor across three specific categories (**Travel**, **Mystery**, and **Science**). This project collects the competitor's catalogue data using the Firecrawl MCP server, stores the structured records locally in `books.json`, and provides a reusable, completely offline Python script (`report.py`) to compute price and rating summaries.

---

## Technologies Used

- **Python 3.14+** (standard library: `json`, `pathlib`, `collections`, `sys`)
- **uv** — Python project and virtual environment manager
- **pytest** — Automated unit testing framework
- **Firecrawl MCP Server** (via Google Antigravity) — Used only during the data-collection step (`firecrawl_map` and `firecrawl_scrape`)

---

## Project Structure

```text
book-tracker/
├── books.json              # Scraped competitor book catalogue (57 books across 3 categories)
├── report.py               # Offline Python report generator with reusable calculation functions
├── tests/
│   └── test_report.py      # Pytest unit tests using small made-up book datasets
├── verification.md         # Manual data verification checklist (Travel, Mystery, Science)
├── main.py                 # Default uv starter script
├── pyproject.toml          # Project configuration, pytest pythonpath, and dev dependencies
├── uv.lock                 # Locked dependency versions
├── .python-version         # Pinned Python version (3.14)
├── .gitignore              # Git ignore rules (.venv, __pycache__, build artifacts)
└── README.md               # Project documentation
```

---

## Installation

1. Clone or open the repository locally.
2. Ensure [uv](https://docs.astral.sh/uv/) is installed (`uv --version`).
3. Sync the virtual environment and dev dependencies from the project root:

```bash
uv sync
```

---

## Running the Offline Report

Run the report from the project root:

```bash
uv run python report.py
```

### Offline Guarantee

`report.py` works **100% offline**. It reads only the local `books.json` file using Python's built-in `json` module and dynamically calculates every metric. It does **not** call Firecrawl, any external API, any LLM, or require any API key.

If `books.json` is missing, `report.py` prints a clear message explaining how to restore or regenerate it without crashing with a traceback.

---

## Running Automated Tests

Run the pytest suite from the project root:

```bash
uv run pytest
```

All tests in `tests/test_report.py` test the reusable functions in `report.py` (`count_books`, `average_price`, `find_cheapest_book`, `count_five_star_books`, `summarize_by_category`, and graceful missing-file handling in `main`) using small, self-contained lists of made-up book dictionaries rather than the scraped `books.json`.

---

## Collected Categories

Data was collected from **4 targeted pages** across the three requested categories on `https://books.toscrape.com`:

| Category | Source URL(s) | Books Collected |
| :--- | :--- | :---: |
| **Travel** | `https://books.toscrape.com/catalogue/category/books/travel_2/index.html` | 11 |
| **Mystery** | `https://books.toscrape.com/catalogue/category/books/mystery_3/index.html`<br>`https://books.toscrape.com/catalogue/category/books/mystery_3/page-2.html` | 32 |
| **Science** | `https://books.toscrape.com/catalogue/category/books/science_22/index.html` | 14 |
| **Total** | **4 pages** | **57** |

Each record in `books.json` contains exactly five validated keys:

```json
{
  "title": "The Origin of Species",
  "category": "Science",
  "price": 10.01,
  "rating": 4,
  "in_stock": true
}
```

---

## Re-collecting Data with Firecrawl MCP

If you need to refresh `books.json` using the connected Firecrawl MCP server in Google Antigravity:

1. **Map first (`firecrawl_map` only):** Call `firecrawl_map` on `https://books.toscrape.com` (with `search: "category/books"`) to discover the exact URLs for the **Travel**, **Mystery** (including pagination `page-2.html`), and **Science** categories.
2. **Review and approve URLs:** Confirm that only the three target categories (and their pagination pages) are selected — excluding unrelated categories like `science-fiction_16`.
3. **Scrape individual pages (`firecrawl_scrape` only):** Call `firecrawl_scrape` with `formats: ["rawHtml"]` on each approved category page. Using `rawHtml` ensures complete, untruncated `title` attributes and exact `star-rating` classes. Never use `firecrawl_crawl`.
4. **Extract and validate:** Parse the five required fields (`title`, `category`, `price`, `rating`, `in_stock`), verify there are no missing values, truncated titles, or duplicates, and write the result to `books.json`.
5. **Keep secrets safe:** Store your Firecrawl API key only in your local Antigravity MCP configuration (`~/.gemini/config/mcp_config.json`), never in project files or Git history.

### Why `Map` Must Be Used Before `Scrape`

- **Precision:** `books.toscrape.com` has 50 categories and 1,000+ pages. Mapping first discovers the exact category slugs (`travel_2`, `mystery_3`, `science_22`) and pagination URLs (`mystery_3/page-2.html`) without guessing URLs or accidentally scraping the wrong category (such as `science-fiction_16`).
- **Efficiency & Scope Control:** Scraping only the 4 mapped category pages avoids crawling the entire website, saves Firecrawl credits, and keeps the data collection tightly scoped to the assignment requirements.

---

## Manual Data Verification

`verification.md` provides a structured checklist to manually verify `books.json` against the live pages on `https://books.toscrape.com`, including:

- Expected vs. actual book counts per category.
- Spot-check tables for **3 books from each category** comparing `title`, `category`, `price`, `rating`, and `in_stock`.
- A section to document any discrepancies or corrections.

**Current Manual Verification Status:** **Pending** — automated schema and count validation passed, and `verification.md` is ready for the author to complete manual spot-checks against the live website.
