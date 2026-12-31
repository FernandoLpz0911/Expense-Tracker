"""The command line: spend add, list, month, delete, export."""
import argparse
import csv
import os
import sys
from pathlib import Path

from . import store
from .money import BadAmount, format_cents, parse_cents


def database_path() -> str:
    """One database per user, in the home folder. SPEND_DB overrides it, which
    is what the tests use so they never touch your real data."""
    return os.environ.get("SPEND_DB") or str(Path.home() / ".spend.db")


def _print_rows(rows, out):
    if not rows:
        print("Nothing recorded.", file=out)
        return
    for row in rows:
        note = f"  {row['note']}" if row["note"] else ""
        print(f"{row['id']:>4}  {row['date']}  {format_cents(row['cents']):>10}  {row['category']}{note}", file=out)
    print(f"Total: {format_cents(store.total(rows))}", file=out)


def run(args, out=sys.stdout) -> int:
    conn = store.connect(args.db)
    # Bring the old expenses.json across the first time, if one is sitting here.
    legacy = Path("expenses.json")
    if args.db != ":memory:" and not store.all_expenses(conn) and legacy.exists():
        added, skipped = store.import_legacy(conn, str(legacy))
        if added or skipped:
            print(f"Imported {added} expense(s) from expenses.json"
                  + (f", skipped {skipped} that were not valid" if skipped else "") + ".", file=out)

    if args.command == "add":
        expense_id = store.add(conn, args.amount, args.category, args.date, args.note)
        print(f"Added #{expense_id}: {format_cents(parse_cents(args.amount))} for {args.category or 'uncategorized'}.", file=out)
    elif args.command == "list":
        _print_rows(store.all_expenses(conn), out)
    elif args.command == "month":
        _print_rows(store.in_month(conn, args.month), out)
    elif args.command == "delete":
        print("Deleted." if store.delete(conn, args.id) else f"No expense #{args.id}.", file=out)
    elif args.command == "export":
        rows = store.all_expenses(conn)
        with open(args.file, "w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["id", "date", "dollars", "category", "note"])
            for row in rows:
                writer.writerow([row["id"], row["date"], f"{row['cents'] / 100:.2f}", row["category"], row["note"]])
        print(f"Wrote {len(rows)} expense(s) to {args.file}.", file=out)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="spend", description="A small expense tracker.")
    parser.add_argument("--db", default=None, help="database file (defaults to ~/.spend.db)")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="record an expense, e.g. spend add 12.50 lunch")
    add.add_argument("amount")
    add.add_argument("category", nargs="?", default="")
    add.add_argument("--date", help="YYYY-MM-DD, defaults to today")
    add.add_argument("--note", default="")

    commands.add_parser("list", help="show every expense")

    month = commands.add_parser("month", help="show one month, e.g. spend month 2026-03")
    month.add_argument("month")

    delete = commands.add_parser("delete", help="remove an expense by its number")
    delete.add_argument("id", type=int)

    export = commands.add_parser("export", help="write every expense to a CSV file")
    export.add_argument("file", nargs="?", default="expenses.csv")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.db is None:
        args.db = database_path()
    try:
        return run(args)
    except BadAmount as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
