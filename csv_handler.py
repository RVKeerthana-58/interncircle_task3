"""
csv_handler.py - Reads and writes the expenses.csv file.

This is the ONLY module that touches the CSV file. All other modules
ask this one to load, add or delete expenses.

How CSV storage works (simple version):
    * A CSV file is a plain text file where each line is one record and the
      values on a line are separated by commas.
    * The first line is the "header" with the column names.
    * Python's csv module takes care of tricky cases, for example a
      description that itself contains a comma ("Pizza, drinks").
"""

import csv
import math
import os
import tempfile
from datetime import datetime
from pathlib import Path

# Build paths from this file's location, so the program works no matter
# which folder it is started from.
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CSV_FILE = DATA_DIR / "expenses.csv"

FIELDNAMES = ["expense_id", "date", "description", "category", "amount", "payment_method"]
DATE_FORMAT = "%d-%m-%Y"   # e.g. 19-12-2026


class CSVFileError(Exception):
    """Raised when the CSV file cannot be read or written."""


# ---------- Small helpers ----------

def _read_header(path):
    """Return the header (list of column names) or None if the file is empty."""
    with open(path, newline="", encoding="utf-8-sig") as file:
        return next(csv.reader(file), None)


def _write_header(path):
    """Create the file and write the header line."""
    with open(path, "w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerow(FIELDNAMES)


def _ends_with_newline(path):
    """True if the last character of the file is a line break (or file is empty)."""
    with open(path, "rb") as file:
        file.seek(0, os.SEEK_END)
        if file.tell() == 0:
            return True
        file.seek(-1, os.SEEK_END)
        return file.read(1) in (b"\n", b"\r")


def parse_row(row):
    """Validate one CSV row (a dictionary) and return a clean expense dictionary.

    Raises ValueError if the row is malformed.
    """
    if None in row:                       # more values than column names
        raise ValueError("row has too many columns")

    expense = {}
    for name in FIELDNAMES:
        value = row.get(name)
        if value is None:                 # row has too few values
            raise ValueError(f"missing value for '{name}'")
        expense[name] = value.strip()

    for name in ("expense_id", "date", "description", "category", "payment_method"):
        if expense[name] == "":
            raise ValueError(f"'{name}' is empty")

    datetime.strptime(expense["date"], DATE_FORMAT)      # raises ValueError if bad

    amount = float(expense["amount"])                    # raises ValueError if text
    if not math.isfinite(amount) or amount <= 0:
        raise ValueError("amount must be a positive number")
    expense["amount"] = amount
    return expense


# ---------- Public functions ----------

def ensure_csv_exists(path=CSV_FILE):
    """Create the CSV file (with its header) if it is missing or empty.

    Raises CSVFileError if an existing file has the wrong header.
    """
    path = Path(path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists() or path.stat().st_size == 0:
            _write_header(path)
            return
        if _read_header(path) != FIELDNAMES:
            raise CSVFileError(
                f"'{path.name}' does not have the expected columns: {', '.join(FIELDNAMES)}"
            )
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise CSVFileError(f"Could not prepare '{path.name}': {error}") from None


def read_expenses(path=CSV_FILE):
    """Read all valid expenses from the CSV file.

    Returns a tuple (expenses, skipped_count):
        expenses      - list of dictionaries (amount is a float)
        skipped_count - how many malformed rows were ignored
    A missing or empty file simply gives ([], 0).
    """
    path = Path(path)
    if not path.exists():
        return [], 0

    expenses = []
    skipped = 0
    try:
        with open(path, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None:           # completely empty file
                return [], 0
            if reader.fieldnames != FIELDNAMES:
                raise CSVFileError(
                    f"'{path.name}' does not have the expected columns: {', '.join(FIELDNAMES)}"
                )
            for row in reader:                      # for loop over every record
                try:
                    expenses.append(parse_row(row))
                except ValueError:
                    skipped += 1                    # ignore bad rows, keep going
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise CSVFileError(f"Could not read '{path.name}': {error}") from None
    return expenses, skipped


def append_expense(expense, path=CSV_FILE):
    """Add one expense to the END of the file, keeping all existing records."""
    path = Path(path)
    ensure_csv_exists(path)
    row = {
        "expense_id": expense["expense_id"],
        "date": expense["date"],
        "description": expense["description"],
        "category": expense["category"],
        "amount": f"{float(expense['amount']):.2f}",
        "payment_method": expense["payment_method"],
    }
    try:
        needs_newline = not _ends_with_newline(path)    # protects hand-edited files
        with open(path, "a", newline="", encoding="utf-8") as file:
            if needs_newline:
                file.write("\r\n")
            csv.DictWriter(file, fieldnames=FIELDNAMES).writerow(row)
    except OSError as error:
        raise CSVFileError(f"Could not save to '{path.name}': {error}") from None


def delete_expense_by_id(expense_id, path=CSV_FILE):
    """Remove the expense with the given ID. Returns True if it was found.

    The file is rewritten through a temporary file, so a crash in the middle
    can never leave a half-written expenses.csv. Rows that are malformed are
    kept untouched, so no data is lost by accident.
    """
    path = Path(path)
    ensure_csv_exists(path)
    temp_name = None
    try:
        with open(path, newline="", encoding="utf-8-sig") as file:
            rows = list(csv.reader(file))

        kept_rows = []
        found = False
        for index, row in enumerate(rows):
            if index > 0 and row and row[0].strip() == expense_id:
                found = True                              # skip = delete
                continue
            if row:                                       # drop blank lines
                kept_rows.append(row)

        if not found:
            return False

        with tempfile.NamedTemporaryFile("w", newline="", encoding="utf-8",
                                         dir=path.parent, suffix=".tmp",
                                         delete=False) as temp_file:
            temp_name = temp_file.name
            csv.writer(temp_file).writerows(kept_rows)
        os.replace(temp_name, path)                       # swap in the new file
        temp_name = None
        return True
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise CSVFileError(f"Could not update '{path.name}': {error}") from None
    finally:
        if temp_name and os.path.exists(temp_name):
            os.remove(temp_name)                          # clean up on failure
