# AccuKnox Assignment Sections

All sections of the AI Security Engineer Trainee problem statement,
in one place. Everything runs offline with the Python standard
library (matplotlib only for the Assignment 2 PNG chart; an SVG chart
is always produced as a fallback). Re-running any assignment is safe:
database writes use `UNIQUE` constraints with `INSERT OR IGNORE`, so
no duplicate rows are created.

| Section | Folder / file | What it does | Run |
|---|---|---|---|
| Python Assignment 1 – REST API and SQLite | [`Python_Assignment_1/`](Python_Assignment_1/) | Fetches books (title, author, publication year) from the Open Library REST API, stores them in SQLite, displays them. `--sample` runs offline with bundled JSON; live fetch failure also falls back to the sample. | `python3 assignments/Python_Assignment_1/books_api_sqlite.py --sample` |
| Python Assignment 2 – Student scores and bar chart | [`Python_Assignment_2/`](Python_Assignment_2/) | Fetches student scores from an API when `--url` / `STUDENT_SCORES_API_URL` is set, otherwise (or on any fetch failure) uses the bundled sample; prints the average and writes a bar chart PNG (matplotlib) + SVG. | `python3 assignments/Python_Assignment_2/student_scores.py --sample` |
| Python Assignment 3 – CSV and SQLite | [`Python_Assignment_3/`](Python_Assignment_3/) | Reads users (name, email) from CSV, validates emails, inserts into SQLite ignoring duplicates, displays the table. | `python3 assignments/Python_Assignment_3/csv_to_sqlite.py` |
| AI/ML theory answers | [`AI_ML_Theory.md`](AI_ML_Theory.md) | Honest self-rating (LLM/DL = C, AI/ML = B), LLM chatbot architecture, vector databases and choice (ChromaDB), links to most complex Python/database code. | — |
| AskDocs project explanation | [`AskDocs_Explanation.md`](AskDocs_Explanation.md) | What AskDocs is and why it was challenging (3 lines). | — |

Sample data lives next to each script (`sample_books.json`,
`sample_student_scores.json`, `users.csv`). Generated databases and
charts are written to each assignment's `output/` folder.

Tests for all three assignments (including duplicate-row and
API-fallback behaviour) are in
[`../tests/test_assignments.py`](../tests/test_assignments.py):

```bash
python3 -m unittest discover -s tests -v
```
