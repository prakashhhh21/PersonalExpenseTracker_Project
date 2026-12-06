"""
Personal Expense Tracker with CSV
=================================
A simple, menu-driven command-line program that stores daily expenses
in a CSV file (expenses.csv) so your data survives between runs.

Only Python's standard library is used: csv, os, datetime.

How to run:  python3 expense_tracker.py
"""

import csv
import os
from datetime import datetime

# Name of the CSV file where expenses are stored.
CSV_FILE = "expenses.csv"

# The column headers every expense row has.
HEADERS = ["Date", "Category", "Amount", "Description"]


# ---------------------------------------------------------------------------
# File handling helpers
# ---------------------------------------------------------------------------

def initialize_file():
    """Create the CSV file with headers if it does not exist yet."""
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(HEADERS)


def load_expenses():
    """
    Read all expenses from the CSV file.

    Returns a list of dictionaries, one per expense, e.g.:
        [{"Date": "2026-01-15", "Category": "Food", ...}, ...]

    Handles an empty or missing file gracefully by returning [].
    """
    if not os.path.exists(CSV_FILE):
        return []

    expenses = []
    with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            # Skip blank or malformed rows so one bad line cannot crash us.
            if not row.get("Date") or not row.get("Category"):
                continue
            expenses.append(row)
    return expenses


def save_expenses(expenses):
    """Overwrite the CSV file with the given list of expense dictionaries."""
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(expenses)


def append_expense(expense):
    """Add a single expense row to the end of the CSV file."""
    with open(CSV_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=HEADERS)
        writer.writerow(expense)


# ---------------------------------------------------------------------------
# Input validation helpers
# ---------------------------------------------------------------------------

def prompt_date():
    """Ask the user for a date until a valid YYYY-MM-DD date is entered."""
    while True:
        raw = input("Date (YYYY-MM-DD, press Enter for today): ").strip()
        if raw == "":
            return datetime.now().strftime("%Y-%m-%d")
        try:
            datetime.strptime(raw, "%Y-%m-%d")
            return raw
        except ValueError:
            print("  Invalid date. Please use the format YYYY-MM-DD, e.g. 2026-01-31.")


def prompt_amount():
    """Ask the user for an amount until a positive number is entered."""
    while True:
        raw = input("Amount spent: ").strip()
        try:
            amount = float(raw)
            if amount <= 0:
                print("  Amount must be greater than zero.")
                continue
            return round(amount, 2)
        except ValueError:
            print("  Please enter a number, e.g. 12.50.")


def prompt_nonempty(label):
    """Ask for a text value, repeating until something non-empty is typed."""
    while True:
        value = input(label).strip()
        if value:
            return value
        print("  This field cannot be empty.")


# ---------------------------------------------------------------------------
# Menu actions
# ---------------------------------------------------------------------------

def add_expense():
    """Collect validated input from the user and save one new expense."""
    print("\n--- Add a New Expense ---")
    date = prompt_date()
    category = prompt_nonempty("Category (e.g. Food, Travel, Bills): ")
    amount = prompt_amount()
    # Notes are optional: an empty description is allowed.
    description = input("Description / note (optional): ").strip()

    append_expense({
        "Date": date,
        "Category": category,
        "Amount": f"{amount:.2f}",
        "Description": description,
    })
    print("Expense saved successfully!")


def view_all_expenses():
    """Print every recorded expense in a neatly formatted table."""
    print("\n--- All Expenses ---")
    print_expense_table(load_expenses())


def apply_filters(expenses):
    """
    Interactively filter a list of expenses.
    Returns the filtered list (unchanged if the user picks no filter).
    """
    print("\nFilter by: 1) Category  2) Date  3) Amount range  (Enter to skip)")
    choice = input("Your choice: ").strip()

    if choice == "1":
        term = prompt_nonempty("Category to filter by: ").lower()
        return [e for e in expenses if e.get("Category", "").lower() == term]

    if choice == "2":
        date = prompt_date()
        return [e for e in expenses if e.get("Date") == date]

    if choice == "3":
        while True:
            try:
                low = float(input("Minimum amount: ").strip())
                high = float(input("Maximum amount: ").strip())
                if low > high:
                    print("  Minimum cannot be larger than maximum.")
                    continue
                return [
                    e for e in expenses
                    if low <= float(e.get("Amount", 0)) <= high
                ]
            except ValueError:
                print("  Please enter valid numbers for both bounds.")

    if choice == "":
        print("No filter applied - showing everything.")
        return expenses

    print("  Unrecognized option - showing everything.")
    return expenses


def print_expense_table(expenses):
    """Print a list of expenses as a table (shared by view and filter)."""
    if not expenses:
        print("No matching expenses found.")
        return

    # Column widths adapt to the longest value so nothing gets cut off.
    widths = {h: len(h) for h in HEADERS}
    for e in expenses:
        for h in HEADERS:
            widths[h] = max(widths[h], len(str(e.get(h, ""))))

    header_line = "  ".join(h.ljust(widths[h]) for h in HEADERS)
    print(header_line)
    print("-" * len(header_line))
    for e in expenses:
        print("  ".join(str(e.get(h, "")).ljust(widths[h])
                        for h in HEADERS))

    total = sum(_to_float(e.get("Amount")) for e in expenses)
    print("-" * len(header_line))
    print(f"{len(expenses)} expense(s), total: {total:.2f}")


def _to_float(value, default=0.0):
    """Safely convert a value to float; return a default if it fails."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def filter_expenses():
    """Show the filter menu and display the matching expenses."""
    print("\n--- Filter Expenses ---")
    expenses = load_expenses()
    if not expenses:
        print("No expenses recorded yet - nothing to filter.")
        return

    matching = apply_filters(expenses)
    print_expense_table(matching)


def view_category_summary():
    """Show total spent per category, its percentage share, and the grand total."""
    print("\n--- Category Summary ---")
    expenses = load_expenses()
    if not expenses:
        print("No expenses recorded yet - no summary available.")
        return

    # Build a {category: total} dictionary from all rows.
    totals = {}
    for e in expenses:
        category = e.get("Category", "Unknown")
        totals[category] = totals.get(category, 0.0) + _to_float(e.get("Amount"))

    grand_total = sum(totals.values())

    # Sort categories by how much was spent, biggest first.
    print(f"{'Category':<20}{'Total':>12}{'Share':>10}")
    print("-" * 42)
    for category, total in sorted(totals.items(), key=lambda x: -x[1]):
        share = (total / grand_total * 100) if grand_total else 0
        print(f"{category:<20}{total:>12.2f}{share:>9.1f}%")
    print("-" * 42)
    print(f"{'GRAND TOTAL':<20}{grand_total:>12.2f}")


def choose_expense(action):
    """
    Show a numbered list of expenses and ask the user to pick one.

    Returns (index, expenses): the 0-based position of the chosen expense
    and the full list it came from. Returns (None, expenses) when there is
    nothing to choose, the user cancels, or the input is invalid.
    """
    expenses = load_expenses()
    if not expenses:
        print(f"No expenses recorded yet - nothing to {action}.")
        return None, expenses

    print()
    for i, e in enumerate(expenses, start=1):
        print(f"{i}. {e.get('Date', '')} | {e.get('Category', '')} | "
              f"{e.get('Amount', '')} | {e.get('Description', '')}")

    raw = input(
        f"Number of the expense to {action} (Enter to cancel): ").strip()
    if raw == "":
        print("Cancelled.")
        return None, expenses
    if not raw.isdigit() or not (1 <= int(raw) <= len(expenses)):
        print("  Please enter a valid number from the list.")
        return None, expenses
    return int(raw) - 1, expenses


def edit_expense():
    """Let the user pick an expense and update any of its fields."""
    print("\n--- Edit an Expense ---")
    index, expenses = choose_expense("edit")
    if index is None:
        return

    expense = expenses[index]
    print("Press Enter to keep the current value for any field.")

    # Date: keep the old one unless a new valid date is typed.
    while True:
        raw = input(f"Date [{expense['Date']}]: ").strip()
        if raw == "":
            break
        try:
            datetime.strptime(raw, "%Y-%m-%d")
            expense["Date"] = raw
            break
        except ValueError:
            print("  Invalid date. Please use the format YYYY-MM-DD.")

    # Category: keep the old one unless new non-empty text is typed.
    raw = input(f"Category [{expense['Category']}]: ").strip()
    if raw:
        expense["Category"] = raw

    # Amount: keep the old one unless a new positive number is typed.
    while True:
        raw = input(f"Amount [{expense['Amount']}]: ").strip()
        if raw == "":
            break
        try:
            amount = float(raw)
            if amount <= 0:
                print("  Amount must be greater than zero.")
                continue
            expense["Amount"] = f"{amount:.2f}"
            break
        except ValueError:
            print("  Please enter a number, e.g. 12.50.")

    # Description: keep the old one unless new text is typed.
    raw = input(f"Description [{expense['Description']}]: ").strip()
    if raw:
        expense["Description"] = raw

    save_expenses(expenses)
    print("Expense updated successfully!")


def delete_expense():
    """Let the user pick an expense and remove it after confirmation."""
    print("\n--- Delete an Expense ---")
    index, expenses = choose_expense("delete")
    if index is None:
        return

    expense = expenses[index]
    confirm = input(
        f"Delete {expense.get('Date')} {expense.get('Category')} "
        f"{expense.get('Amount')}? (y/n): ").strip().lower()
    if confirm == "y":
        del expenses[index]
        save_expenses(expenses)
        print("Expense deleted.")
    else:
        print("Cancelled - nothing deleted.")


# ---------------------------------------------------------------------------
# Main program loop
# ---------------------------------------------------------------------------

def print_menu():
    """Display the main menu."""
    print("\n=========================================")
    print("   Personal Expense Tracker (CSV)")
    print("=========================================")
    print("1. Add an expense")
    print("2. View all expenses")
    print("3. Filter expenses")
    print("4. Category summary")
    print("5. Edit an expense")
    print("6. Delete an expense")
    print("7. Exit")


def main():
    """Run the menu loop until the user chooses to exit."""
    initialize_file()  # Make sure expenses.csv exists before anything else.

    while True:
        print_menu()
        choice = input("Choose an option (1-7): ").strip()

        if choice == "1":
            add_expense()
        elif choice == "2":
            view_all_expenses()
        elif choice == "3":
            filter_expenses()
        elif choice == "4":
            view_category_summary()
        elif choice == "5":
            edit_expense()
        elif choice == "6":
            delete_expense()
        elif choice == "7":
            print("Goodbye! Your expenses are saved in", CSV_FILE)
            break
        else:
            print("  Please enter a number from 1 to 7.")


# Only run main() when this file is executed directly,
# not when it is imported by another script.
if __name__ == "__main__":
    main()
