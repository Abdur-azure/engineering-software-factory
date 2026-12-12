import sys
import pytest
from app import ExpenseTracker, handle_view_expenses, main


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

    # Inclusive date range
    results = tracker.filter_expenses(start_date="2023-01-01", end_date="2023-01-15")
    assert len(results) == 2
    assert [e["date"] for e in results] == ["2023-01-01", "2023-01-15"]

    # Only start date
    results_start = tracker.filter_expenses(start_date="2023-01-15")
    assert len(results_start) == 3

    # Only end date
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


def test_main_menu_option_4_and_exit(tmp_path, monkeypatch, capsys):
    data_file = str(tmp_path / "data.json")
    monkeypatch.setattr("sys.argv", ["app.py"])

    # Patch ExpenseTracker default filepath
    original_init = ExpenseTracker.__init__
    def mock_init(self, data_filepath=data_file):
        original_init(self, data_filepath=data_file)
    monkeypatch.setattr(ExpenseTracker, "__init__", mock_init)

    # Main menu inputs: Option 4 -> view expenses -> option 6 -> exit
    inputs = iter(["4", "", "", "", "6"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 0
    captured = capsys.readouterr().out
    assert "4. View Expense History & Filter" in captured
    assert "5. Export Expenses to CSV" in captured
    assert "6. Exit" in captured
