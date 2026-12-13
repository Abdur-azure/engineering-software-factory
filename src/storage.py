"""
Storage persistence helper functions (JSON loading/saving, CSV export, and CSV import logic).
"""

import csv
import json
import os
from datetime import datetime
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
                    "Description": exp.get("description", ""),
                }
            )

    return filepath


def import_from_csv(filepath: str) -> Tuple[List[Dict[str, Any]], int]:
    """
    Read CSV file with headers Date, Category, Amount, Description,
    validate rows (YYYY-MM-DD date, positive float amount, non-empty category),
    and return valid record dicts alongside invalid row count.
    """
    if not os.path.exists(filepath):
        return [], 0

    valid_records: List[Dict[str, Any]] = []
    invalid_rows = 0

    try:
        with open(filepath, mode="r", encoding="utf-8-sig") as csv_file:
            reader = csv.DictReader(csv_file)
            if reader.fieldnames is None:
                return [], 0

            for row in reader:
                if not row:
                    invalid_rows += 1
                    continue

                normalized_row = {
                    (k.strip().lower() if k else ""): (v.strip() if v is not None else "")
                    for k, v in row.items()
                }

                date_val = normalized_row.get("date", "")
                category_val = normalized_row.get("category", "")
                amount_val = normalized_row.get("amount", "")
                desc_val = normalized_row.get("description", "")

                if not category_val:
                    invalid_rows += 1
                    continue

                try:
                    amount_float = float(amount_val)
                    if amount_float <= 0:
                        invalid_rows += 1
                        continue
                except ValueError:
                    invalid_rows += 1
                    continue

                try:
                    valid_date = datetime.strptime(date_val, "%Y-%m-%d")
                    date_str = valid_date.strftime("%Y-%m-%d")
                except ValueError:
                    invalid_rows += 1
                    continue

                valid_records.append(
                    {
                        "date": date_str,
                        "category": category_val,
                        "amount": amount_float,
                        "description": desc_val,
                    }
                )
    except Exception as e:
        print(f"Error reading CSV file '{filepath}': {e}")
        return [], 0

    return valid_records, invalid_rows
