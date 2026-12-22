# 🏭 Enterprise Software Factory v4.2

> **Net Output:** `1 (one) poteto` 🥔 | **Rigor Score:** `99.4%` | **Telemetry:** Real-time Gemini API Token & Execution Timing Metrics

A satirical multi-agent AI pipeline powered by Google Gemini (`gemini-3.5-flash`, fallback models) that faithfully implements modern corporate software engineering: auto-triaging critical customer bugs into the Q4 2029 Backlog Icebox, merging 10,000 whitespace PRs, spawning meta-factories to generate better prompts, and migrating `factory.yaml` into a QR code. Now includes two local Manifest V3 Chrome extensions: **QuickBrief v0.1.3** (an on-device AI page summarizer with AI boilerplate authenticity scoring and Token Usage & Savings tracking) and **TableSnap v1.0.0** (a point-and-click web table and structured data scraper)!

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
2. **Coder Agent**: Writes Python domain code and generates unit tests for `tests/test_extensions.py`.
3. **Automated Quality Gates & QA Reviewer**:
   * **Ruff Linter Gate**: Auto-fixes code layout and flags syntax errors.
   * **Pytest Test Suite Gate**: Executes unit tests in an isolated sub-process.
   * **QA Reviewer Agent**: Evaluates proposed code against the spec to approve or reject with feedback.
4. **Documentation Maintainer Agent**: Automatically updates `README.md` without modifying critical architecture diagrams.
5. **PR Metadata & Telemetry Exporter**: Emits formatted summaries and writes structured `.pr_meta.json` metadata for CI/CD automation.

---

## 🧩 QuickBrief: Instant AI Page Summarizer (`extensions/quickbrief`)

QuickBrief is a Manifest V3 Chrome Extension located under `extensions/quickbrief/` that leverages Chrome's built-in on-device Summarizer API.

### What's New in v0.1.3: AI Authenticity & Token Optimization

QuickBrief **v0.1.3** enhances the user sidepanel with deeper insights into LLM behavior:

* **AI Pattern Detection Heuristics**: Added `AI_BOILERPLATE_MARKERS` detection to scan summaries for synthetic filler text (e.g., "rich tapestry", "game-changer"). 
* **Authenticity Badge**: Real-time visual indicator in the UI (`authenticity-high`, `authenticity-mixed`, `authenticity-low`) that rates content naturalness.
* **Refined Sidepanel UI**: Optimized layout for "Token Savings" tracking, allowing users to toggle pattern detection and monitor compression ratios more effectively.
* **Persistent Settings**: Preferences are saved locally using `chrome.storage.local`, ensuring your detection and display choices persist across browser sessions.

### Core Features (v0.1.3)

* **Estimated Token Counter**: Uses a character-to-token heuristic (~4 chars/token) to report source vs. summarized volume.
* **Cumulative Statistics**: Tracks lifetime usage metrics across browsing sessions with a one-click **Reset** feature for total savings transparency.
* **Privacy-First**: Operates locally with no server-side telemetry or data harvesting.

---

## 📊 TableSnap: Point-and-Click Web Table & Data Scraper (`extensions/tablesnap`)

TableSnap is a Manifest V3 Chrome Extension located under `extensions/tablesnap/` that lets users visually select any HTML table or structured web data on a page and export it 100% locally.

### Key Features (v1.0.0)

* **Point-and-Click Table Selection**: Highlights HTML tables and repeating data structures for effortless one-click extraction.
* **Multi-Format Local Export**: Converts extracted data cleanly into **CSV**, **JSON**, or **Excel** files saved straight to your device.
* **100% On-Device Privacy**: All DOM parsing and file generation run locally in the browser with zero external server uploads.

---

## 📁 Repository Structure

* `.github/workflows/` — CI/CD automation pipelines
* `extensions/quickbrief/` — QuickBrief Chrome Extension v0.1.3
* `extensions/tablesnap/` — TableSnap Chrome Extension v1.0.0
* `factory/` — Multi-agent orchestrator (`orchestrator.py`) and Pydantic schemas (`schemas.py`)
* `tests/` — Automated unit test suite

---

## 🚀 Quickstart

1. **Clone the repository**
   ```bash
   git clone https://github.com/Abdur-azure/engineering-software-factory.git
   cd engineering-software-factory
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate # Mac/Linux
   .\venv\Scripts\Activate.ps1 # Windows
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

5. **Run the Factory Orchestrator**
   ```bash
   python factory/orchestrator.py
   ```

6. **Load Extensions in Chrome**
   * Navigate to `chrome://extensions/`
   * Enable **Developer mode**
   * Click **Load unpacked** and select the extension directories (`extensions/quickbrief` or `extensions/tablesnap`).
