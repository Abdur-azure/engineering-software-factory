import csv
import json
import sys
from unittest.mock import MagicMock

import pytest

import factory.orchestrator as orchestrator
import src.storage as storage
from src.plan_validator import (
    inspect_ast_code,
    parse_markdown_plan,
    simulate_diff_execution,
)
from src.tracker import ExpenseTracker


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


def test_delete_expense_method(tracker):
    tracker.add_expense(50.0, "Food", "2023-01-10", "Lunch")
    tracker.add_expense(100.0, "Rent", "2023-01-01", "Rent")
    assert len(tracker.expenses) == 2

    res = tracker.delete_expense(0)
    assert res is True
    assert len(tracker.expenses) == 1


def test_storage_helpers(tmp_path):
    json_path = str(tmp_path / "test.json")
    expenses = [{"amount": 10.0, "category": "Food", "date": "2023-01-01", "description": "Test"}]
    budgets = {"Food": 100.0}

    storage.save_to_json(json_path, expenses, budgets)
    loaded_exp, loaded_bud = storage.load_from_json(json_path)
    assert loaded_exp == expenses
    assert loaded_bud == budgets


def test_import_from_csv_storage_valid_and_invalid(tmp_path):
    csv_file = tmp_path / "expenses.csv"
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Category", "Amount", "Description"])
        writer.writerow(["2023-05-01", "Food", "12.50", "Coffee"])
        writer.writerow(["2023-05-02", "Rent", "-50.00", "Invalid negative amount"])
        writer.writerow(["invalid-date", "Utilities", "100.00", "Invalid date"])
        writer.writerow(["2023-05-03", "", "25.00", "Empty category"])
        writer.writerow(["2023-05-04", "Entertainment", "45.00", "Movie"])

    records, invalid_count = storage.import_from_csv(str(csv_file))
    assert invalid_count == 3
    assert len(records) == 2
    assert records[0] == {"date": "2023-05-01", "category": "Food", "amount": 12.5, "description": "Coffee"}
    assert records[1] == {"date": "2023-05-04", "category": "Entertainment", "amount": 45.0, "description": "Movie"}


def test_import_expenses_from_csv_tracker_duplicate_detection(tracker, tmp_path):
    tracker.add_expense(12.50, "Food", "2023-05-01", "Coffee")

    csv_file = tmp_path / "import.csv"
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Category", "Amount", "Description"])
        writer.writerow(["2023-05-01", "food", "12.50", "Coffee"])
        writer.writerow(["2023-05-02", "Shopping", "30.00", "Shirt"])
        writer.writerow(["2023-05-02", "Shopping", "30.00", "Shirt"])

    summary = tracker.import_expenses_from_csv(str(csv_file))
    assert summary == {"imported": 1, "duplicates_skipped": 2, "invalid_rows": 0}
    assert len(tracker.expenses) == 2
    assert tracker.expenses[1]["category"] == "Shopping"


def test_import_expenses_from_csv_nonexistent_file(tracker):
    summary = tracker.import_expenses_from_csv("nonexistent_file.csv")
    assert summary == {"imported": 0, "duplicates_skipped": 0, "invalid_rows": 0}


def test_get_monthly_summary(tracker):
    tracker.set_budget("Food", 300.0)
    tracker.set_budget("Rent", 1000.0)

    tracker.add_expense(150.0, "Food", "2023-05-10", "Groceries")
    tracker.add_expense(50.0, "Food", "2023-05-20", "Dining out")
    tracker.add_expense(1000.0, "Rent", "2023-05-01", "May Rent")
    tracker.add_expense(80.0, "Entertainment", "2023-05-15", "Concert")
    tracker.add_expense(200.0, "Food", "2023-06-01", "June Groceries")

    summary = tracker.get_monthly_summary("2023-05")

    assert summary["year_month"] == "2023-05"
    assert summary["total_spending"] == 1280.0
    assert summary["days_in_month"] == 31
    assert summary["daily_average"] == round(1280.0 / 31, 2)
    assert summary["category_totals"] == {"Food": 200.0, "Rent": 1000.0, "Entertainment": 80.0}
    assert summary["budget_limits"] == {"Food": 300.0, "Rent": 1000.0}
    assert summary["category_variances"]["Food"] == 100.0
    assert summary["category_variances"]["Rent"] == 0.0
    assert summary["category_variances"]["Entertainment"] == -80.0


def test_get_monthly_summary_invalid_format(tracker):
    with pytest.raises(ValueError, match="Invalid year_month format"):
        tracker.get_monthly_summary("2023/05")


def test_get_spending_trends(tracker):
    tracker.add_expense(100.0, "Food", "2023-01-15", "Jan food")
    tracker.add_expense(150.0, "Food", "2023-02-10", "Feb food")
    tracker.add_expense(300.0, "Rent", "2023-02-01", "Feb rent")
    tracker.add_expense(225.0, "Food", "2023-03-20", "Mar food")

    trends = tracker.get_spending_trends()

    assert len(trends) == 3
    assert trends[0] == {
        "year_month": "2023-01",
        "total_spending": 100.0,
        "mom_change_amount": 0.0,
        "mom_change_percentage": 0.0,
    }
    assert trends[1] == {
        "year_month": "2023-02",
        "total_spending": 450.0,
        "mom_change_amount": 350.0,
        "mom_change_percentage": 350.0,
    }
    assert trends[2] == {
        "year_month": "2023-03",
        "total_spending": 225.0,
        "mom_change_amount": -225.0,
        "mom_change_percentage": -50.0,
    }


def test_export_monthly_report_csv_storage(tmp_path):
    summary_data = {
        "year_month": "2023-05",
        "total_spending": 500.0,
        "daily_average": 16.13,
        "days_in_month": 31,
        "category_totals": {"Food": 200.0, "Utilities": 300.0},
        "budget_limits": {"Food": 250.0},
        "category_variances": {"Food": 50.0, "Utilities": -300.0},
    }
    output_file = str(tmp_path / "report.csv")
    saved_path = storage.export_monthly_report_csv(output_file, "2023-05", summary_data)

    assert saved_path == output_file
    with open(saved_path, "r", encoding="utf-8") as f:
        content = f.read()
        assert "Monthly Spending Summary Report,2023-05" in content
        assert "Total Spending,500.00" in content
        assert "Daily Average Spending,16.13" in content
        assert "Food,200.00,250.00,50.00" in content
        assert "Utilities,300.00,N/A,-300.00" in content


def test_export_monthly_report_csv_tracker(tracker, tmp_path):
    tracker.set_budget("Food", 300.0)
    tracker.add_expense(100.0, "Food", "2023-04-10", "Groceries")
    csv_file = str(tmp_path / "april_report.csv")

    exported_file = tracker.export_monthly_report_csv("2023-04", csv_file)
    assert exported_file == csv_file

    with open(exported_file, "r", encoding="utf-8") as f:
        rows = list(csv.reader(f))
        assert rows[0] == ["Monthly Spending Summary Report", "2023-04"]
        assert rows[1] == ["Total Spending", "100.00"]


def test_extract_tokens_valid():
    mock_resp = MagicMock()
    mock_resp.usage_metadata = MagicMock(
        prompt_token_count=120,
        candidates_token_count=45,
        total_token_count=165,
    )
    p, c, t = orchestrator.extract_tokens(mock_resp)
    assert p == 120
    assert c == 45
    assert t == 165


def test_extract_tokens_missing_or_none():
    assert orchestrator.extract_tokens(None) == (0, 0, 0)

    mock_resp = MagicMock()
    mock_resp.usage_metadata = None
    assert orchestrator.extract_tokens(mock_resp) == (0, 0, 0)


def test_run_pipeline_execution_time_and_token_logging(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    mock_spec_resp = MagicMock()
    mock_spec_resp.text = json.dumps({
        "task_type": "new_feature",
        "title": "Test Feature",
        "rationale": "Testing pipeline performance logging",
        "target_files": ["src/dummy.py"],
        "requirements": ["Add test functionality"]
    })
    mock_spec_resp.usage_metadata = MagicMock(prompt_token_count=100, candidates_token_count=50, total_token_count=150)

    mock_code_resp = MagicMock()
    mock_code_resp.text = json.dumps({
        "changes": [{"file_path": "src/dummy.py", "updated_code": "# dummy python code"}],
        "test_code": "def test_dummy(): pass",
        "summary_of_changes": "Created dummy feature"
    })
    mock_code_resp.usage_metadata = MagicMock(prompt_token_count=200, candidates_token_count=100, total_token_count=300)

    mock_qa_resp = MagicMock()
    mock_qa_resp.text = json.dumps({
        "approved": True,
        "feedback": "Approved"
    })
    mock_qa_resp.usage_metadata = MagicMock(prompt_token_count=150, candidates_token_count=20, total_token_count=170)

    mock_doc_resp = MagicMock()
    mock_doc_resp.text = "# Mock README"
    mock_doc_resp.usage_metadata = MagicMock(prompt_token_count=80, candidates_token_count=40, total_token_count=120)

    responses = [mock_spec_resp, mock_code_resp, mock_qa_resp, mock_doc_resp]
    def mock_generate_with_retry(*args, **kwargs):
        return responses.pop(0)

    monkeypatch.setattr(orchestrator, "generate_with_retry", mock_generate_with_retry)
    monkeypatch.setattr(orchestrator, "run_ruff", lambda: (True, "OK"))
    monkeypatch.setattr(orchestrator, "run_pytest", lambda: (True, "OK"))

    orchestrator.run_pipeline()

    captured = capsys.readouterr().out
    assert "PIPELINE EXECUTION SUMMARY" in captured
    assert "Total Execution Time:" in captured
    assert "Input/Prompt Tokens:     530" in captured
    assert "Output/Candidate Tokens: 210" in captured
    assert "Total Tokens:            740" in captured

    meta_file = tmp_path / ".pr_meta.json"
    assert meta_file.exists()
    with open(meta_file, "r", encoding="utf-8") as f:
        meta_data = json.load(f)

    assert "execution_time_seconds" in meta_data
    assert isinstance(meta_data["execution_time_seconds"], float)
    assert meta_data["token_usage"] == {
        "prompt_tokens": 530,
        "candidate_tokens": 210,
        "total_tokens": 740
    }


def test_parse_markdown_plan():
    markdown_plan = """# LLM Implementation Plan

## Phase 1: Setup
- [x] Create project module
- [ ] Write initial configuration

## Phase 2: Execution
* [ ] Implement feature methods
1. Run verification suite
"""
    result = parse_markdown_plan(markdown_plan)
    assert result["title"] == "LLM Implementation Plan"
    assert "Phase 1: Setup" in result["sections"]
    assert "Phase 2: Execution" in result["sections"]
    assert result["total_tasks"] == 4
    assert result["completed_tasks"] == 1
    assert result["is_complete"] is False
    assert result["tasks"][0]["completed"] is True
    assert result["tasks"][1]["completed"] is False


def test_inspect_ast_code_valid_and_syntax_error():
    valid_code = "def hello():\n    return 'world'\n"
    res_valid = inspect_ast_code(valid_code)
    assert res_valid["valid_syntax"] is True
    assert res_valid["syntax_error"] is None
    assert len(res_valid["issues"]) == 0

    invalid_code = "def hello():\n    return 'world"
    res_invalid = inspect_ast_code(invalid_code)
    assert res_invalid["valid_syntax"] is False
    assert "SyntaxError" in res_invalid["syntax_error"]
    assert len(res_invalid["issues"]) == 1
    assert res_invalid["issues"][0]["rule"] == "syntax_error"


def test_inspect_ast_code_patterns():
    bad_code = """import os
from math import *

def dangerous():
    eval("1 + 1")
    try:
        x = 1
    except:
        pass
    import subprocess
    subprocess.run("ls", shell=True)
    api_key = "sk-1234567890abcdef"
"""
    res = inspect_ast_code(bad_code)
    assert res["valid_syntax"] is True
    rules = [issue["rule"] for issue in res["issues"]]
    assert "wildcard_import" in rules
    assert "dangerous_builtin" in rules
    assert "bare_except" in rules
    assert "insecure_subprocess_shell" in rules
    assert "hardcoded_secret" in rules


def test_simulate_diff_execution(tmp_path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    (workspace / "dummy.py").write_text("def add(a, b): return a + b\n")

    changes = {"dummy.py": "def add(a, b): return a + b + 1\n"}
    test_cmd = [sys.executable, "-c", "import dummy; assert dummy.add(1, 1) == 3"]

    res = simulate_diff_execution(changes, base_dir=str(workspace), test_command=test_cmd)
    assert res["success"] is True
    assert "dummy.py" in res["applied_files"]


def test_tracker_plan_and_ast_integration(tracker):
    plan_text = "- [ ] Task 1\n- [x] Task 2"
    plan = tracker.add_plan("My Plan", plan_text)
    assert plan["total_tasks"] == 2
    assert len(tracker.plans) == 1

    ast_res = tracker.validate_code("x = 1\n")
    assert ast_res["valid_syntax"] is True
    assert len(tracker.validation_results) == 1
