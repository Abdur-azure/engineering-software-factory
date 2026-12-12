"""
Core business logic and ExpenseTracker class.
"""

from typing import Any, Dict, List, Optional

from src.storage import export_to_csv, load_from_json, save_to_json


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
