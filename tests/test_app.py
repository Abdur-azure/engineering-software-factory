import json
from unittest.mock import MagicMock

import pytest

import factory.orchestrator as orchestrator
import src.storage as storage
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
