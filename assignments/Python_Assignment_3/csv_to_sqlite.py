"""Python Assignment 3 - CSV data import to SQLite.

Read user information (name, email) from a CSV file and insert it into a
SQLite database. Rows with a missing/invalid email are skipped and
reported; duplicate emails are ignored (email is UNIQUE), so re-running
the import is safe.

  python3 assignments/Python_Assignment_3/csv_to_sqlite.py            # bundled sample CSV
  python3 assignments/Python_Assignment_3/csv_to_sqlite.py users.csv --db output/users.db
"""
from __future__ import annotations

import argparse
import csv
import re
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SAMPLE_CSV = HERE / "users.csv"
DEFAULT_DB = HERE / "output" / "users.db"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def read_users(csv_path: Path) -> tuple[list[dict], list[str]]:
    users, skipped = [], []
    with csv_path.open(newline="", encoding="utf-8-sig") as fh:
        for line_no, row in enumerate(csv.DictReader(fh), start=2):
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()
            if not name or not EMAIL_RE.match(email):
                skipped.append(f"line {line_no}: name={name!r} email={email!r}")
                continue
            users.append({"name": name, "email": email})
    return users, skipped


def import_users(users: list[dict], db_path: Path) -> int:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS users ("
            " id INTEGER PRIMARY KEY AUTOINCREMENT,"
            " name TEXT NOT NULL, email TEXT NOT NULL UNIQUE)")
        before = conn.total_changes
        conn.executemany(
            "INSERT OR IGNORE INTO users (name, email) VALUES (:name, :email)", users)
        return conn.total_changes - before


def display_users(db_path: Path) -> list[tuple]:
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute("SELECT id, name, email FROM users ORDER BY id").fetchall()
    for uid, name, email in rows:
        print(f"{uid:>3}  {name:<25} {email}")
    print(f"\n{len(rows)} user(s) in {db_path}")
    return rows


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", nargs="?", type=Path, default=SAMPLE_CSV)
    p.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = p.parse_args(argv)

    users, skipped = read_users(args.csv)
    inserted = import_users(users, args.db)
    print(f"Read {len(users)} valid row(s) from {args.csv}, inserted {inserted} new row(s).")
    for s in skipped:
        print(f"Skipped invalid {s}")
    print()
    display_users(args.db)
    return 0


if __name__ == "__main__":
    sys.exit(main())
