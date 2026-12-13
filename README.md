# 🏭 Enterprise Software Factory v4.2

> **Net Output:** `1 (one) poteto` 🥔 | **Rigor Score:** `99.4%` | **Telemetry:** Real-time Gemini API Token & Execution Timing Metrics

A satirical multi-agent AI pipeline powered by Google Gemini (`gemini-3.5-flash`, fallback models) that faithfully implements modern corporate software engineering: auto-triaging critical customer bugs into the Q4 2029 Backlog Icebox, merging 10,000 whitespace PRs, spawning meta-factories to generate better prompts, and migrating `factory.yaml` into a QR code. Now includes a local **Personal Expense & Budget Tracker CLI** for managing software factory operational expenses, complete with **Execution Timing & Token Usage Telemetry** for all multi-agent factory orchestration, an **LLM Plan Validator & AST Diff Checker**, and **QuickBrief v0.1.1** (a Chrome Summarizer extension with a real-time Token Usage & Savings Tracker)!

---

## 🏗️ Architecture

```mermaid
flowchart TD
  subgraph IN["1. Strategic Alignment & Intake"]
    U["Customer Bug<br/>(Checkout broken since Oct)"] -->|"auto-triage: out of scope"| B["Backlog Icebox<br/>(Est. Q4 2029)"]
    VP["VP reads X post<br/>about Software Factories"] --> F1["factory.yaml v4.1"]
  end

  subgraph FAC["2. Enterprise Software Factory"]
    F1 --> L["Spec Linter Agent"]
    L -->|"validates indentation"| O["Orchestrator Agent"]
    O --> MA["Meta-Architect Agent"]
    O --> WA["Whitespace Quota Agent"]
    O --> RA["RFC Writer Agent"]
    O --> PR["Prompt Refiner Agent"]
    RA -->|"RFC-419"| MA
    PR -->|"adds rigor"| MA
    MA -->|"proposes v4.2"| SR["Spec Reviewer Agent"]
    SR -->|"approves own PR"| G{"Governance Gate"}
    G -->|"needs more rigor"| SF["Sub-Factory Generator"]
    SF -->|"emits factory.yaml"| MF["Meta-Factory v1.0"]
    MF -->|"generates prompts"| O
    G -->|"approved"| EV["Eval Harness"]
    EV -->|"grades yaml formatting"| D["Factory Dashboard<br/>99.4% Rigor Score"]
    WA -->|"10,000 PRs merged"| D
    D -->|"drift detected"| MA
  end

  subgraph GOV["3. Governance & Synergy"]
    D --> SY["Factory Sync<br/>(48 attendees, MWF)"]
    SY -->|"action item"| QR["Migrate factory.yaml<br/>to factory.qr.png"]
    QR -->|"opens RFC"| L
    SY -->|"Q4 deliverable"| POT["Net Output:<br/>1 (one) poteto"]
    SY -.->|"last 2m if time"| P["Actual Product"]
    P -.->|"blocked on Meta-Factory v2"| B
  end

  style U fill:#fee2e2,stroke:#b91c1c
  style P fill:#fee2e2,stroke:#b91c1c
  style B fill:#f3f4f6,stroke:#6b7280,stroke-dasharray: 5 5
  style D fill:#dcfce7,stroke:#15803d
  style POT fill:#fef3c7,stroke:#b45309
```

---

## 🤖 Multi-Agent Orchestrator & Telemetry (`factory/orchestrator.py`)

The software factory operates via an autonomous 5-stage agent loop powered by Google's `google-genai` SDK:

1. **Product Scout & Architect**: Audits codebase or GitHub issues to formulate structured `FeatureSpec` JSON schemas.
2. **Coder Agent**: Writes Python domain code and generates unit tests for `tests/test_app.py`.
3. **Automated Quality Gates & QA Reviewer**:
   * **Ruff Linter Gate**: Auto-fixes code layout and flags syntax errors.
   * **Pytest Test Suite Gate**: Executes unit tests in an isolated sub-process.
   * **QA Reviewer Agent**: Evaluates proposed code against the spec to approve or reject with feedback.
4. **Documentation Maintainer Agent**: Automatically updates `README.md` without modifying critical architecture diagrams.
5. **PR Metadata & Telemetry Exporter**: Emits formatted summaries and writes structured `.pr_meta.json` metadata for CI/CD automation.

### ⏱️ Token Usage & Execution Timing Tracking

`factory/orchestrator.py` records complete pipeline timing and aggregates API token usage across all LLM requests:

* **`extract_tokens(resp)`**: Extracts prompt, candidate, and total token counters from Gemini API response `usage_metadata` objects with resilient property fallbacks (`prompt_token_count`/`input_token_count` and `candidates_token_count`/`output_token_count`).
* **Terminal Summary Block**: Emits a formatted metrics summary upon pipeline completion:
  ```text
  =================== PIPELINE EXECUTION SUMMARY ===================
  Total Execution Time: 12.45 seconds
  Token Usage Breakdown:
    - Input/Prompt Tokens:     4120
    - Output/Candidate Tokens: 1250
    - Total Tokens:            5370
  ==================================================================
  ```
* **Rich Metadata File (`.pr_meta.json`)**: Exports execution runtime in seconds and token metrics along with auto-generated Markdown pull request bodies:
  ```json
  {
    "title": "🤖 [Feature] Enhanced Telemetry",
    "body": "...",
    "execution_time_seconds": 12.45,
    "token_usage": {
      "prompt_tokens": 4120,
      "candidate_tokens": 1250,
      "total_tokens": 5370
    }
  }
  ```

---

## 🧩 QuickBrief: Instant AI Page Summarizer (`extensions/quickbrief`)

QuickBrief is a Manifest V3 Chrome Extension located under `extensions/quickbrief/` that leverages Chrome's built-in on-device Summarizer API to generate concise summaries of web pages in the side panel.

### What's New in v0.1.1: Token Usage & Savings Tracker

QuickBrief **v0.1.1** introduces a real-time **Token Usage & Savings Tracker** directly in the extension sidepanel:

* **Estimated Token Counter Utility (`estimateTokens`)**: Uses an industry-standard heuristic (~4 characters per token, rounded up) to calculate token counts for both page source text and generated summaries.
* **Savings & Compression Calculator (`calculateSavings`)**: Computes absolute tokens saved (`max(0, sourceTokens - summaryTokens)`) and compression percentage (`(tokensSaved / sourceTokens) * 100`) as well as the summary compression ratio (e.g. `4.2x`).
* **Persistent Cumulative Statistics (`chrome.storage.local`)**:
  * Tracks lifetime telemetry across browsing sessions: `totalSessions`, `totalSourceTokens`, `totalSummaryTokens`, and `netTokensSaved`.
  * Preserves historical stats across browser restarts with backward-compatible schema migration.
  * Integrated **Reset** button (`#reset-stats-btn`) allowing users to clear cumulative stats at any time.
* **Real-Time Metrics UI Card (`sidepanel/index.html` & `sidepanel/index.css`)**:
  * **Current Summary**: Live badges and counters displaying source tokens, summary tokens, tokens saved, and compression ratio.
  * **Cumulative Savings**: Aggregated counters displaying total summarized sessions, cumulative source tokens, summary tokens, and net saved tokens.
  * Dynamically resets counters when text changes or summarization fails.

---

## 💳 Personal Expense & Budget Tracker CLI (`app.py`)

A modular interactive command-line tool built to log spending, track category budget limits, monitor spending progress, filter history, delete expense entries, export expenses to CSV, import expenses from CSV files with duplicate detection, and validate LLM-generated execution plans and code diffs.

### Codebase Architecture (`src/` Package Structure)

The expense tracker features a clean separation of concerns split into dedicated modules within the `src/` package:

```text
enterprise-software-factory/
├── app.py                  # Lightweight entry point calling src.cli.main()
├── extensions/
│   └── quickbrief/         # QuickBrief Chrome Extension v0.1.1 (Token Usage & Savings Tracker)
│       ├── manifest.json
│       ├── background.js
│       └── sidepanel/      # Sidepanel UI (index.html, index.css, index.js)
├── factory/
│   ├── orchestrator.py     # Multi-agent workflow orchestrator with Gemini token telemetry
│   └── schemas.py          # Pydantic schemas for FeatureSpec, CodeOutput, and ReviewResult
├── src/
│   ├── __init__.py         # Package initialization
│   ├── plan_validator.py   # LLM markdown plan parsing, AST code inspection & patch simulation
│   ├── storage.py          # Data persistence logic (JSON file load/save, CSV export & import)
│   ├── tracker.py          # Core business logic, ExpenseTracker class & LLM plan/validation state
│   └── cli.py              # Interactive CLI prompts, menu handlers, and main program loop
└── tests/
    └── test_app.py         # Comprehensive test suite covering domain features, AST validator & unit tests
```

### Key Features

* **Modular Package Architecture**: Persistence (`src/storage.py`), validation engine (`src/plan_validator.py`), domain logic (`src/tracker.py`), user interface routines (`src/cli.py`), and AI orchestrators (`factory/orchestrator.py`) are strictly decoupled.
* **Expense Logging**: Record spending amounts, standardized categories, custom dates, and optional descriptions.
* **Expense Deletion**: Remove recorded expenses by selecting from a numbered history table with automatic bounds checking and JSON persistence.
* **Category Budgeting**: Set monthly spending limits per category to track budget allocation.
* **Automatic JSON Persistence**: Automatically loads existing expense records and budget data from `data.json` upon initialization, and updates `data.json` whenever an expense is added, deleted, imported, or a budget limit is changed.
* **Spending Summaries**: Display real-time total expenditures alongside per-category breakdown and budget status alerts (`OVER BUDGET` vs. `OK`).
* **Expense Filtering & History View**: View full expense history or filter records interactively by case-insensitive category and inclusive date ranges (`YYYY-MM-DD`) displayed in formatted tables.
* **CSV Export**: Export recorded expense entries into CSV format (`expenses.csv` by default).
* **CSV Import & Row Validation**:
  * Bulk import expenses from external CSV files with header matching (`Date`, `Category`, `Amount`, `Description`).
  * Strict row validation: enforces positive numerical amounts, non-empty categories, and ISO `YYYY-MM-DD` date formatting.
  * Robust duplicate prevention: automatically skips exact duplicate rows matching existing entries (date, category, amount, description).
  * Informative import summary reporting count of imported expenses, duplicates skipped, and invalid rows filtered.
* **LLM Plan Validator & AST Diff Checker (`src/plan_validator.py`)**:
  * **Markdown Plan Parser**: Parses unstructured LLM execution text or markdown checklists into structured tasks, sections, and completion statistics (`parse_markdown_plan`). Supports both checkbox items (`- [ ]`, `- [x]`) and numbered/bulleted lists.
  * **AST Syntax & Pattern Inspector**: Statically inspects Python code using the `ast` module (`inspect_ast_code`, `ASTPatternVisitor`) to catch syntax errors before execution and flag risky patterns:
    * `dangerous_builtin`: Detects invocation of `eval()` or `exec()`.
    * `insecure_subprocess_shell`: Flags subprocess calls (`run`, `Popen`, `call`, `check_output`) with `shell=True`.
    * `bare_except`: Detects unhandled `except:` clauses.
    * `wildcard_import`: Flags namespace pollution via `from module import *`.
    * `hardcoded_secret`: Identifies potential hardcoded API keys, tokens, and passwords assigned to constants.
  * **Isolated Patch Execution Simulator**: Pre-validates diffs against the existing codebase (`simulate_diff_execution`) in an isolated temporary directory, applying file modifications and executing the test suite (e.g. `pytest`) prior to applying changes.
* **Input Validation & Safety**:
  * Positive numerical validation for budget limits and amounts.
  * Formatted date validation (`YYYY-MM-DD`) defaulting to the current date if left blank.
  * Optional date filter validation with graceful prompt handling.
  * Index bounds checking for expense deletion options.
  * Robust menu choice validation (options 1–9) and non-empty field checks.

### CLI Menu Structure

```text
Main Menu:
1. Add Expense
2. View Spending Summaries & Budget
3. Set Monthly Budget Limit
4. View Expense History & Filter
5. Export Expenses to CSV
6. Delete Expense
7. Import Expenses from CSV
8. LLM Plan Validator & AST Checker
9. Exit
```

#### LLM Plan Validator Sub-Menu

```text
--- LLM Plan Validator & AST Checker ---
1. Parse & Validate Markdown Plan
2. Check Python Code AST & Error Patterns
3. Simulate Patch Execution against Tests
4. View Plan & Validation History
5. Back to Main Menu
```

### Core API & Package Modules

#### `src.plan_validator`
Contains AST visitors, plan parsers, and patch simulation logic:
* `ASTPatternVisitor`: Node visitor inspecting code AST for dangerous built-ins, shell-injected subprocesses, bare exceptions, wildcard imports, and hardcoded secrets.
* `parse_markdown_plan(markdown_text)`: Converts markdown plan text into structured task checklists with section headers, task counters, and completion tracking.
* `inspect_ast_code(code_str, filename="<string>")`: Parses Python source code into an AST, capturing syntax errors or returning lint/security pattern warnings.
* `simulate_diff_execution(code_changes, base_dir=None, test_command=None)`: Copies project files to a sandboxed temporary directory, writes candidate file changes, and executes the test command (default: `pytest -v`) to verify changes safely.

#### `src.storage`
Contains file I/O helper functions for JSON persistence and CSV export/import:
* `load_from_json(filepath)`: Reads expenses and budgets from a JSON file, returning `(expenses, budgets)`.
* `save_to_json(filepath, expenses, budgets)`: Writes expenses and budget dictionary to JSON.
* `export_to_csv(filepath, expenses)`: Formats and exports expense entries to CSV.
* `import_from_csv(filepath)`: Reads and parses a CSV file with headers (`Date`, `Category`, `Amount`, `Description`), validates each row, and returns `(valid_records, invalid_rows)`.

#### `src.tracker` (`ExpenseTracker` Class)
Encapsulates domain logic for expenses, budgets, plans, and code verification:

| Method | Description |
| :--- | :--- |
| `__init__(data_filepath="data.json")` | Initializes tracker, loads existing data from JSON file, and initializes plan and validation stores. |
| `save_to_json(filepath=None)` | Saves current expenses and budgets using `src.storage.save_to_json`. |
| `load_from_json(filepath=None)` | Reads expenses and budgets using `src.storage.load_from_json`. |
| `add_expense(amount, category, date_str, description)` | Adds a new expense item and persists changes. |
| `delete_expense(index)` | Removes expense at 0-based index and saves changes. Returns `True` on success, `False` if index is out of bounds. |
| `set_budget(category, limit)` | Assigns or updates monthly spending limit for a category and saves changes. |
| `get_total_spending()` | Returns total sum of all logged expenses. |
| `get_category_totals()` | Aggregates spending per category as a dictionary. |
| `filter_expenses(category, start_date, end_date)` | Filters expenses by optional category and inclusive date range (`YYYY-MM-DD`). |
| `export_to_csv(filepath)` | Exports expense records to CSV via `src.storage.export_to_csv`. |
| `import_expenses_from_csv(filepath)` | Imports valid rows from CSV, skips exact duplicates, persists changes to JSON, and returns `{ "imported": int, "duplicates_skipped": int, "invalid_rows": int }`. |
| `add_plan(title, markdown_content)` | Parses an LLM markdown plan, stores it in `self.plans`, and returns the structured plan dict. |
| `validate_code(code_str, filename="<string>")` | Performs AST syntax and pattern analysis on Python source code and records the report in `self.validation_results`. |
| `simulate_patch(code_changes, test_command=None)` | Executes patch simulation in an isolated environment against local tests via `simulate_diff_execution`. |

#### `src.cli`
Contains CLI input prompt helpers (`prompt_positive_float`, `prompt_date`, `prompt_string`), option handlers (`handle_add_expense`, `handle_delete_expense`, `handle_set_budget`, `handle_view_summary`, `handle_view_expenses`, `handle_export_csv`, `handle_import_csv`, `handle_plan_validator`), and the primary menu loop (`main()`).

#### `factory.orchestrator`
Contains multi-agent automation routines:
* `extract_tokens(resp)`: Safe token extraction from Gemini API response metadata.
* `generate_with_retry(contents, config)`: Call wrappers with exponential backoff on rate limits (`429`, `500`, `503`) and automatic fallback across model tiers.
* `run_pipeline()`: End-to-end execution loop generating code, running lint/pytest gates, tracking execution time & tokens, and emitting `.pr_meta.json`.

---

## 🚀 Quickstart

1. **Clone the repository**
   ```bash
   git clone https://github.com/Abdur-azure/engineering-software-factory.git
   cd enterprise-software-factory
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   # Windows:
   .\venv\Scripts\Activate.ps1
   # Mac/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add your Gemini API key (for Factory Agent Pipeline)**
   Create a `.env` file in the root directory:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

5. **Run unit tests**
   ```bash
   pytest -v
   ```
   *Note: Test suite includes comprehensive unit tests covering expense tracking, CSV import/export, duplicate detection, malformed row filtering, markdown plan parsing, AST syntax/pattern checks, patch simulation, and QuickBrief token savings calculations with full test isolation.*

6. **Run the Factory Orchestrator Pipeline**
   ```bash
   python factory/orchestrator.py
   ```

7. **Launch the Expense Tracker CLI**
   ```bash
   python app.py
   ```

8. **Load QuickBrief in Chrome**
   * Navigate to `chrome://extensions/`
   * Enable **Developer mode**
   * Click **Load unpacked** and select the `extensions/quickbrief` directory
