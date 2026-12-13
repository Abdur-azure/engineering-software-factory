"""
CLI prompt helpers and menu handlers for Personal Expense Tracker.
"""

import sys
from datetime import datetime
from typing import Optional

from src.tracker import ExpenseTracker


def prompt_positive_float(prompt_text: str) -> float:
    """
    Prompts the user for a positive numeric input with validation.
    """
    while True:
        raw_input = input(prompt_text).strip()
        try:
            val = float(raw_input)
            if val <= 0:
                print("Error: Value must be greater than zero. Please try again.")
                continue
            return val
        except ValueError:
            print("Error: Invalid number format. Please enter a valid numerical value.")


def prompt_date(prompt_text: str) -> str:
    """
    Prompts user for a date (YYYY-MM-DD). Defaults to current date if left blank.
    """
    default_date = datetime.now().strftime("%Y-%m-%d")
    while True:
        raw_input = input(f"{prompt_text} (default: {default_date}): ").strip()
        if not raw_input:
            return default_date
        try:
            valid_date = datetime.strptime(raw_input, "%Y-%m-%d")
            return valid_date.strftime("%Y-%m-%d")
        except ValueError:
            print("Error: Invalid date format. Please use YYYY-MM-DD.")


def prompt_string(prompt_text: str, required: bool = True) -> str:
    """
    Prompts user for text input with optional requirement validation.
    """
    while True:
        raw_input = input(prompt_text).strip()
        if required and not raw_input:
            print("Error: Input cannot be empty. Please try again.")
            continue
        return raw_input


def handle_add_expense(tracker: ExpenseTracker) -> None:
    """
    CLI handler to prompt for and log a new expense.
    """
    print("\n--- Add New Expense ---")
    amount = prompt_positive_float("Enter amount ($): ")
    category = prompt_string("Enter category (e.g. Food, Rent, Entertainment): ")
    date_str = prompt_date("Enter date (YYYY-MM-DD)")
    description = prompt_string("Enter description (optional): ", required=False)

    tracker.add_expense(amount, category, date_str, description)
    print(f"Successfully logged expense: ${amount:.2f} under '{category.capitalize()}'.")


def handle_delete_expense(tracker: ExpenseTracker) -> None:
    """
    CLI handler to display expenses numbered 1 through N, prompt the user to select
    a number to delete, and invoke delete_expense with 0-based index validation.
    """
    print("\n--- Delete Expense ---")
    if not tracker.expenses:
        print("No expenses recorded to delete.")
        return

    print("\n================ Expense History ================")
    print(f"{'#':<4} | {'Date':<12} | {'Category':<18} | {'Amount':<10} | {'Description':<25}")
    print("-" * 79)
    for idx, exp in enumerate(tracker.expenses, start=1):
        amt_str = f"${exp['amount']:.2f}"
        desc = exp.get("description", "")
        print(f"{idx:<4} | {exp['date']:<12} | {exp['category']:<18} | {amt_str:<10} | {desc:<25}")
    print("==================================================")

    choice_str = input(f"Enter expense number to delete (1-{len(tracker.expenses)}): ").strip()
    try:
        choice_num = int(choice_str)
        index = choice_num - 1
        if index < 0 or index >= len(tracker.expenses):
            print("Error: Invalid expense number.")
            return

        deleted_exp = tracker.expenses[index]
        category = deleted_exp["category"]
        amount = deleted_exp["amount"]
        if tracker.delete_expense(index):
            print(f"Successfully deleted expense: ${amount:.2f} under '{category}'.")
        else:
            print("Error: Failed to delete expense.")
    except ValueError:
        print("Error: Invalid input. Please enter a valid number.")


def handle_set_budget(tracker: ExpenseTracker) -> None:
    """
    CLI handler to set or update monthly category budget.
    """
    print("\n--- Set Monthly Budget Limit ---")
    category = prompt_string("Enter category name: ")
    limit = prompt_positive_float(f"Enter monthly budget limit for '{category.capitalize()}' ($): ")
    tracker.set_budget(category, limit)
    print(f"Budget limit for '{category.capitalize()}' set to ${limit:.2f}.")


def handle_view_summary(tracker: ExpenseTracker) -> None:
    """
    CLI handler to view total spending and category summary vs budget limits.
    """
    print("\n================ Spending Summary ================")
    total_spending = tracker.get_total_spending()
    print(f"Total Expenditure: ${total_spending:.2f}\n")

    category_totals = tracker.get_category_totals()
    all_categories = sorted(set(list(category_totals.keys()) + list(tracker.budgets.keys())))

    if not all_categories:
        print("No expenses or budget limits logged yet.")
        print("==================================================")
        return

    print(f"{'Category':<18} | {'Spent':<10} | {'Budget Limit':<12} | {'Status':<15}")
    print("-" * 62)

    for cat in all_categories:
        spent = category_totals.get(cat, 0.0)
        budget = tracker.budgets.get(cat)

        spent_str = f"${spent:.2f}"
        if budget is not None:
            budget_str = f"${budget:.2f}"
            diff = budget - spent
            if diff < 0:
                status = f"OVER BUDGET (${abs(diff):.2f})"
            else:
                status = f"OK (${diff:.2f} left)"
        else:
            budget_str = "N/A"
            status = "No budget set"

        print(f"{cat:<18} | {spent_str:<10} | {budget_str:<12} | {status:<15}")

    print("==================================================")


def handle_view_expenses(tracker: ExpenseTracker) -> None:
    """
    CLI handler to prompt for optional category and date range filters
    and print a clean formatted table of matching expense records.
    """
    print("\n--- View Expense History & Filter ---")
    cat_input = input("Enter category filter (leave blank for all): ").strip()
    category = cat_input if cat_input else None

    def prompt_optional_date(prompt_text: str) -> Optional[str]:
        while True:
            raw_input = input(prompt_text).strip()
            if not raw_input:
                return None
            try:
                valid_date = datetime.strptime(raw_input, "%Y-%m-%d")
                return valid_date.strftime("%Y-%m-%d")
            except ValueError:
                print("Error: Invalid date format. Please use YYYY-MM-DD.")

    start_date = prompt_optional_date("Enter start date filter (YYYY-MM-DD, leave blank for none): ")
    end_date = prompt_optional_date("Enter end date filter (YYYY-MM-DD, leave blank for none): ")

    expenses = tracker.filter_expenses(category=category, start_date=start_date, end_date=end_date)

    if not expenses:
        print("\nNo expenses found matching the criteria.")
        return

    print("\n================ Expense History ================")
    print(f"{'Date':<12} | {'Category':<18} | {'Amount':<10} | {'Description':<25}")
    print("-" * 74)
    for exp in expenses:
        amt_str = f"${exp['amount']:.2f}"
        desc = exp.get("description", "")
        print(f"{exp['date']:<12} | {exp['category']:<18} | {amt_str:<10} | {desc:<25}")
    print("==================================================")


def handle_export_csv(tracker: ExpenseTracker) -> None:
    """
    CLI handler to export expenses to a CSV file.
    """
    print("\n--- Export Expenses to CSV ---")
    if not tracker.expenses:
        print("No expenses recorded to export.")
        return

    filename = input("Enter output CSV file name [expenses.csv]: ").strip()
    if not filename:
        filename = "expenses.csv"

    try:
        saved_file = tracker.export_to_csv(filename)
        print(f"Successfully exported {len(tracker.expenses)} expenses to '{saved_file}'.")
    except Exception as e:
        print(f"Error exporting expenses to CSV: {e}")


def handle_import_csv(tracker: ExpenseTracker) -> None:
    """
    CLI handler to prompt for CSV file path and display breakdown summary.
    """
    print("\n--- Import Expenses from CSV ---")
    filepath = input("Enter CSV file path to import: ").strip()
    if not filepath:
        print("Error: File path cannot be empty.")
        return

    try:
        summary = tracker.import_expenses_from_csv(filepath)
        print("\n================ Import Summary ================")
        print(f"Imported Expenses:   {summary['imported']}")
        print(f"Duplicates Skipped:  {summary['duplicates_skipped']}")
        print(f"Invalid Rows:        {summary['invalid_rows']}")
        print("================================================")
    except Exception as e:
        print(f"Error importing CSV file: {e}")


def main() -> None:
    """
    Main entry point for the Expense Tracker CLI application.
    """
    print("Welcome to Personal Expense Tracker v0.1")
    tracker = ExpenseTracker()

    while True:
        print("\nMain Menu:")
        print("1. Add Expense")
        print("2. View Spending Summaries & Budget")
        print("3. Set Monthly Budget Limit")
        print("4. View Expense History & Filter")
        print("5. Export Expenses to CSV")
        print("6. Delete Expense")
        print("7. Import Expenses from CSV")
        print("8. Exit")

        choice = input("Select an option (1-8): ").strip()

        if choice == "1":
            handle_add_expense(tracker)
        elif choice == "2":
            handle_view_summary(tracker)
        elif choice == "3":
            handle_set_budget(tracker)
        elif choice == "4":
            handle_view_expenses(tracker)
        elif choice == "5":
            handle_export_csv(tracker)
        elif choice == "6":
            handle_delete_expense(tracker)
        elif choice == "7":
            handle_import_csv(tracker)
        elif choice == "8":
            print("Thank you for using Personal Expense Tracker. Goodbye!")
            sys.exit(0)
        else:
            print("Invalid choice! Please enter a number between 1 and 8.")
