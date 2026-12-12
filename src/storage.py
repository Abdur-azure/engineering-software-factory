"""
Storage persistence helper functions (JSON loading/saving and CSV export logic).
"""

import csv
import json
import os
from typing import Any, Dict, List, Tuple


def load_from_json(filepath: str) -> Tuple[List[Dict[str, Any]], Dict[str, float]]:
    """
    Read expenses and budgets from a JSON file if it exists,
    handling missing file or invalid JSON gracefully.
    """
    if not os.path.exists(filepath):
        return [], {}

    try:
        with open(filepath, mode="r", encoding="utf-8") as json_file:
            data = json.load(json_file)
            if isinstance(data, dict):
                expenses = data.get("expenses", [])
                budgets = data.get("budgets", {})
                return expenses, budgets
    except (json.JSONDecodeError, OSError, ValueError) as e:
        print(f"Warning: Failed to load data from '{filepath}': {e}")

    return [], {}


def save_to_json(filepath: str, expenses: List[Dict[str, Any]], budgets: Dict[str, float]) -> None:
    """
    Save expenses and budget allocations to a JSON file.
    """
    data = {
        "expenses": expenses,
        "budgets": budgets,
    }
    try:
        with open(filepath, mode="w", encoding="utf-8") as json_file:
            json.dump(data, json_file, indent=4)
    except Exception as e:
        print(f"Error saving to JSON file '{filepath}': {e}")


def export_to_csv(filepath: str, expenses: List[Dict[str, Any]]) -> str:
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
        for exp in expenses:
            writer.writerow(
                {
                    "Date": exp["date"],
                    "Category": exp["category"],
                    "Amount": f"{exp['amount']:.2f}",
                    "Description": exp["description"],
                }
            )

    return filepath
