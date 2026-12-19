"""
main.py - Entry point and menus of the Personal Expense Tracker.

Run it with:   python main.py

This file only talks to the user (input/print). The real work is done by
expense_manager.py (logic), csv_handler.py (file storage) and reports.py
(statistics and formatting).
"""

import sys

import expense_manager as manager
import reports
from csv_handler import CSV_FILE, CSVFileError, ensure_csv_exists, read_expenses

WIDTH = 50


# ---------- Generic helpers ----------

def print_banner(title):
    """Print a title between two lines of '=' characters."""
    print()
    print("=" * WIDTH)
    print(title.center(WIDTH).rstrip())
    print("=" * WIDTH)


def get_menu_choice(valid_choices, prompt="Enter your choice: "):
    """Keep asking until the user types one of the valid choices."""
    while True:
        choice = input(prompt).strip()
        if choice in valid_choices:
            return choice
        print(f"  [Error] Invalid choice. Please enter one of: {', '.join(valid_choices)}")


def ask_yes_no(prompt):
    """Ask a yes/no question. Returns True or False."""
    while True:
        answer = input(prompt + " (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("  [Error] Please type 'y' for yes or 'n' for no.")


def pause():
    input("\nPress Enter to return to the menu...")


def load_expenses():
    """Load all expenses from the CSV file and warn about skipped rows."""
    expenses, skipped = read_expenses(CSV_FILE)
    if skipped:
        print(f"  [Warning] {skipped} malformed row(s) in the CSV file were ignored.")
    return expenses


# ---------- Input helpers (each keeps asking until the input is valid) ----------

def ask_date(prompt, default=None):
    """Ask for a DD-MM-YYYY date. Blank input returns `default` (may be None)."""
    while True:
        text = input(prompt).strip()
        if text == "":
            return default
        try:
            return manager.parse_date(text)
        except ValueError as error:
            print(f"  [Error] {error}")


def ask_amount():
    while True:
        try:
            return manager.validate_amount(input("Amount (in rupees): "))
        except ValueError as error:
            print(f"  [Error] {error}")


def ask_description():
    while True:
        try:
            return manager.normalize_description(input("Expense description: "))
        except ValueError as error:
            print(f"  [Error] {error}")


def show_category_list():
    for number, name in enumerate(manager.CATEGORIES, start=1):    # for loop
        print(f"  {number}. {name}")


def ask_category():
    print("\nCategories:")
    show_category_list()
    print("  (Type a number, or type your own category name)")
    while True:
        try:
            return manager.category_from_input(input("Category: "))
        except ValueError as error:
            print(f"  [Error] {error}")


def ask_payment_method():
    print("\nPayment methods:")
    for number, name in enumerate(manager.PAYMENT_METHODS, start=1):
        print(f"  {number}. {name}")
    while True:
        try:
            return manager.payment_method_from_input(input("Payment method: "))
        except ValueError as error:
            print(f"  [Error] {error}")


# ---------- Menu actions ----------

def add_expense_action():
    """Menu option 1: ask for the details and save a new expense."""
    print_banner("ADD NEW EXPENSE")
    description = ask_description()
    category = ask_category()
    amount = ask_amount()
    default_date = manager.today_text()
    chosen = ask_date(f"Date (DD-MM-YYYY) [press Enter for today, {default_date}]: ")
    expense_date = manager.format_date(chosen) if chosen else default_date
    payment_method = ask_payment_method()

    expense = manager.add_expense(expense_date, description, category, amount, payment_method)
    print(f"\n  [Success] Expense {expense['expense_id']} saved: "
          f"{expense['description']} - {reports.format_currency(expense['amount'])} "
          f"({expense['category']}, {expense['payment_method']}) on {expense['date']}")


def view_all_action():
    """Menu option 2: show every expense in a table."""
    print_banner("ALL EXPENSES")
    expenses = load_expenses()
    if not expenses:
        print("\nNo expenses recorded yet. Choose 'Add New Expense' to add your first one!")
        return
    print()
    print(reports.format_expense_table(manager.sort_expenses(expenses)))


def show_filter_results(results, description):
    print(f"\nFilter: {description}")
    if not results:
        print("No matching expenses found.")
    else:
        print(reports.format_expense_table(manager.sort_expenses(results)))


def filter_action():
    """Menu option 3: filter submenu."""
    while True:
        print_banner("FILTER / SEARCH EXPENSES")
        print("\n1. By category")
        print("2. By date")
        print("3. By date range")
        print("4. By payment method")
        print("5. By description (keyword)")
        print("6. Back to Main Menu\n")
        choice = get_menu_choice(["1", "2", "3", "4", "5", "6"])
        if choice == "6":
            return

        expenses = load_expenses()
        if not expenses:
            print("\nNo expenses recorded yet, nothing to filter.")
            continue

        if choice == "1":
            show_category_list()
            text = input("Enter category to filter (name or number): ").strip()
            if text == "":
                print("  [Error] No category entered.")
                continue
            try:
                category = manager.category_from_input(text)
            except ValueError as error:
                print(f"  [Error] {error}")
                continue
            show_filter_results(manager.filter_expenses(expenses, category=category),
                                f"category = {category}")

        elif choice == "2":
            day = ask_date("Enter date (DD-MM-YYYY, blank to cancel): ")
            if day is None:
                continue
            show_filter_results(manager.filter_expenses(expenses, on_date=day),
                                f"date = {manager.format_date(day)}")

        elif choice == "3":
            start = ask_date("Start date (DD-MM-YYYY, blank to cancel): ")
            if start is None:
                continue
            end = ask_date("End date   (DD-MM-YYYY, blank to cancel): ")
            if end is None:
                continue
            try:
                results = manager.filter_expenses(expenses, start_date=start, end_date=end)
            except ValueError as error:
                print(f"  [Error] {error}")
                continue
            show_filter_results(results, f"{manager.format_date(start)} to {manager.format_date(end)}")

        elif choice == "4":
            print("Payment methods: " + ", ".join(
                f"{n}. {name}" for n, name in enumerate(manager.PAYMENT_METHODS, start=1)))
            text = input("Enter payment method (name or number): ").strip()
            try:
                method = manager.payment_method_from_input(text)
            except ValueError as error:
                print(f"  [Error] {error}")
                continue
            show_filter_results(manager.filter_expenses(expenses, payment_method=method),
                                f"payment method = {method}")

        elif choice == "5":
            keyword = input("Enter a word from the description: ").strip()
            if keyword == "":
                print("  [Error] No keyword entered.")
                continue
            show_filter_results(manager.filter_expenses(expenses, keyword=keyword),
                                f"description contains '{keyword}'")

        pause()


def summary_action():
    """Menu option 4: category-wise summary report."""
    expenses = load_expenses()
    print()
    print(reports.format_summary_report(reports.calculate_summary(expenses)))


def total_action():
    """Menu option 5: total spending."""
    print_banner("TOTAL SPENDING")
    expenses = load_expenses()
    if not expenses:
        print("\nNo expenses recorded yet.")
        return
    today = manager.parse_date(manager.today_text())
    this_month = [e for e in expenses
                  if manager.parse_date(e["date"]).replace(day=1) == today.replace(day=1)]
    print(f"\nAll-time total   : {reports.format_currency(reports.total_spending(expenses))}"
          f"  ({len(expenses)} transactions)")
    print(f"This month total : {reports.format_currency(reports.total_spending(this_month))}"
          f"  ({len(this_month)} transactions)")


def delete_action():
    """Menu option 6: delete an expense after confirmation."""
    print_banner("DELETE AN EXPENSE")
    expenses = load_expenses()
    if not expenses:
        print("\nNo expenses recorded yet, nothing to delete.")
        return
    print()
    print(reports.format_expense_table(manager.sort_expenses(expenses)))

    expense_id = input("\nEnter the Expense ID to delete (blank to cancel): ").strip()
    if expense_id == "":
        print("  Deletion cancelled.")
        return

    expense = manager.find_expense(expense_id)
    if expense is None:
        print(f"  [Error] No expense found with ID '{expense_id}'.")
        return

    print(f"\n  About to delete: {expense['expense_id']} | {expense['date']} | "
          f"{expense['description']} | {reports.format_currency(expense['amount'])}")
    if ask_yes_no("  Are you sure you want to delete this expense?"):
        if manager.delete_expense(expense_id):
            print(f"  [Success] Expense {expense['expense_id']} was deleted.")
        else:
            print("  [Error] The expense could not be deleted.")
    else:
        print("  Deletion cancelled. Nothing was changed.")


# ---------- Main menu ----------

def show_main_menu():
    print_banner("PERSONAL EXPENSE TRACKER")
    print()
    print("1. Add New Expense")
    print("2. View All Expenses")
    print("3. Filter/Search Expenses")
    print("4. Category-Wise Summary")
    print("5. View Total Spending")
    print("6. Delete an Expense")
    print("7. Exit")
    print()
    print("=" * WIDTH)


def main():
    """Create the CSV file if needed, then show the menu until the user exits."""
    try:
        ensure_csv_exists(CSV_FILE)
    except CSVFileError as error:
        print(f"[Error] {error}")
        print("Tip: fix the first line of the CSV file, or rename/delete it so a new one is created.")
        return

    actions = {
        "1": add_expense_action,
        "2": view_all_action,
        "4": summary_action,
        "5": total_action,
        "6": delete_action,
    }

    while True:
        show_main_menu()
        choice = get_menu_choice(["1", "2", "3", "4", "5", "6", "7"])

        if choice == "7":
            print("\nYour expenses are saved in:", CSV_FILE)
            print("Thank you for using the Personal Expense Tracker. Goodbye!")
            break

        try:
            if choice == "3":
                filter_action()
            else:
                actions[choice]()
        except CSVFileError as error:
            # e.g. the file is open in Excel, or its columns were changed
            print(f"\n  [Error] {error}")
            print("  Tip: close the CSV file if it is open in another program, then try again.")
        except ValueError as error:
            print(f"\n  [Error] {error}")

        if choice != "3":
            pause()


if __name__ == "__main__":
    # Make sure special characters (like the rupee sign) never crash printing.
    try:
        sys.stdout.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass

    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\nProgram closed. Your saved expenses are safe. Goodbye!")
