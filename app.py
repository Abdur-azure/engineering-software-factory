"""
Personal Expense & Budget Tracker CLI
A simple command-line tool to log daily expenses, categorize spending, and view budget summaries.
"""

import csv
from datetime import datetime
import json
import os
import sys
from typing import Any, Dict, List


class ExpenseTracker:
    """
    Manages expense records and budget allocations for categories.
    """

    def __init__(self, data_filepath: str = "data.json") -> None:
        self.expenses: List[Dict[str, Any]] = []
        self.budgets: Dict[str, float] = {}
        self.load_from_json(data_filepath)

    def save_to_json(self, filepath: str = "data.json") -> None:
        """
        Save current expenses and budget allocations to a JSON file.
        """
        data = {
            "expenses": self.expenses,
            "budgets": self.budgets,
        }
        try:
            with open(filepath, mode="w", encoding="utf-8") as json_file:
                json.dump(data, json_file, indent=4)
        except Exception as e:
            print(f"Error saving to JSON file '{filepath}': {e}")

    def load_from_json(self, filepath: str = "data.json") -> None:
        """
        Read expenses and budgets from a JSON file if it exists,
        handling missing file or invalid JSON gracefully.
        """
        if not os.path.exists(filepath):
            return

        try:
            with open(filepath, mode="r", encoding="utf-8") as json_file:
                data = json.load(json_file)
                if isinstance(data, dict):
                    self.expenses = data.get("expenses", [])
                    self.budgets = data.get("budgets", {})
        except (json.JSONDecodeError, OSError, ValueError) as e:
            print(f"Warning: Failed to load data from '{filepath}': {e}")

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
        print("4. Export Expenses to CSV")
        print("5. Exit")

        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            handle_add_expense(tracker)
        elif choice == "2":
            handle_view_summary(tracker)
        elif choice == "3":
            handle_set_budget(tracker)
        elif choice == "4":
            handle_export_csv(tracker)
        elif choice == "5":
            print("Thank you for using Personal Expense Tracker. Goodbye!")
            sys.exit(0)
        else:
            print("Invalid choice! Please enter a number between 1 and 5.")


if __name__ == "__main__":
    main()
