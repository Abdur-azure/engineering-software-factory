"""
Core business logic and ExpenseTracker class with LLM Plan and AST state management.
"""

from typing import Any, Dict, List, Optional

from src.plan_validator import (
    inspect_ast_code,
    parse_markdown_plan,
    simulate_diff_execution,
)
from src.storage import export_to_csv, import_from_csv, load_from_json, save_to_json


class ExpenseTracker:
    """
    Manages expense records, budget allocations, and LLM plan/validation states.
    """

    def __init__(self, data_filepath: str = "data.json") -> None:
        self.data_filepath = data_filepath
        self.expenses: List[Dict[str, Any]] = []
        self.budgets: Dict[str, float] = {}
        self.plans: List[Dict[str, Any]] = []
        self.validation_results: List[Dict[str, Any]] = []
        self.load_from_json(data_filepath)

    def save_to_json(self, filepath: Optional[str] = None) -> None:
        """
        Save current expenses and budget allocations to a JSON file.
        """
        target_filepath = filepath if filepath is not None else self.data_filepath
        save_to_json(target_filepath, self.expenses, self.budgets)

    def load_from_json(self, filepath: Optional[str] = None) -> None:
        """
        Read expenses and budgets from a JSON file if it exists,
        handling missing file or invalid JSON gracefully.
        """
        target_filepath = filepath if filepath is not None else self.data_filepath
        self.expenses, self.budgets = load_from_json(target_filepath)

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
        return export_to_csv(filepath, self.expenses)

    def import_expenses_from_csv(self, filepath: str) -> Dict[str, int]:
        """
        Process valid CSV rows, skip exact duplicates matching existing expenses
        (date, category, amount, description), persist updated expenses to data.json,
        and return summary dict with keys imported, duplicates_skipped, and invalid_rows.
        """
        valid_records, invalid_rows = import_from_csv(filepath)
        imported_count = 0
        duplicates_skipped = 0

        for rec in valid_records:
            cat_clean = rec["category"].strip().capitalize()
            desc_clean = rec["description"].strip()
            amt = float(rec["amount"])
            date_str = rec["date"]

            is_duplicate = False
            for exp in self.expenses:
                if (
                    exp.get("date") == date_str
                    and exp.get("category", "").strip().capitalize() == cat_clean
                    and abs(float(exp.get("amount", 0.0)) - amt) < 1e-6
                    and exp.get("description", "").strip() == desc_clean
                ):
                    is_duplicate = True
                    break

            if is_duplicate:
                duplicates_skipped += 1
            else:
                self.expenses.append(
                    {
                        "amount": amt,
                        "category": cat_clean,
                        "date": date_str,
                        "description": desc_clean,
                    }
                )
                imported_count += 1

        self.save_to_json()

        return {
            "imported": imported_count,
            "duplicates_skipped": duplicates_skipped,
            "invalid_rows": invalid_rows,
        }

    def add_plan(self, title: str, markdown_content: str) -> Dict[str, Any]:
        """
        Parses an LLM markdown plan and adds it to the plan checklist tracker.
        """
        parsed = parse_markdown_plan(markdown_content)
        if title:
            parsed["title"] = title
        self.plans.append(parsed)
        return parsed

    def validate_code(self, code_str: str, filename: str = "<string>") -> Dict[str, Any]:
        """
        Inspects Python code AST for syntax validity and error patterns.
        """
        res = inspect_ast_code(code_str, filename=filename)
        self.validation_results.append({
            "filename": filename,
            "result": res
        })
        return res

    def simulate_patch(
        self, code_changes: Dict[str, str], test_command: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Simulates patch execution against local test suite.
        """
        return simulate_diff_execution(code_changes, test_command=test_command)
