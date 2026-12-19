"""
expense_manager.py - The "brains" for adding, validating, deleting and
filtering expenses. Nothing here uses input() or print(), which makes
every function easy to test.
"""

import math
import re
from datetime import datetime, date

import csv_handler
from csv_handler import CSV_FILE, DATE_FORMAT, read_expenses, append_expense

CATEGORIES = ["Food", "Transportation", "Shopping", "Entertainment",
              "Education", "Healthcare", "Bills", "Others"]
PAYMENT_METHODS = ["Cash", "UPI", "Card", "Bank Transfer"]

MAX_DESCRIPTION_LENGTH = 100
MAX_CATEGORY_LENGTH = 30
MAX_AMOUNT = 100_000_000      # 10 crore: protects against typing mistakes


# ---------- Validation functions (raise ValueError with a friendly message) ----------

def validate_amount(value):
    """Convert text/number to a positive amount with 2 decimals."""
    try:
        amount = float(str(value).replace(",", "").strip())
    except ValueError:
        raise ValueError("Amount must be a number, for example 850 or 99.50.") from None

    if not math.isfinite(amount):
        raise ValueError("Amount must be a normal number.")
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    amount = round(amount, 2)
    if amount <= 0:
        raise ValueError("Amount is too small. The minimum is 0.01.")
    if amount > MAX_AMOUNT:
        raise ValueError(f"Amount is too large. The maximum is {MAX_AMOUNT:,}.")
    return amount


def parse_date(text):
    """Convert 'DD-MM-YYYY' text into a date object. Also accepts '/' as separator."""
    cleaned = str(text).strip().replace("/", "-")
    try:
        return datetime.strptime(cleaned, DATE_FORMAT).date()
    except ValueError:
        raise ValueError("Invalid date. Use DD-MM-YYYY, for example 19-12-2026.") from None


def format_date(date_value):
    """Convert a date object into 'DD-MM-YYYY' text."""
    return date_value.strftime(DATE_FORMAT)


def today_text():
    """Today's date as DD-MM-YYYY text (the default date)."""
    return format_date(date.today())


def normalize_description(text):
    """Trim extra spaces and make sure the description is not empty or too long."""
    cleaned = " ".join(str(text).split())
    if cleaned == "":
        raise ValueError("Description cannot be empty.")
    if len(cleaned) > MAX_DESCRIPTION_LENGTH:
        raise ValueError(f"Description is too long (maximum {MAX_DESCRIPTION_LENGTH} characters).")
    return cleaned


def normalize_category(text):
    """Return a clean category name. Known names are matched ignoring case;
    anything else becomes a custom category in Title Case."""
    cleaned = " ".join(str(text).split())
    if cleaned == "":
        raise ValueError("Category cannot be empty.")
    if len(cleaned) > MAX_CATEGORY_LENGTH:
        raise ValueError(f"Category is too long (maximum {MAX_CATEGORY_LENGTH} characters).")
    for known in CATEGORIES:
        if cleaned.lower() == known.lower():
            return known
    return cleaned.title()


def category_from_input(text):
    """Accept a menu number (1-8) or a category name (custom names allowed)."""
    cleaned = str(text).strip()
    if cleaned.isdigit():
        number = int(cleaned)
        if 1 <= number <= len(CATEGORIES):
            return CATEGORIES[number - 1]
        raise ValueError(f"Choose a number from 1 to {len(CATEGORIES)}, or type a category name.")
    return normalize_category(cleaned)


def normalize_payment_method(text):
    """Match the text with one of the allowed payment methods (ignoring case)."""
    cleaned = " ".join(str(text).split()).lower()
    for method in PAYMENT_METHODS:
        if cleaned == method.lower():
            return method
    raise ValueError(f"Payment method must be one of: {', '.join(PAYMENT_METHODS)}.")


def payment_method_from_input(text):
    """Accept a menu number (1-4) or a payment method name."""
    cleaned = str(text).strip()
    if cleaned.isdigit():
        number = int(cleaned)
        if 1 <= number <= len(PAYMENT_METHODS):
            return PAYMENT_METHODS[number - 1]
        raise ValueError(f"Choose a number from 1 to {len(PAYMENT_METHODS)}.")
    return normalize_payment_method(cleaned)


# ---------- Expense IDs ----------

def generate_expense_id(existing_expenses):
    """Create the next ID: E001, E002, ... one higher than the biggest existing ID.

    Using the biggest ID (not the number of records) keeps IDs unique even
    after some expenses have been deleted.
    """
    highest = 0
    for expense in existing_expenses:
        match = re.fullmatch(r"E(\d+)", expense["expense_id"])
        if match:
            highest = max(highest, int(match.group(1)))
    return f"E{highest + 1:03d}"


# ---------- Add / delete ----------

def add_expense(date_text, description, category, amount, payment_method, path=CSV_FILE):
    """Validate everything, create the expense and append it to the CSV file.

    Returns the new expense dictionary. Raises ValueError for bad input.
    """
    expense_date = parse_date(date_text)
    clean_description = normalize_description(description)
    clean_category = category_from_input(category)
    clean_amount = validate_amount(amount)
    clean_method = payment_method_from_input(payment_method)

    existing, _skipped = read_expenses(path)
    expense = {
        "expense_id": generate_expense_id(existing),
        "date": format_date(expense_date),
        "description": clean_description,
        "category": clean_category,
        "amount": clean_amount,
        "payment_method": clean_method,
    }
    append_expense(expense, path)
    return expense


def find_expense(expense_id, path=CSV_FILE):
    """Return the expense with this ID (case-insensitive) or None."""
    wanted = expense_id.strip().upper()
    expenses, _skipped = read_expenses(path)
    for expense in expenses:
        if expense["expense_id"].upper() == wanted:
            return expense
    return None


def delete_expense(expense_id, path=CSV_FILE):
    """Delete an expense by ID. Returns True if something was deleted."""
    expense = find_expense(expense_id, path)
    if expense is None:
        return False
    return csv_handler.delete_expense_by_id(expense["expense_id"], path)


# ---------- Sorting and filtering ----------

def _expense_date(expense):
    """Turn the stored DD-MM-YYYY text into a date object."""
    return datetime.strptime(expense["date"], DATE_FORMAT).date()


def sort_expenses(expenses):
    """Oldest first; expenses on the same day are ordered by ID."""
    return sorted(expenses, key=lambda e: (_expense_date(e), len(e["expense_id"]), e["expense_id"]))


def filter_expenses(expenses, category=None, on_date=None, start_date=None,
                    end_date=None, payment_method=None, keyword=None):
    """Return only the expenses that match ALL the filters given.

    Filters left as None are ignored. Dates must be date objects.
    Text matching ignores upper/lower case.
    """
    if start_date and end_date and start_date > end_date:
        raise ValueError("Start date must not be after the end date.")

    results = []
    for expense in expenses:
        expense_day = _expense_date(expense)
        if category and expense["category"].lower() != category.strip().lower():
            continue
        if on_date and expense_day != on_date:
            continue
        if start_date and expense_day < start_date:
            continue
        if end_date and expense_day > end_date:
            continue
        if payment_method and expense["payment_method"].lower() != payment_method.strip().lower():
            continue
        if keyword and keyword.strip().lower() not in expense["description"].lower():
            continue
        results.append(expense)
    return results
