"""
Core business logic and ExpenseTracker class with LLM Plan and AST state management.
"""

import calendar
from datetime import datetime
from typing import Any, Dict, List, Optional

from src.plan_validator import (
    inspect_ast_code,
    parse_markdown_plan,
    simulate_diff_execution,
)
from src.storage import (
    export_monthly_report_csv,
    export_to_csv,
    import_from_csv,
    load_from_json,
    save_to_json,
)


class ExpenseTracker:
    """
    Manages expense records, budget allocations, monthly analytics, and LLM plan/validation states.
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

    def get_monthly_summary(self, year_month: str) -> Dict[str, Any]:
        """
        Filter and aggregate expenditures by YYYY-MM, calculating category totals,
        budget limits, category variances, and daily average spending.
        """
        try:
            dt = datetime.strptime(year_month, "%Y-%m")
            year, month = dt.year, dt.month
        except ValueError:
            raise ValueError(f"Invalid year_month format: '{year_month}'. Expected YYYY-MM.")

        days_in_month = calendar.monthrange(year, month)[1]
        monthly_expenses = [exp for exp in self.expenses if exp.get("date", "").startswith(year_month)]

        total_spending = sum(exp["amount"] for exp in monthly_expenses)
        category_totals: Dict[str, float] = {}
        for exp in monthly_expenses:
            cat = exp["category"]
            category_totals[cat] = category_totals.get(cat, 0.0) + exp["amount"]

        budget_limits: Dict[str, float] = {}
        category_variances: Dict[str, float] = {}

        all_categories = sorted(set(list(category_totals.keys()) + list(self.budgets.keys())))
        for cat in all_categories:
            spent = category_totals.get(cat, 0.0)
            if cat in self.budgets:
                limit = self.budgets[cat]
                budget_limits[cat] = limit
                category_variances[cat] = limit - spent
            else:
                category_variances[cat] = -spent

        daily_average = (total_spending / days_in_month) if days_in_month > 0 else 0.0

        return {
            "year_month": year_month,
            "total_spending": round(total_spending, 2),
            "category_totals": category_totals,
            "budget_limits": budget_limits,
            "category_variances": category_variances,
            "daily_average": round(daily_average, 2),
            "days_in_month": days_in_month,
        }

    def get_spending_trends(self) -> List[Dict[str, Any]]:
        """
        Aggregate monthly spending chronologically across all recorded data
        and compute month-over-month percentage changes.
        """
        monthly_map: Dict[str, float] = {}
        for exp in self.expenses:
            date_str = exp.get("date", "")
            if len(date_str) >= 7 and date_str[4] == "-":
                ym = date_str[:7]
                monthly_map[ym] = monthly_map.get(ym, 0.0) + exp["amount"]

        sorted_months = sorted(monthly_map.keys())
        trends: List[Dict[str, Any]] = []

        prev_total: Optional[float] = None
        for ym in sorted_months:
            total = monthly_map[ym]
            if prev_total is None:
                mom_change_amount = 0.0
                mom_change_pct = 0.0
            else:
                mom_change_amount = total - prev_total
                if prev_total > 0:
                    mom_change_pct = (mom_change_amount / prev_total) * 100.0
                else:
                    mom_change_pct = 100.0 if total > 0 else 0.0

            trends.append(
                {
                    "year_month": ym,
                    "total_spending": round(total, 2),
                    "mom_change_amount": round(mom_change_amount, 2),
                    "mom_change_percentage": round(mom_change_pct, 2),
                }
            )
            prev_total = total

        return trends

    def export_to_csv(self, filepath: str = "expenses.csv") -> str:
        """
        Export recorded expenses to a CSV file.
        """
        return export_to_csv(filepath, self.expenses)

    def export_monthly_report_csv(self, year_month: str, filepath: str = "") -> str:
        """
        Export a monthly spending summary report for target YYYY-MM to a CSV file.
        """
        summary_data = self.get_monthly_summary(year_month)
        return export_monthly_report_csv(filepath, year_month, summary_data)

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
