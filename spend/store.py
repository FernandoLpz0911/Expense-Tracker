"""Expenses live in one SQLite table. The amount is cents and the database
itself refuses anything at or below zero, so bad data cannot get in even past
the parser."""
import json
import sqlite3
from datetime import date as date_type
from pathlib import Path

from .money import BadAmount, parse_cents


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cents INTEGER NOT NULL CHECK (cents > 0),
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            note TEXT NOT NULL DEFAULT ''
        )
    """)
    conn.commit()
    return conn


def _check_date(text: str) -> str:
    """Accept only a real YYYY-MM-DD date, so "whenever" cannot be stored."""
    try:
        return date_type.fromisoformat(text).isoformat()
    except ValueError:
        raise BadAmount(f"{text!r} is not a date like 2026-03-01")


def add(conn, amount, category, when=None, note=""):
    cents = parse_cents(amount)
    day = _check_date(when) if when else date_type.today().isoformat()
    category = (category or "").strip() or "uncategorized"
    cursor = conn.execute(
        "INSERT INTO expenses (cents, category, date, note) VALUES (?, ?, ?, ?)",
        (cents, category, day, note.strip()),
    )
    conn.commit()
    return cursor.lastrowid


def all_expenses(conn):
    return conn.execute("SELECT * FROM expenses ORDER BY date, id").fetchall()


def in_month(conn, month):
    """Rows whose date falls in a YYYY-MM month."""
    if len(month) != 7 or month[4] != "-":
        raise BadAmount(f"{month!r} is not a month like 2026-03")
    return conn.execute(
        "SELECT * FROM expenses WHERE date LIKE ? ORDER BY date, id", (f"{month}-%",)
    ).fetchall()


def total(rows) -> int:
    return sum(row["cents"] for row in rows)


def delete(conn, expense_id) -> bool:
    changed = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,)).rowcount
    conn.commit()
    return changed > 0


def import_legacy(conn, path: str) -> tuple[int, int]:
    """
    Read the old expenses.json once. Returns (added, skipped). Rows that the old
    free-for-all let in but the new rules reject (no amount, a bad date) are
    counted as skipped rather than silently dropped.
    """
    data = json.loads(Path(path).read_text())
    added = skipped = 0
    for row in data:
        try:
            add(conn, row.get("amount"), row.get("category", ""), row.get("date"))
            added += 1
        except (BadAmount, AttributeError, TypeError):
            skipped += 1
    return added, skipped
