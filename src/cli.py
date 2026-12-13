"""
CLI prompt helpers and menu handlers for Personal Expense Tracker and Plan Validator.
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


def prompt_year_month(prompt_text: str) -> str:
    """
    Prompts user for a YYYY-MM month string. Defaults to current month if left blank.
    """
    default_ym = datetime.now().strftime("%Y-%m")
    while True:
        raw_input = input(f"{prompt_text} (default: {default_ym}): ").strip()
        if not raw_input:
            return default_ym
        try:
            valid_dt = datetime.strptime(raw_input, "%Y-%m")
            return valid_dt.strftime("%Y-%m")
        except ValueError:
            print("Error: Invalid month format. Please use YYYY-MM.")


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
        print("==================================================")
    except Exception as e:
        print(f"Error importing CSV file: {e}")


def handle_monthly_analytics(tracker: ExpenseTracker) -> None:
    """
    CLI handler for Monthly Spending Analytics & Trend Reporting sub-menu.
    """
    while True:
        print("\n--- Monthly Spending Analytics & Trend Reporting ---")
        print("1. View Monthly Summary Report")
        print("2. View Spending Trends (Month-over-Month)")
        print("3. Export Monthly Report to CSV")
        print("4. Back to Main Menu")

        choice = input("Select an option (1-4): ").strip()

        if choice == "1":
            ym = prompt_year_month("Enter target month (YYYY-MM)")
            try:
                summary = tracker.get_monthly_summary(ym)
                print(f"\n================ Monthly Summary: {ym} ================")
                print(f"Total Spending:        ${summary['total_spending']:.2f}")
                print(f"Daily Average Spending: ${summary['daily_average']:.2f} ({summary['days_in_month']} days)")
                print("-" * 65)
                print(f"{'Category':<18} | {'Spent':<10} | {'Budget Limit':<12} | {'Variance':<12}")
                print("-" * 65)
                cats = sorted(set(list(summary['category_totals'].keys()) + list(summary['budget_limits'].keys())))
                if not cats:
                    print("No expenditure or budget limit recorded for this month.")
                for cat in cats:
                    spent = summary['category_totals'].get(cat, 0.0)
                    limit = summary['budget_limits'].get(cat)
                    limit_str = f"${limit:.2f}" if limit is not None else "N/A"
                    var_val = summary['category_variances'].get(cat, 0.0)
                    var_str = f"${var_val:.2f}"
                    print(f"{cat:<18} | ${spent:<9.2f} | {limit_str:<12} | {var_str:<12}")
                print("==========================================================")
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "2":
            trends = tracker.get_spending_trends()
            print("\n================ Spending Trends (MoM) ================")
            if not trends:
                print("No expenses recorded across any month.")
            else:
                print(f"{'Month (YYYY-MM)':<16} | {'Total Spent':<12} | {'MoM Change ($)':<14} | {'MoM Change (%)':<14}")
                print("-" * 65)
                for t in trends:
                    pct_str = f"{t['mom_change_percentage']:+.2f}%"
                    amt_str = f"${t['mom_change_amount']:+.2f}"
                    print(f"{t['year_month']:<16} | ${t['total_spending']:<11.2f} | {amt_str:<14} | {pct_str:<14}")
            print("=======================================================")

        elif choice == "3":
            ym = prompt_year_month("Enter target month for report (YYYY-MM)")
            filename = input(f"Enter output CSV file path [monthly_report_{ym}.csv]: ").strip()
            try:
                saved_file = tracker.export_monthly_report_csv(ym, filename)
                print(f"Successfully exported monthly report for '{ym}' to '{saved_file}'.")
            except Exception as e:
                print(f"Error exporting monthly report to CSV: {e}")

        elif choice == "4":
            break
        else:
            print("Invalid choice! Please enter a number between 1 and 4.")


def handle_plan_validator(tracker: ExpenseTracker) -> None:
    """
    CLI handler for LLM Plan Validator and AST Diff Checker menu options.
    """
    while True:
        print("\n--- LLM Plan Validator & AST Checker ---")
        print("1. Parse & Validate Markdown Plan")
        print("2. Check Python Code AST & Error Patterns")
        print("3. Simulate Patch Execution against Tests")
        print("4. View Plan & Validation History")
        print("5. Back to Main Menu")

        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            title = input("Enter plan title (optional): ").strip()
            print("Enter/paste markdown plan text (end with an empty line or type END):")
            lines = []
            while True:
                line = input()
                if line.strip() == "END" or (not line.strip() and lines):
                    break
                lines.append(line)
            markdown_content = "\n".join(lines)
            if not markdown_content.strip():
                print("Error: Plan content cannot be empty.")
                continue
            plan = tracker.add_plan(title, markdown_content)
            print("\n================ Parsed Plan Checklist ================")
            print(f"Title: {plan['title']}")
            print(f"Total Tasks: {plan['total_tasks']} | Completed: {plan['completed_tasks']}")
            print("-" * 55)
            for t in plan['tasks']:
                status = "[X]" if t['completed'] else "[ ]"
                print(f"{t['id']:<3} {status} ({t['section']}) {t['description']}")
            print("=======================================================")

        elif choice == "2":
            filepath = input("Enter Python file path to check (or leave blank to paste code): ").strip()
            code_str = ""
            if filepath:
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        code_str = f.read()
                except Exception as e:
                    print(f"Error reading file '{filepath}': {e}")
                    continue
            else:
                print("Enter/paste Python code (type END on a single line to finish):")
                lines = []
                while True:
                    line = input()
                    if line.strip() == "END":
                        break
                    lines.append(line)
                code_str = "\n".join(lines)

            if not code_str.strip():
                print("Error: Code content cannot be empty.")
                continue

            report = tracker.validate_code(code_str, filename=filepath or "<input>")
            print("\n================ AST Inspection Report ================")
            print(f"Syntax Valid: {report['valid_syntax']}")
            if not report['valid_syntax']:
                print(f"Syntax Error: {report['syntax_error']}")
            print(f"Issues / Pattern Flags Found: {len(report['issues'])}")
            print("-" * 55)
            for issue in report['issues']:
                print(f"Line {issue['line']} [{issue['severity']}] ({issue['rule']}): {issue['message']}")
            print("=======================================================")

        elif choice == "3":
            filepath = input("Enter relative file path to patch (e.g. src/dummy.py): ").strip()
            if not filepath:
                print("Error: File path cannot be empty.")
                continue
            print("Enter/paste updated code for this file (type END on a single line to finish):")
            lines = []
            while True:
                line = input()
                if line.strip() == "END":
                    break
                lines.append(line)
            code_str = "\n".join(lines)

            print("\nRunning diff execution simulation against test suite...")
            result = tracker.simulate_patch({filepath: code_str})
            print("\n================ Patch Simulation Result ================")
            print(f"Success: {result['success']}")
            print(f"Applied Files: {', '.join(result['applied_files'])}")
            if result.get("error"):
                print(f"Error Details: {result['error']}")
            print("\nTest Output Summary:")
            print(result['output'][-500:] if len(result['output']) > 500 else result['output'])
            print("=========================================================")

        elif choice == "4":
            print("\n================ Plan & Validation History ================")
            print(f"Total Saved Plans: {len(tracker.plans)}")
            for idx, p in enumerate(tracker.plans, start=1):
                print(f"  {idx}. {p['title']} ({p['completed_tasks']}/{p['total_tasks']} completed)")
            print(f"Total Code Inspections Run: {len(tracker.validation_results)}")
            for idx, v in enumerate(tracker.validation_results, start=1):
                fn = v['filename']
                valid = v['result']['valid_syntax']
                issues_cnt = len(v['result']['issues'])
                print(f"  {idx}. File: {fn} | Valid Syntax: {valid} | Issues: {issues_cnt}")
            print("==========================================================")

        elif choice == "5":
            break

        else:
            print("Invalid choice! Please enter a number between 1 and 5.")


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
        print("8. LLM Plan Validator & AST Checker")
        print("9. Monthly Spending Analytics & Trends")
        print("10. Exit")

        choice = input("Select an option (1-10): ").strip()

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
            handle_plan_validator(tracker)
        elif choice == "9":
            handle_monthly_analytics(tracker)
        elif choice == "10":
            print("Thank you for using Personal Expense Tracker. Goodbye!")
            sys.exit(0)
        else:
            print("Invalid choice! Please enter a number between 1 and 10.")
