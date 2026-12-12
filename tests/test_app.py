import sys
import pytest
from src.tracker import ExpenseTracker
from src.cli import handle_view_expenses, handle_delete_expense, main
import src.storage as storage


@pytest.fixture
def tracker(tmp_path):
    json_path = str(tmp_path / "data.json")
    return ExpenseTracker(data_filepath=json_path)


def test_filter_expenses_all(tracker):
    tracker.add_expense(50.0, "Food", "2023-01-10", "Lunch")
    tracker.add_expense(100.0, "Rent", "2023-01-01", "January rent")
    tracker.add_expense(15.0, "food", "2023-02-05", "Snack")

    results = tracker.filter_expenses()
    assert len(results) == 3


def test_filter_expenses_category_case_insensitive(tracker):
    tracker.add_expense(50.0, "Food", "2023-01-10", "Lunch")
    tracker.add_expense(100.0, "Rent", "2023-01-01", "January rent")
    tracker.add_expense(15.0, "FOOD", "2023-02-05", "Snack")

    results = tracker.filter_expenses(category="food")
    assert len(results) == 2
    assert all(exp["category"].lower() == "food" for exp in results)

    results_rent = tracker.filter_expenses(category="RENT")
    assert len(results_rent) == 1
    assert results_rent[0]["category"] == "Rent"

    results_none = tracker.filter_expenses(category="Entertainment")
    assert len(results_none) == 0


def test_filter_expenses_date_range(tracker):
    tracker.add_expense(10.0, "Food", "2023-01-01", "Taco")
    tracker.add_expense(20.0, "Food", "2023-01-15", "Burger")
    tracker.add_expense(30.0, "Food", "2023-01-31", "Pizza")
    tracker.add_expense(40.0, "Food", "2023-02-10", "Steak")

    results = tracker.filter_expenses(start_date="2023-01-01", end_date="2023-01-15")
    assert len(results) == 2
    assert [e["date"] for e in results] == ["2023-01-01", "2023-01-15"]

    results_start = tracker.filter_expenses(start_date="2023-01-15")
    assert len(results_start) == 3

    results_end = tracker.filter_expenses(end_date="2023-01-15")
    assert len(results_end) == 2


def test_filter_expenses_combined(tracker):
    tracker.add_expense(10.0, "Food", "2023-01-01", "Taco")
    tracker.add_expense(100.0, "Rent", "2023-01-01", "Rent")
    tracker.add_expense(20.0, "Food", "2023-01-15", "Burger")
    tracker.add_expense(30.0, "Food", "2023-02-01", "Pizza")

    results = tracker.filter_expenses(category="food", start_date="2023-01-01", end_date="2023-01-20")
    assert len(results) == 2
    assert all(e["category"] == "Food" for e in results)


def test_handle_view_expenses_no_filter(tracker, monkeypatch, capsys):
    tracker.add_expense(25.50, "Food", "2023-03-01", "Groceries")
    inputs = iter(["", "", ""])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    handle_view_expenses(tracker)
    captured = capsys.readouterr().out
    assert "Expense History" in captured
    assert "Groceries" in captured
    assert "$25.50" in captured


def test_handle_view_expenses_with_filters(tracker, monkeypatch, capsys):
    tracker.add_expense(25.50, "Food", "2023-03-01", "Groceries")
    tracker.add_expense(60.00, "Rent", "2023-03-01", "House")

    inputs = iter(["food", "2023-03-01", "2023-03-31"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    handle_view_expenses(tracker)
    captured = capsys.readouterr().out
    assert "Groceries" in captured
    assert "House" not in captured


def test_handle_view_expenses_no_matches(tracker, monkeypatch, capsys):
    tracker.add_expense(25.50, "Food", "2023-03-01", "Groceries")

    inputs = iter(["Travel", "", ""])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    handle_view_expenses(tracker)
    captured = capsys.readouterr().out
    assert "No expenses found matching the criteria." in captured


def test_handle_view_expenses_invalid_date_retry(tracker, monkeypatch, capsys):
    tracker.add_expense(15.00, "Food", "2023-03-01", "Lunch")
    inputs = iter(["", "invalid-date", "2023-03-01", ""])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    handle_view_expenses(tracker)
    captured = capsys.readouterr().out
    assert "Error: Invalid date format. Please use YYYY-MM-DD." in captured
    assert "Lunch" in captured


def test_delete_expense_method(tracker):
    tracker.add_expense(50.0, "Food", "2023-01-10", "Lunch")
    tracker.add_expense(100.0, "Rent", "2023-01-01", "Rent")
    assert len(tracker.expenses) == 2

    # Out of bounds indices
    assert not tracker.delete_expense(-1)
    assert not tracker.delete_expense(2)
    assert len(tracker.expenses) == 2

    # Valid deletion
    res = tracker.delete_expense(0)
    assert res is True
    assert len(tracker.expenses) == 1
    assert tracker.expenses[0]["category"] == "Rent"

    # Reload tracker from disk to verify persistence
    reloaded_tracker = ExpenseTracker(data_filepath=tracker.data_filepath)
    assert len(reloaded_tracker.expenses) == 1
    assert reloaded_tracker.expenses[0]["category"] == "Rent"

    # Delete remaining item
    assert tracker.delete_expense(0) is True
    assert len(tracker.expenses) == 0
    assert tracker.delete_expense(0) is False


def test_handle_delete_expense_empty(tracker, monkeypatch, capsys):
    handle_delete_expense(tracker)
    captured = capsys.readouterr().out
    assert "No expenses recorded to delete." in captured


def test_handle_delete_expense_success(tracker, monkeypatch, capsys):
    tracker.add_expense(50.0, "Food", "2023-01-10", "Lunch")
    tracker.add_expense(100.0, "Rent", "2023-01-01", "Rent")

    # Select item 1 to delete
    monkeypatch.setattr("builtins.input", lambda _: "1")
    handle_delete_expense(tracker)
    captured = capsys.readouterr().out
    assert "Successfully deleted expense: $50.00 under 'Food'." in captured
    assert len(tracker.expenses) == 1
    assert tracker.expenses[0]["category"] == "Rent"


def test_handle_delete_expense_invalid_inputs(tracker, monkeypatch, capsys):
    tracker.add_expense(50.0, "Food", "2023-01-10", "Lunch")

    # Input out of bounds index (e.g., 5)
    monkeypatch.setattr("builtins.input", lambda _: "5")
    handle_delete_expense(tracker)
    captured = capsys.readouterr().out
    assert "Error: Invalid expense number." in captured
    assert len(tracker.expenses) == 1

    # Non-integer input
    monkeypatch.setattr("builtins.input", lambda _: "abc")
    handle_delete_expense(tracker)
    captured = capsys.readouterr().out
    assert "Error: Invalid input. Please enter a valid number." in captured
    assert len(tracker.expenses) == 1


def test_main_menu_option_6_and_7(tmp_path, monkeypatch, capsys):
    data_file = str(tmp_path / "data.json")
    monkeypatch.setattr("sys.argv", ["app.py"])

    original_init = ExpenseTracker.__init__
    def mock_init(self, data_filepath=data_file):
        original_init(self, data_filepath=data_file)
    monkeypatch.setattr(ExpenseTracker, "__init__", mock_init)

    # Main menu inputs: Option 6 -> Delete Expense (when empty) -> Option 7 -> Exit
    inputs = iter(["6", "7"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 0
    captured = capsys.readouterr().out
    assert "6. Delete Expense" in captured
    assert "7. Exit" in captured
    assert "No expenses recorded to delete." in captured


def test_storage_helpers(tmp_path):
    json_path = str(tmp_path / "test.json")
    expenses = [{"amount": 10.0, "category": "Food", "date": "2023-01-01", "description": "Test"}]
    budgets = {"Food": 100.0}

    storage.save_to_json(json_path, expenses, budgets)
    loaded_exp, loaded_bud = storage.load_from_json(json_path)
    assert loaded_exp == expenses
    assert loaded_bud == budgets

    csv_path = str(tmp_path / "test.csv")
    result_csv = storage.export_to_csv(csv_path, expenses)
    assert result_csv == csv_path
