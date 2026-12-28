"""
course_data.py
Loads course_catalog.csv and provides plain Python functions to retrieve
course information. No AI code lives here, so this file can be tested on its
own without an API key.

The CSV is the only source of course information. Nothing is hardcoded.
"""

import csv
from pathlib import Path

CSV_FILE = Path(__file__).with_name("course_catalog.csv")


def load_courses(csv_path: Path | None = None) -> list[dict]:
    """Read the CSV and return a list of course dictionaries."""
    path = Path(csv_path) if csv_path else CSV_FILE
    if not path.exists():
        raise FileNotFoundError(f"Could not find the course data file: {path}")

    courses = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            courses.append(
                {
                    "course_id": row["course_id"].strip().upper(),
                    "course_name": row["course_name"].strip(),
                    "category": row["category"].strip(),
                    "fee_inr": int(row["fee_inr"]),
                    "duration_hours": int(row["duration_hours"]),
                    "level": row["level"].strip(),
                    "seats_available": int(row["seats_available"]),
                }
            )
    return courses


COURSES = load_courses()

CATEGORIES = sorted({c["category"] for c in COURSES})
LEVELS = sorted({c["level"] for c in COURSES})


# --------------------------------------------------------------------------
# The three retrieval functions the assignment asks for
# --------------------------------------------------------------------------

def get_course_details(course_id: str) -> dict | None:
    """Return one course by its ID (e.g. 'C105'), or None if there is no match."""
    wanted = str(course_id).strip().upper()
    for course in COURSES:
        if course["course_id"] == wanted:
            return course
    return None


def list_courses(category: str) -> list[dict]:
    """Return every course in the given category, or an empty list if none match."""
    wanted = str(category).strip().lower()
    return [c for c in COURSES if c["category"].lower() == wanted]


def recommend_courses(max_fee: int, level: str) -> list[dict]:
    """Return courses at or below max_fee, in the given level, with seats left.

    Results are sorted cheapest first.
    """
    wanted_level = str(level).strip().lower()
    matches = [
        c
        for c in COURSES
        if c["fee_inr"] <= int(max_fee)
        and c["level"].lower() == wanted_level
        and c["seats_available"] > 0
    ]
    return sorted(matches, key=lambda c: c["fee_inr"])


# --------------------------------------------------------------------------
# Formatting helpers, so the agent reads clean text instead of raw dicts
# --------------------------------------------------------------------------

def format_course(course: dict) -> str:
    """One course as a readable block of text."""
    return (
        f"Course ID: {course['course_id']}\n"
        f"Course name: {course['course_name']}\n"
        f"Category: {course['category']}\n"
        f"Fee: Rs. {course['fee_inr']:,}\n"
        f"Duration: {course['duration_hours']} hours\n"
        f"Level: {course['level']}\n"
        f"Seats available: {course['seats_available']}"
    )


def format_course_list(courses: list[dict]) -> str:
    """A numbered list of courses, one line each."""
    lines = []
    for i, c in enumerate(courses, start=1):
        lines.append(
            f"{i}. {c['course_id']} - {c['course_name']} | "
            f"{c['category']} | Rs. {c['fee_inr']:,} | "
            f"{c['duration_hours']} hours | {c['level']} | "
            f"seats available: {c['seats_available']}"
        )
    return "\n".join(lines)
