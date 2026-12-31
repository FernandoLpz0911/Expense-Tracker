# spend

A small command-line expense tracker. You type what you spent and it keeps a running record. Money is stored as whole cents in SQLite, so totals add up exactly and a stray `nan` or a negative amount cannot get in.

This started as a first project that read and wrote a JSON file and trusted whatever you typed. It now refuses bad amounts and bad dates, keeps the data in a database, and installs as a command.

## Install

```bash
pip install .
```

## Use

```bash
spend add 12.50 lunch
spend add 40 gas --date 2026-03-02 --note "fill up"
spend list
spend month 2026-03
spend export expenses.csv
spend delete 1
```

The database is `~/.spend.db`. Set `SPEND_DB` to point somewhere else. If an old `expenses.json` is in the folder the first time you run it, its valid rows are imported and any that break the new rules are reported, not dropped silently.

## Tests

```bash
pip install pytest
pytest
```

The tests cover the inputs that broke the first version (a negative amount, zero, `nan`, a word, a bad date) and a full run through add, list, month, export and delete.
