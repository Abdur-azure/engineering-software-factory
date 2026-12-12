"""
Personal Expense & Budget Tracker CLI
A simple command-line tool to log daily expenses, categorize spending, and view budget summaries.
"""

import csv
from datetime import datetime
import json
import os
import sys
from typing import Any, Dict, List, Optional


class ExpenseTracker:
    """
    Manages expense records and budget allocations for categories.
    """

    def __init__(self, data_filepath: str = "data.json") -> None:
        self.data_filepath = data_filepath
        self.expenses: List[Dict[str, Any]] = []
        self.budgets: Dict[str, float] = {}
        self.load_from_json(data_filepath)

    def save_to_json(self, filepath: Optional[str] = None) -> None:
        """
        Save current expenses and budget allocations to a JSON file.
        """
        target_filepath = filepath if filepath is not None else self.data_filepath
        data = {
            "expenses": self.expenses,
            "budgets": self.budgets,
        }
        try:
            with open(target_filepath, mode="w", encoding="utf-8") as json_file:
                json.dump(data, json_file, indent=4)
        except Exception as e:
            print(f"Error saving to JSON file '{target_filepath}': {e}")

    def load_from_json(self, filepath: Optional[str] = None) -> None:
        """
        Read expenses and budgets from a JSON file if it exists,
        handling missing file or invalid JSON gracefully.
        """
        target_filepath = filepath if filepath is not None else self.data_filepath
        if not os.path.exists(target_filepath):
            return

        try:
            with open(target_filepath, mode="r", encoding="utf-8") as json_file:
                data = json.load(json_file)
                if isinstance(data, dict):
                    self.expenses = data.get("expenses", [])
                    self.budgets = data.get("budgets", {})
        except (json.JSONDecodeError, OSError, ValueError) as e:
            print(f"Warning: Failed to load data from '{target_filepath}': {e}")

    def add_expense(
        self, amount: float, category: str, date_str: str, description: str = ""
    ) -> None:
        """
        Add a new expense entry and save changes.
        """
        category_clean = category.strip().capitalize()
        self.expenses.append(
            {
                "amount": amount,
                "category": category_clean,
                "date": date_str,
                "description": description.strip(),
            }
        )
        self.save_to_json()

    def delete_expense(self, index: int) -> bool:
        """
        Delete the expense entry at the given 0-based index, persist changes via save_to_json(),
        and return True if successful or False if index is out of bounds.
        """
        if index < 0 or index >= len(self.expenses):
            return False
        self.expenses.pop(index)
        self.save_to_json()
        return True

    def set_budget(self, category: str, limit: float) -> None:
        """
        Set or update monthly budget limit for a specific category and save changes.
        """
        category_clean = category.strip().capitalize()
        self.budgets[category_clean] = limit
        self.save_to_json()

    def get_total_spending(self) -> float:
        """
        Calculate total expenditures recorded so far.
        """
        return sum(exp["amount"] for exp in self.expenses)

    def get_category_totals(self) -> Dict[str, float]:
        """
        Calculate aggregated spending per category.
        """
        category_totals: Dict[str, float] = {}
        for exp in self.expenses:
            cat = exp["category"]
            category_totals[cat] = category_totals.get(cat, 0.0) + exp["amount"]
        return category_totals

    def filter_expenses(
        self, category: Optional[str] = None, start_date: Optional[str] = None, end_date: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Filter expenses by matching category (case-insensitive) and date range (inclusive YYYY-MM-DD).
        """
        filtered: List[Dict[str, Any]] = []
        cat_clean = category.strip().lower() if category and category.strip() else None
        s_date = start_date.strip() if start_date and start_date.strip() else None
        e_date = end_date.strip() if end_date and end_date.strip() else None

        for exp in self.expenses:
            if cat_clean and exp.get("category", "").lower() != cat_clean:
                continue
            if s_date and exp.get("date", "") < s_date:
                continue
            if e_date and exp.get("date", "") > e_date:
                continue
            filtered.append(exp)

        return filtered

    def export_to_csv(self, filepath: str = "expenses.csv") -> str:
        """
        Export recorded expenses to a CSV file.
        """
        if not filepath.strip():
            filepath = "expenses.csv"
        if not filepath.endswith(".csv"):
            filepath += ".csv"

        fieldnames = ["Date", "Category", "Amount", "Description"]
        with open(filepath, mode="w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()
            for exp in self.expenses:
                writer.writerow(
                    {
                        "Date": exp["date"],
                        "Category": exp["category"],
                        "Amount": f"{exp['amount']:.2f}",
                        "Description": exp["description"],
                    }
                )

        return filepath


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
        print("7. Exit")

        choice = input("Select an option (1-7): ").strip()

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
            print("Thank you for using Personal Expense Tracker. Goodbye!")
            sys.exit(0)
        else:
            print("Invalid choice! Please enter a number between 1 and 7.")


if __name__ == "__main__":
    main()
