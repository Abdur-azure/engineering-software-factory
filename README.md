# 🏭 Enterprise Software Factory v4.2

> **Net Output:** `1 (one) poteto` 🥔 | **Rigor Score:** `99.4%` | **Telemetry:** Real-time Gemini API Token & Execution Timing Metrics

A satirical multi-agent AI pipeline powered by Google Gemini (`gemini-3.5-flash`, fallback models) that faithfully implements modern corporate software engineering: auto-triaging critical customer bugs into the Q4 2029 Backlog Icebox, merging 10,000 whitespace PRs, spawning meta-factories to generate better prompts, and migrating `factory.yaml` into a QR code. Now includes two local Manifest V3 Chrome extensions: **QuickBrief v0.1.3** (an on-device AI page summarizer with Slide-deck Carousel format, AI boilerplate authenticity scoring and Token Usage & Savings tracking) and **TableSnap v1.0.2** (a point-and-click web table scraper with an integrated Visual Table-to-Chart Generator)!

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

QuickBrief is a Manifest V3 Chrome Extension located under `extensions/quickbrief/` that leverages Chrome's built-in on-device Summarizer API to generate concise summaries of web pages directly in the browser side panel.

### What's New in v0.1.3: Slide-Deck Carousel Format Converter

QuickBrief **v0.1.3** introduces an interactive slide-deck / carousel format to combat concentration fatigue when reading long articles:

* **Slideshow / Carousel Format Option (`chunkTextIntoSlides`)**: Automatically chunks extracted page text into semantic paragraphs and presents them as an interactive card deck (Slide 1 of N).
* **Step-by-Step Interactive Card Deck UI (`#slideshow-container`)**: Includes **Next** and **Previous** navigation buttons with dynamic slide counters (`Slide X of Y`), fully running locally in vanilla Manifest V3 HTML/CSS/JS.

### What's New in v0.1.2: AI Boilerplate Detection & Authenticity Scoring

QuickBrief **v0.1.2** introduces client-side heuristic pattern scoring to evaluate summary naturalness and identify generic synthetic phrases:

* **Heuristic Pattern Scoring & Boilerplate Analyzer (`analyzeAuthenticity`, `AI_BOILERPLATE_MARKERS`)**:
  * Evaluates summary text against a collection of common synthetic filler markers (e.g., *"in conclusion"*, *"delve into"*, *"rich tapestry"*, *"testament to"*, *"game-changer"*, *"holistic approach"*).
  * Computes token density and match frequency to assign a 0–100 authenticity score along with categorical classifications: **High Authenticity**, **Mixed Patterns**, or **AI-Heavy Patterns**.
* **Ambient Authenticity Badge (`#authenticity-badge`)**:
  * Displayed directly beside the compression savings badge in the metrics header cluster.
  * Dynamically changes color accents (`authenticity-high`, `authenticity-mixed`, `authenticity-low`) with detailed tooltip metadata (score and marker count).
* **Configurable Pattern Check Option (`#ai-pattern-toggle`)**:
  * Added an **AI Text Sentiment & Pattern Check** toggle switch under sidepanel settings.
  * Styled with Open Props design tokens (`--surface-4`, `--size-3`, `--blue-7`) matching the existing UI aesthetic.
  * Persists toggle preference across sessions via `chrome.storage.local`.

### Core Features (v0.1.1)

* **Estimated Token Counter Utility (`estimateTokens`)**: Uses an industry-standard heuristic (~4 characters per token, rounded up) to calculate token counts for both page source text and generated summaries.
* **Savings & Compression Calculator (`calculateSavings`)**: Computes absolute tokens saved (`max(0, sourceTokens - summaryTokens)`) and compression percentage (`(tokensSaved / sourceTokens) * 100`) as well as the summary compression ratio (e.g. `4.2x`).
* **Persistent Cumulative Statistics (`chrome.storage.local`)**:
  * Tracks lifetime telemetry across browsing sessions: `totalSessions`, `totalSourceTokens`, `totalSummaryTokens`, and `netTokensSaved`.
  * Preserves historical stats across browser restarts with backward-compatible schema migration.
  * Integrated **Reset** button (`#reset-stats-btn`) allowing users to clear cumulative stats at any time.
* **Real-Time Metrics UI Card (`sidepanel/index.html` & `sidepanel/index.css`)**:
  * **Current Summary**: Live badges and counters displaying source tokens, summary tokens, tokens saved, compression ratio, and authenticity rating.
  * **Cumulative Savings**: Aggregated counters displaying total summarized sessions, cumulative source tokens, summary tokens, and net saved tokens.
  * Dynamically resets counters when text changes or summarization fails.

---

## 📊 TableSnap: Point-and-Click Web Table & Data Scraper (`extensions/tablesnap`)

TableSnap is a Manifest V3 Chrome Extension located under `extensions/tablesnap/` that lets users visually select any HTML table or structured web data on a page and export it 100% locally.

### What's New in v1.0.2: Visual Table-to-Chart Generator

TableSnap **v1.0.2** introduces a dedicated **Visualize Chart** tab powered by Chart.js for instant data visualization right inside the popup:

* **Interactive Tab Navigation (`popup.html` & `popup.js`)**: Seamless toggle between **Scrape & Export** and **Visualize Chart** views.
* **Chart.js Integration (`vendor/chart.umd.js`)**: Embedded fully offline charting library supporting Bar, Line, and Pie chart formats.
* **Smart Column Type Auto-Detection (`autoDetectColumnTypes`)**: Automatically distinguishes between numerical and categorical columns by analyzing scraped row content and data densities.
* **One-Click PNG Chart Export (`exportChartAsPNG`)**: Instantly render charts on an HTML5 `<canvas>` and download high-resolution image snapshots directly to disk.
* **Comprehensive Pytest Unit Tests**: Fully validated with automated test routines verifying column type detection, charting options, and canvas export flows.

### Core Features (v1.0.0 - v1.0.1)

* **Point-and-Click Table Selection (`content.js` & `content.css`)**: Highlights HTML tables and repeating data structures directly on any webpage for effortless one-click extraction.
* **Multi-Format Local Export (`chrome.downloads`)**: Converts extracted data cleanly into **CSV**, **JSON**, or **Excel** files saved straight to your device.
* **100% On-Device Privacy**: All DOM parsing, charting, and file generation run locally in the browser with zero external server uploads.

---

## 📁 Repository Structure

* `.github/workflows/` — CI/CD automation pipelines
* `extensions/quickbrief/` — QuickBrief Chrome Extension v0.1.3
* `extensions/tablesnap/` — TableSnap Chrome Extension v1.0.2
* `factory/` — Multi-agent orchestrator (`orchestrator.py`) and Pydantic schemas (`schemas.py`)
* `tests/` — Automated unit test suite
* `PRIVACY.md` — Chrome Web Store privacy policy

### Core Factory Modules
Contains multi-agent automation routines:
* `extract_tokens(resp)`: Safe token extraction from Gemini API response metadata.
* `generate_with_retry(contents, config)`: Call wrappers with exponential backoff on rate limits (`429`, `500`, `503`) and automatic fallback across model tiers.
* `run_pipeline()`: End-to-end execution loop generating code, running lint/pytest gates, tracking execution time & tokens, and emitting `.pr_meta.json`.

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
   *Note: Test suite covers factory orchestration, schema validation, QuickBrief slideshow parsing & token calculations, authenticity heuristics, and TableSnap chart data generation.*

6. **Run the Factory Orchestrator Pipeline**
   ```bash
   python factory/orchestrator.py
   ```

7. **Load Extensions in Chrome**
   * Navigate to `chrome://extensions/`
   * Enable **Developer mode**
   * Click **Load unpacked** and select either `extensions/quickbrief` or `extensions/tablesnap`
