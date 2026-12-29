"""Python Assignment 2 - Student scores, average and bar chart.

Fetch student test scores from an API (or the bundled sample), calculate
the average score, and draw a bar chart.

Expected JSON: a list of {"name": ..., "score": ...} objects, or an
object with a "students"/"data" list of the same. Common key variants
(student/student_name, marks/test_score) are also accepted.

Chart: an SVG bar chart is always written with only the standard
library (assignments/Python_Assignment_2/output/student_scores.svg). If matplotlib is
installed, a PNG is written too.

  python3 assignments/Python_Assignment_2/student_scores.py --sample
  python3 assignments/Python_Assignment_2/student_scores.py --url https://example.com/scores.json
"""
from __future__ import annotations

import argparse
import html
import json
import os
import statistics
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SAMPLE = HERE / "sample_student_scores.json"
OUT_DIR = HERE / "output"


def fetch_json(url: str, timeout: int = 15) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": "accuknox-assignment/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        return json.loads(resp.read().decode("utf-8"))


def parse_scores(payload: object) -> list[dict]:
    rows = payload
    if isinstance(payload, dict):
        rows = payload.get("students") or payload.get("data") or []
    students = []
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        name = row.get("name") or row.get("student") or row.get("student_name")
        score = row.get("score", row.get("marks", row.get("test_score")))
        try:
            score = float(score)
        except (TypeError, ValueError):
            continue
        if name:
            students.append({"name": str(name), "score": score})
    return students


def average_score(students: list[dict]) -> float:
    if not students:
        raise ValueError("no student scores to average")
    return statistics.fmean(s["score"] for s in students)


def write_svg_chart(students: list[dict], avg: float, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    width, height, base, top = 720, 420, 360, 50
    max_score = max(max(s["score"] for s in students), avg, 100.0)
    slot = (width - 80) / len(students)
    bar_w = min(56, slot * 0.6)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             '<text x="360" y="28" text-anchor="middle" font-family="sans-serif" '
             'font-size="17" font-weight="bold">Student test scores</text>']
    for i, s in enumerate(students):
        h = (base - top) * s["score"] / max_score
        x = 40 + i * slot + (slot - bar_w) / 2
        parts.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{bar_w:.1f}" '
                     f'height="{h:.1f}" fill="#4C78A8"/>')
        parts.append(f'<text x="{x + bar_w / 2:.1f}" y="{base - h - 6:.1f}" '
                     f'text-anchor="middle" font-family="sans-serif" font-size="12">'
                     f'{s["score"]:g}</text>')
        parts.append(f'<text x="{x + bar_w / 2:.1f}" y="{base + 18}" '
                     f'text-anchor="middle" font-family="sans-serif" font-size="12">'
                     f'{html.escape(s["name"])}</text>')
    avg_y = base - (base - top) * avg / max_score
    parts.append(f'<line x1="40" y1="{avg_y:.1f}" x2="{width - 40}" y2="{avg_y:.1f}" '
                 'stroke="#E45756" stroke-width="2" stroke-dasharray="6 4"/>')
    parts.append(f'<text x="{width - 42}" y="{avg_y - 6:.1f}" text-anchor="end" '
                 f'font-family="sans-serif" font-size="12" fill="#E45756">'
                 f'Average = {avg:.2f}</text>')
    parts.append(f'<line x1="40" y1="{base}" x2="{width - 40}" y2="{base}" stroke="black"/>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def write_png_chart(students: list[dict], avg: float, path: Path) -> Path | None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return None
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar([s["name"] for s in students], [s["score"] for s in students], color="#4C78A8")
    ax.axhline(avg, color="#E45756", linestyle="--", label=f"Average = {avg:.2f}")
    ax.set_ylabel("Score"); ax.set_title("Student test scores"); ax.legend()
    fig.tight_layout(); fig.savefig(path); plt.close(fig)
    return path


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--url", default=os.environ.get("STUDENT_SCORES_API_URL"),
                   help="student scores API URL (or set STUDENT_SCORES_API_URL)")
    p.add_argument("--sample", action="store_true", help="use bundled sample JSON, no network")
    p.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = p.parse_args(argv)

    # Fetch from the API when one is configured; any failure (offline,
    # bad URL, unexpected payload with no usable rows) falls back to the
    # bundled sample so the assignment always runs end to end.
    payload = None
    if args.url and not args.sample:
        try:
            print(f"Fetching {args.url}")
            payload = fetch_json(args.url)
            if not parse_scores(payload):
                raise ValueError("API returned no usable student scores")
        except Exception as exc:
            print(f"API fetch failed ({exc}); using bundled sample data instead.")
            payload = None
    if payload is None:
        payload = json.loads(SAMPLE.read_text(encoding="utf-8"))

    students = parse_scores(payload)
    avg = average_score(students)
    for s in students:
        print(f"{s['name']:<15} {s['score']:g}")
    print(f"\nStudents: {len(students)}   Average score: {avg:.2f}")
    svg = write_svg_chart(students, avg, args.out_dir / "student_scores.svg")
    print(f"Bar chart (SVG): {svg}")
    png = write_png_chart(students, avg, args.out_dir / "student_scores.png")
    print(f"Bar chart (PNG): {png}" if png else "matplotlib not installed - PNG skipped, SVG is the chart.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
