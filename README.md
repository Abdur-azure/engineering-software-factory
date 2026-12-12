# 🏭 Enterprise Software Factory v4.2

> **Net Output:** `1 (one) poteto` 🥔 | **Rigor Score:** `99.4%`

A satirical multi-agent AI pipeline powered by Google Gemini (`gemini-2.5-flash`) that faithfully implements modern corporate software engineering: auto-triaging critical customer bugs into the Q4 2029 Backlog Icebox, merging 10,000 whitespace PRs, spawning meta-factories to generate better prompts, and migrating `factory.yaml` into a QR code. Now includes a local **Personal Expense & Budget Tracker CLI** for managing software factory operational expenses!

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

## 💳 Personal Expense & Budget Tracker CLI (`app.py`)

A standalone interactive command-line tool built to log spending, track category budget limits, monitor spending progress, filter history, delete expense entries, and export expense records to CSV.

### Key Features

* **Expense Logging**: Record spending amounts, standardized categories, custom dates, and optional descriptions.
* **Expense Deletion**: Remove recorded expenses by selecting from a numbered history table with automatic bounds checking and JSON persistence.
* **Category Budgeting**: Set monthly spending limits per category to track budget allocation.
* **Automatic JSON Persistence**: Automatically loads existing expense records and budget data from `data.json` upon initialization, and updates `data.json` whenever an expense is added, deleted, or a budget limit is changed.
* **Spending Summaries**: Display real-time total expenditures alongside per-category breakdown and budget status alerts (`OVER BUDGET` vs. `OK`).
* **Expense Filtering & History View**: View full expense history or filter records interactively by case-insensitive category and inclusive date ranges (`YYYY-MM-DD`) displayed in formatted tables.
* **CSV Export**: Export recorded expense entries into CSV format (`expenses.csv` by default).
* **Input Validation & Safety**:
  * Positive numerical validation for budget limits and amounts.
  * Formatted date validation (`YYYY-MM-DD`) defaulting to the current date if left blank.
  * Optional date filter validation with graceful prompt handling.
  * Index bounds checking for expense deletion options.
  * Robust menu choice validation (options 1–7) and non-empty field checks.

### CLI Menu Structure

```text
Main Menu:
1. Add Expense
2. View Spending Summaries & Budget
3. Set Monthly Budget Limit
4. View Expense History & Filter
5. Export Expenses to CSV
6. Delete Expense
7. Exit
```

### Core API (`ExpenseTracker` Class)

| Method | Description |
| :--- | :--- |
| `__init__(data_filepath="data.json")` | Initializes the tracker and automatically loads existing data from the target JSON file if present. |
| `save_to_json(filepath="data.json")` | Saves current expenses and category budget allocations to a JSON file. |
| `load_from_json(filepath="data.json")` | Reads expenses and budgets from a JSON file if it exists, gracefully handling missing files or corrupted format. |
| `add_expense(amount, category, date_str, description)` | Logs a new expense item with clean category capitalization and automatically persists changes to `data.json`. |
| `delete_expense(index)` | Deletes the expense entry at the given 0-based index, persists changes via `save_to_json()`, and returns `True` if successful or `False` if index is out of bounds. |
| `set_budget(category, limit)` | Assigns or updates the monthly spending limit for a category and automatically persists changes to `data.json`. |
| `get_total_spending()` | Returns the aggregated total of all recorded expenses. |
| `get_category_totals()` | Returns a dictionary mapping categories to total spent amounts. |
| `filter_expenses(category, start_date, end_date)` | Returns a filtered list of expenses matching optional category (case-insensitive) and inclusive `YYYY-MM-DD` date range filters. |
| `export_to_csv(filepath)` | Writes all logged expenses to a specified `.csv` file. |

---

## 🚀 Quickstart

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/enterprise-software-factory.git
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
   python -m unittest tests/test_app.py
   ```

6. **Run the applications**

   * **Launch the Expense Tracker CLI**:
     ```bash
     python app.py
     ```

   * **Run the Software Factory pipeline**:
     ```bash
     python factory.py
     ```
