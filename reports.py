"""
reports.py - Calculates statistics and builds the text for tables and reports.
"""

import statistics

CURRENCY_SYMBOL = "\u20b9"    # the rupee sign
REPORT_WIDTH = 36


def format_currency(amount):
    """1234.5 -> '₹1,234.50'"""
    return f"{CURRENCY_SYMBOL}{amount:,.2f}"


def total_spending(expenses):
    """Sum of all amounts, rounded to 2 decimals."""
    return round(sum(expense["amount"] for expense in expenses), 2)


def calculate_summary(expenses):
    """Return a dictionary of statistics for a list of expenses."""
    if not expenses:
        return {"total": 0.0, "count": 0, "by_category": {}, "average": 0.0,
                "highest": None, "lowest": None, "top_category": None}

    # Loop through the expenses and build {category: {"total": ..., "count": ...}}
    by_category = {}
    for expense in expenses:
        entry = by_category.setdefault(expense["category"], {"total": 0.0, "count": 0})
        entry["total"] += expense["amount"]
        entry["count"] += 1
    for entry in by_category.values():
        entry["total"] = round(entry["total"], 2)

    amounts = [expense["amount"] for expense in expenses]
    top_category = max(by_category, key=lambda name: by_category[name]["total"])

    return {
        "total": total_spending(expenses),
        "count": len(expenses),
        "by_category": by_category,
        "average": round(statistics.mean(amounts), 2),       # built-in statistics module
        "highest": max(expenses, key=lambda e: e["amount"]),
        "lowest": min(expenses, key=lambda e: e["amount"]),
        "top_category": top_category,
    }


def format_summary_report(summary):
    """Build the 'EXPENSE SUMMARY REPORT' text."""
    bar = "=" * REPORT_WIDTH
    dash = "-" * REPORT_WIDTH
    lines = [bar, "EXPENSE SUMMARY REPORT".center(REPORT_WIDTH).rstrip(), bar, ""]

    if summary["count"] == 0:
        lines.append("No expenses recorded yet.")
        return "\n".join(lines)

    # Biggest category first
    ordered = sorted(summary["by_category"].items(), key=lambda item: item[1]["total"], reverse=True)
    for name, entry in ordered:
        noun = "transaction" if entry["count"] == 1 else "transactions"
        lines.append(f"{name}: {format_currency(entry['total'])}  ({entry['count']} {noun})")

    highest, lowest = summary["highest"], summary["lowest"]
    lines += [
        "",
        dash,
        f"Total Expenses: {format_currency(summary['total'])}",
        f"Total Transactions: {summary['count']}",
        f"Average Expense: {format_currency(summary['average'])}",
        f"Highest Expense: {format_currency(highest['amount'])} ({highest['description']})",
        f"Lowest Expense: {format_currency(lowest['amount'])} ({lowest['description']})",
        f"Most Expensive Category: {summary['top_category']}",
        dash,
    ]
    return "\n".join(lines)


def _shorten(text, width):
    """Cut long text so it fits a table column."""
    return text if len(text) <= width else text[:width - 3] + "..."


def format_expense_table(expenses):
    """Build a clean ASCII table, ending with the total amount."""
    if not expenses:
        return "No expenses to display."

    header = (f"{'ID':<7}{'Date':<12}{'Description':<30}{'Category':<16}"
              f"{'Amount':>14}  {'Payment':<14}")
    line = "-" * len(header)
    rows = [line, header, line]
    for e in expenses:
        rows.append(
            f"{e['expense_id']:<7}{e['date']:<12}{_shorten(e['description'], 28):<30}"
            f"{_shorten(e['category'], 14):<16}{format_currency(e['amount']):>14}  "
            f"{e['payment_method']:<14}"
        )
    rows.append(line)
    rows.append(f"{len(expenses)} expense(s)   Total: {format_currency(total_spending(expenses))}")
    return "\n".join(rows)
