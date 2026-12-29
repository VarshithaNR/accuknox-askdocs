import importlib.util
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSIGN = ROOT / "assignments"


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ASSIGN / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


a1 = load("books_api_sqlite", "Python_Assignment_1/books_api_sqlite.py")
a2 = load("student_scores", "Python_Assignment_2/student_scores.py")
a3 = load("csv_to_sqlite", "Python_Assignment_3/csv_to_sqlite.py")


class TestAssignment1(unittest.TestCase):
    def test_parse_openlibrary_and_plain_list(self):
        payload = json.loads((ASSIGN / "Python_Assignment_1/sample_books.json").read_text())
        books = a1.parse_books(payload)
        self.assertEqual(len(books), 6)
        self.assertEqual(books[0]["author"], "Eric Matthes")
        plain = a1.parse_books([{"title": "T", "author": "A", "publication_year": 2020}])
        self.assertEqual(plain, [{"title": "T", "author": "A", "publication_year": 2020}])

    def test_store_no_duplicate_rows_on_rerun(self):
        books = a1.parse_books([{"title": "T", "author": "A", "publication_year": 2020}])
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / "books.db"
            self.assertEqual(a1.store_books(books, db), 1)
            self.assertEqual(a1.store_books(books, db), 0)  # rerun inserts nothing
            self.assertEqual(len(a1.display_books(db)), 1)


class TestAssignment2(unittest.TestCase):
    def test_parse_average_and_chart(self):
        payload = json.loads(
            (ASSIGN / "Python_Assignment_2/sample_student_scores.json").read_text())
        students = a2.parse_scores(payload)
        self.assertEqual(len(students), 8)
        self.assertAlmostEqual(a2.average_score(students), 79.75)
        with tempfile.TemporaryDirectory() as td:
            svg = a2.write_svg_chart(students, 79.75, Path(td) / "chart.svg")
            self.assertIn("Average = 79.75", svg.read_text())
            png = a2.write_png_chart(students, 79.75, Path(td) / "chart.png")
            if png is not None:  # matplotlib present in this environment
                self.assertTrue(png.read_bytes().startswith(b"\x89PNG"))

    def test_api_failure_falls_back_to_sample(self):
        with tempfile.TemporaryDirectory() as td:
            rc = a2.main(["--url", "http://127.0.0.1:9/scores.json",
                          "--out-dir", td])
            self.assertEqual(rc, 0)
            self.assertTrue((Path(td) / "student_scores.svg").exists())


class TestAssignment3(unittest.TestCase):
    def test_csv_validation_and_no_duplicates(self):
        users, skipped = a3.read_users(ASSIGN / "Python_Assignment_3/users.csv")
        self.assertEqual(len(users), 6)       # includes one duplicate email row
        self.assertEqual(len(skipped), 1)     # invalid email row
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / "users.db"
            self.assertEqual(a3.import_users(users, db), 5)
            self.assertEqual(a3.import_users(users, db), 0)  # rerun: no duplicates
            with sqlite3.connect(db) as conn:
                self.assertEqual(
                    conn.execute("SELECT COUNT(*) FROM users").fetchone()[0], 5)


if __name__ == "__main__":
    unittest.main()
