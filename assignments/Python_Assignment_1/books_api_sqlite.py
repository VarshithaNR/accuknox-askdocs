"""Python Assignment 1 - REST API and SQLite.

Fetch books (title, author, publication year) from a REST API, store them
in a local SQLite database, and display the stored rows.

Default API: Open Library search (free, no key).
  https://openlibrary.org/search.json?q=python&limit=10
Its JSON has a "docs" list; each doc may have "title", "author_name"
(list) and "first_publish_year". The parser also accepts a plain JSON
list of {"title": ..., "author": ..., "publication_year": ...} objects,
so any similar books API works with --url.

Offline / reproducible run with the bundled sample response:
  python3 assignments/Python_Assignment_1/books_api_sqlite.py --sample
Live run:
  python3 assignments/Python_Assignment_1/books_api_sqlite.py --query "machine learning"
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_DB = HERE / "output" / "books.db"
SAMPLE = HERE / "sample_books.json"
API = "https://openlibrary.org/search.json"


def fetch_json(url: str, timeout: int = 15) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": "accuknox-assignment/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - fixed https API / user-supplied URL
        return json.loads(resp.read().decode("utf-8"))


def parse_books(payload: object) -> list[dict]:
    """Normalise Open Library or plain-list payloads to title/author/year."""
    docs = payload.get("docs", []) if isinstance(payload, dict) else payload
    books = []
    for doc in docs or []:
        if not isinstance(doc, dict):
            continue
        title = str(doc.get("title", "")).strip()
        if not title:
            continue
        author = doc.get("author", "")
        if not author and isinstance(doc.get("author_name"), list):
            author = ", ".join(str(a) for a in doc["author_name"])
        year = doc.get("publication_year", doc.get("first_publish_year"))
        try:
            year = int(year) if year is not None else None
        except (TypeError, ValueError):
            year = None
        books.append({"title": title, "author": str(author).strip() or "Unknown",
                      "publication_year": year})
    return books


def store_books(books: list[dict], db_path: Path) -> int:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS books ("
            " id INTEGER PRIMARY KEY AUTOINCREMENT,"
            " title TEXT NOT NULL, author TEXT NOT NULL,"
            " publication_year INTEGER,"
            " UNIQUE(title, author))"
        )
        before = conn.total_changes
        conn.executemany(
            "INSERT OR IGNORE INTO books (title, author, publication_year)"
            " VALUES (:title, :author, :publication_year)", books)
        return conn.total_changes - before


def display_books(db_path: Path) -> list[tuple]:
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            "SELECT title, author, publication_year FROM books"
            " ORDER BY publication_year IS NULL, publication_year, title").fetchall()
    print(f"{'Title':<45} {'Author':<30} Year")
    print("-" * 82)
    for title, author, year in rows:
        print(f"{title[:44]:<45} {author[:29]:<30} {year if year else '-'}")
    print(f"\n{len(rows)} book(s) in {db_path}")
    return rows


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--query", default="python programming")
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--url", help="custom books API URL (overrides --query)")
    p.add_argument("--sample", action="store_true", help="use bundled sample JSON, no network")
    p.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = p.parse_args(argv)

    if args.sample:
        payload = json.loads(SAMPLE.read_text(encoding="utf-8"))
    else:
        url = args.url or f"{API}?{urllib.parse.urlencode({'q': args.query, 'limit': args.limit})}"
        print(f"Fetching {url}")
        try:
            payload = fetch_json(url)
        except Exception as exc:  # network down etc. - fall back, don't crash
            print(f"API fetch failed ({exc}); using bundled sample data instead.")
            payload = json.loads(SAMPLE.read_text(encoding="utf-8"))

    books = parse_books(payload)
    inserted = store_books(books, args.db)
    print(f"Parsed {len(books)} book(s), inserted {inserted} new row(s).\n")
    display_books(args.db)
    return 0


if __name__ == "__main__":
    sys.exit(main())
