# Personal Expense Tracker with CSV

A beginner-friendly **command-line application** in Python that records daily expenses in a CSV file, lets you view, search and delete them, and produces category-wise spending reports. Your data stays saved after you close the program.

## 1. Project Description

You type your expenses (date, description, category, amount, payment method) and the program stores them permanently in `data/expenses.csv`. Later you can list them in a table, filter them, see how much you spent per category, or delete a wrong entry. The program checks every input and never crashes on bad data.

## 2. Project Objectives

- Practise core Python fundamentals in a realistic project.
- Learn how to store data permanently using the `csv` module.
- Learn to validate user input (amounts, dates, text).
- Learn to separate a program into modules (storage, logic, reports, interface).
- Learn to test code automatically with `unittest` and temporary files.

## 3. Main Features

| Feature | Details |
|---|---|
| **Add expense** | Auto-generated unique ID (`E001`, `E002`, ...), date (Enter = today), description, category, amount, payment method |
| **Categories** | Food, Transportation, Shopping, Entertainment, Education, Healthcare, Bills, Others, **or your own custom category** |
| **Payment methods** | Cash, UPI, Card, Bank Transfer |
| **Validation** | Zero/negative/non-numeric amounts rejected; dates must be real `DD-MM-YYYY` dates; empty text rejected |
| **View all** | Clean table sorted by date, amounts with 2 decimals, total shown |
| **Filter / search** | By category, date, date range, payment method, or description keyword |
| **Summary report** | Total per category, transactions per category, total, count, average, highest, lowest, most expensive category |
| **Total spending** | All-time total and this month's total |
| **Delete** | By expense ID, with a **confirmation** question first |
| **Safe CSV handling** | Auto-creates the file, appends without losing data, skips malformed rows, handles empty/missing files |

## 4. Technologies Used

- Python 3.10 or newer
- Standard library only: `csv`, `datetime`, `statistics`, `pathlib`, `tempfile`, `unittest`
- `venv` virtual environment
- No third-party packages

## 5. Python Concepts Demonstrated

| Concept | Where to look |
|---|---|
| Variables & data types | `CATEGORIES` (list), expense records (dict), amounts (float), dates (`date`) |
| Functions | Every file - one small function per job |
| Conditionals | Validation functions, menu handling in `main.py` |
| While loops | Menus and "ask again until valid" input functions in `main.py` |
| For loops | Reading CSV rows, building category totals in `reports.calculate_summary()` |
| Lists & dictionaries | `by_category[name] = {"total": ..., "count": ...}` |
| CSV module | `csv.DictReader`, `csv.DictWriter`, `csv.reader`, `csv.writer` in `csv_handler.py` |
| File handling | Reading, appending, safe rewrite with a temporary file |
| String manipulation | `strip()`, `split()`, `title()`, f-string formatting for tables |
| `datetime` | `strptime` / `strftime` for `DD-MM-YYYY` dates, `date.today()` |
| `statistics` module | `statistics.mean()` for the average expense |
| Exception handling | `try/except` for bad numbers, bad dates, missing files, locked files |
| Input validation | `validate_amount()`, `parse_date()`, `normalize_*()` in `expense_manager.py` |
| Modular programming | 4 modules with separate responsibilities |

## 6. Project Folder Structure

```
personal_expense_tracker/
|
|-- main.py               # Menus and user interaction (entry point)
|-- expense_manager.py    # Validation, ID generation, add/delete, filtering
|-- csv_handler.py        # ALL reading/writing of expenses.csv
|-- reports.py            # Statistics, summary report and table formatting
|-- requirements.txt      # Dependencies (none needed)
|-- README.md             # This file
|-- .gitignore
|-- run.bat               # One-click Windows launcher
|
|-- data/
|   |-- expenses.csv      # Your saved expenses (12 sample records included)
|
|-- tests/
|   |-- __init__.py
|   |-- test_expense_manager.py
|   |-- test_csv_handler.py
|   |-- test_reports.py
|
|-- docs/
    |-- sample_report.txt # Example table and summary report
```

## 7. Installation (Windows 10 / 11)

1. **Extract the ZIP completely** (right-click -> Extract All). Do not run files from inside the ZIP.
2. Install **Python 3.10 or newer** from <https://www.python.org/downloads/> and tick **"Add Python to PATH"**.
3. Check it works in Command Prompt: `python --version`

### Option A - Easiest: double-click `run.bat`
It checks Python, creates the `venv` folder, activates it, installs dependencies (none are needed) and starts the program, with clear messages if something is missing.

### Option B - Manual setup (also works in the VS Code terminal)
Open **Command Prompt** in the project folder:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

(Using PowerShell and activation is blocked? Use Command Prompt instead.)

### macOS / Linux
```
python3 -m venv venv
source venv/bin/activate
python main.py
```

The program finds `data/expenses.csv` automatically, **even if you start it from another folder**.

## 8. How to Run

```
python main.py
```
Type the number of a menu option and press Enter. Choose **7** to exit. `Ctrl+C` also closes the program safely.

## 9. How to Use

### Add an expense (option 1)
You are asked for the description, category (type a number or your own name), amount, date and payment method. Press **Enter** at the date prompt to use today's date.

```
Expense description: Grocery Shopping
Category: 1
Amount (in rupees): 850
Date (DD-MM-YYYY) [press Enter for today, 19-12-2026]:
Payment method: 2

  [Success] Expense E013 saved: Grocery Shopping - ₹850.00 (Food, UPI) on 19-12-2026
```

Bad input is explained and asked again:
```
Amount (in rupees): -5
  [Error] Amount must be greater than zero.
Date (DD-MM-YYYY) ...: 32-13-2026
  [Error] Invalid date. Use DD-MM-YYYY, for example 19-12-2026.
```

### View and filter (options 2 and 3)
Option 2 shows every expense. Option 3 opens a submenu: filter by **category**, **date**, **date range**, **payment method** or a **word in the description** (not case sensitive). Choose **6** to go back.

```
Filter: category = Food
ID     Date        Description                   Category                Amount  Payment
E002   03-12-2026  Grocery Shopping              Food                   ₹850.00  UPI
E006   10-12-2026  Pizza, drinks and dessert     Food                   ₹980.50  Card
E011   18-12-2026  Vegetables and fruits         Food                   ₹415.25  UPI
3 expense(s)   Total: ₹2,245.75
```

### Category report (option 4)
```
====================================
       EXPENSE SUMMARY REPORT
====================================

Bills: ₹13,749.00  (3 transactions)
Shopping: ₹2,499.00  (1 transaction)
Food: ₹2,245.75  (3 transactions)
...
------------------------------------
Total Expenses: ₹20,764.50
Total Transactions: 12
Average Expense: ₹1,730.38
Highest Expense: ₹12,000.00 (Monthly house rent)
Lowest Expense: ₹180.00 (Auto rickshaw fare)
Most Expensive Category: Bills
------------------------------------
```
A complete example is in `docs/sample_report.txt`.

### Total spending (option 5)
Shows the all-time total and the total for the current month.

### Delete an expense (option 6)
The table is shown, you type an ID (for example `E013`), the program displays that expense and asks **"Are you sure? (y/n)"**. Only `y` deletes it.

### Starting with a clean file
The `data/expenses.csv` that comes with the project contains 12 sample records. To start fresh, delete the file (or all lines except the first) - the program creates a new one on the next start.

## 10. How CSV Storage Works (in simple words)

A **CSV** ("comma-separated values") file is just a text file. Each line is one expense and the pieces of information are separated by commas. You can open `data/expenses.csv` in Notepad or Excel.

```
expense_id,date,description,category,amount,payment_method
E002,03-12-2026,Grocery Shopping,Food,850.00,UPI
E006,10-12-2026,"Pizza, drinks and dessert",Food,980.50,Card
```

| Column | Meaning |
|---|---|
| `expense_id` | Unique ID such as `E001` |
| `date` | `DD-MM-YYYY` |
| `description` | What you bought |
| `category` | Food, Bills, ... or your own |
| `amount` | Positive number with 2 decimals |
| `payment_method` | Cash, UPI, Card or Bank Transfer |

- **Saving:** a new expense is *appended* as one new line at the end, so earlier lines are never touched.
- **Commas inside text:** the `csv` module wraps such text in quotes (see the pizza example), so it is read back correctly.
- **Loading:** every time you view data, the program reads the file again. That is why records survive after closing the program.
- **Deleting:** the file is rewritten without the chosen line. It is written to a temporary file first and then swapped in, so a crash cannot leave a half-written file.
- **Bad lines:** if you edit the file by hand and break a line (missing column, text instead of an amount, impossible date), the program ignores that line, shows a warning, and keeps your other data.
- **IDs:** a new ID is one higher than the biggest existing ID. If you delete the newest expense, its ID may be used again for the next one.

> Tip: close the CSV file in Excel before using the program. Excel locks the file, and saving or deleting will then show an error message instead of working.

## 11. Running the Automated Tests

From the project folder:

```
python -m unittest discover -s tests -v
```

Expected ending: `Ran 76 tests ... OK`. The tests use **temporary files**, so your real `data/expenses.csv` is never changed.

## 12. Troubleshooting

| Problem | Solution |
|---|---|
| `'python' is not recognized` | Reinstall Python and tick "Add Python to PATH", then reopen the terminal. |
| `run.bat` does not open or closes instantly | Extract the ZIP fully first. Then open Command Prompt in the folder and type `run.bat` to see the message, or use the manual setup. |
| "Windows protected your PC" | Click **More info -> Run anyway**. |
| PowerShell: "running scripts is disabled" | Use Command Prompt, or run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`. |
| `[Error] ... Permission denied` when saving | Close `expenses.csv` if it is open in Excel, then try again. |
| `'expenses.csv' does not have the expected columns` | The first line of the file was changed. It must be exactly `expense_id,date,description,category,amount,payment_method`. Fix it or delete the file. |
| `[Warning] N malformed row(s) ... ignored` | Some lines in the CSV are broken. Open the file and fix or remove them. |
| The ₹ sign shows as `?` | Your console font/code page cannot display it. Use Windows Terminal or run `chcp 65001` first. Data is not affected. |
| `ModuleNotFoundError` when running tests | Run the command from the project's main folder, not from inside `tests`. |
