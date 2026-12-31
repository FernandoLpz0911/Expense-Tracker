import io
import sqlite3

import pytest

from spend import store
from spend.cli import build_parser, run
from spend.money import BadAmount, format_cents, parse_cents


# The inputs that broke the first version.
@pytest.mark.parametrize("bad", ["-5", "0", "0.00", "nan", "NaN", "inf", "", "lunch", "$-1"])
def test_bad_amounts_are_refused(bad):
    with pytest.raises(BadAmount):
        parse_cents(bad)


def test_good_amounts_become_cents():
    assert parse_cents("12.50") == 1250
    assert parse_cents("$3") == 300
    assert parse_cents("0.1") == 10
    assert parse_cents(" 1.005 ") == 101  # rounds half up
    assert format_cents(1250) == "$12.50"


def test_database_refuses_a_zero_or_negative_amount_even_past_the_parser():
    conn = store.connect(":memory:")
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO expenses (cents, category, date) VALUES (0, 'x', '2026-01-01')")
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO expenses (cents, category, date) VALUES (-5, 'x', '2026-01-01')")


def test_bad_date_is_refused():
    conn = store.connect(":memory:")
    with pytest.raises(BadAmount):
        store.add(conn, "5", "food", when="whenever")


def test_add_list_month_and_total():
    conn = store.connect(":memory:")
    store.add(conn, "10", "food", when="2026-03-01")
    store.add(conn, "5.50", "food", when="2026-03-15")
    store.add(conn, "100", "rent", when="2026-04-01")
    assert store.total(store.all_expenses(conn)) == 11550
    march = store.in_month(conn, "2026-03")
    assert len(march) == 2
    assert store.total(march) == 1550


def test_empty_category_becomes_uncategorized():
    conn = store.connect(":memory:")
    store.add(conn, "5", "")
    assert store.all_expenses(conn)[0]["category"] == "uncategorized"


def test_delete():
    conn = store.connect(":memory:")
    expense_id = store.add(conn, "5", "food", when="2026-01-01")
    assert store.delete(conn, expense_id) is True
    assert store.delete(conn, expense_id) is False
    assert store.all_expenses(conn) == []


def _run(db, *argv):
    out = io.StringIO()
    args = build_parser().parse_args(list(argv))
    args.db = db
    run(args, out=out)
    return out.getvalue()


def test_full_run_through_the_cli(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # away from the repo's own expenses.json
    db = str(tmp_path / "test.db")
    assert "Added #1" in _run(db, "add", "12.50", "lunch")
    # An earlier date sorts first, so the confirmation must show this row's own amount.
    assert "Added #2" in (added := _run(db, "add", "40", "gas", "--date", "2026-03-02", "--note", "fill up"))
    assert "$40.00" in added
    listing = _run(db, "list")
    assert "lunch" in listing and "$52.50" in listing
    assert "gas" in _run(db, "month", "2026-03")
    assert "fill up" in _run(db, "list")
    csv_file = tmp_path / "out.csv"
    assert "Wrote 2" in _run(db, "export", str(csv_file))
    assert "dollars" in csv_file.read_text() and "12.50" in csv_file.read_text()
    assert "Deleted." in _run(db, "delete", "1")
    assert "lunch" not in _run(db, "list")


def test_legacy_import_skips_bad_rows(tmp_path):
    conn = store.connect(":memory:")
    legacy = tmp_path / "expenses.json"
    legacy.write_text('[{"amount": 300.0, "category": "", "date": "2025-06-18"},'
                      ' {"amount": "nan", "category": "x", "date": "2025-06-18"},'
                      ' {"amount": 10, "category": "food", "date": "bad-date"}]')
    added, skipped = store.import_legacy(conn, str(legacy))
    assert added == 1
    assert skipped == 2
