import json
import os
import subprocess
import sys
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from factory.model_resolver import get_model_chain

try:
    from factory.schemas import CodeOutput, FeatureSpec, ReviewResult
except ImportError:
    from schemas import CodeOutput, FeatureSpec, ReviewResult

load_dotenv(override=True)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODELS = get_model_chain()  # Auto-discovers & orders healthy Free-Tier models + 503 tail fallbacks


def extract_tokens(resp) -> tuple[int, int, int]:
    """Extracts (prompt_tokens, candidate_tokens, total_tokens) from a Gemini API response."""
    usage = getattr(resp, "usage_metadata", None)
    if not usage:
        return 0, 0, 0

    prompt = getattr(usage, "prompt_token_count", None)
    if prompt is None:
        prompt = getattr(usage, "input_token_count", None) or 0

    candidates = getattr(usage, "candidates_token_count", None)
    if candidates is None:
        candidates = getattr(usage, "output_token_count", None) or 0

    total = getattr(usage, "total_token_count", None)
    if total is None:
        total = int(prompt) + int(candidates)

    return int(prompt), int(candidates), int(total)


def generate_with_retry(contents: str, config: types.GenerateContentConfig):
    """Calls Gemini with exponential backoff and model fallback on 503/429 spikes."""
    last_err = None
    for model_name in MODELS:
        for attempt in range(1, 3):
            try:
                time.sleep(3) # pace requests to avoid hitting rate limits
                return client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=config,
                )
            except errors.APIError as e:
                last_err = e
                if e.code == 404:
                    print(f"   ⚠️ Model {model_name} not available (404). Switching to fallback model...")
                    break
                if e.code in (429, 500, 503):
                    wait = attempt * 5
                    print(f"   ⏳ API busy ({e.code}) on {model_name}. Retrying in {wait}s (Attempt {attempt}/3)...")
                    time.sleep(wait)
                else:
                    raise
    raise RuntimeError(f"All Gemini models unavailable after retries: {last_err}")


def read_repo_context() -> str:
    """Reads extensions/, factory/, tests/test_extensions.py, and README to give agents full context."""
    files_to_read = ["tests/test_extensions.py", "README.md"]
    if os.path.exists("extensions"):
        for root, dirs, fnames in os.walk("extensions"):
            dirs[:] = [d for d in sorted(dirs) if d not in {"vendor", "node_modules", "images", "dist", ".git"}]
            for fname in sorted(fnames):
                if fname.endswith((".json", ".js", ".html", ".css")):
                    files_to_read.append(os.path.join(root, fname).replace("\\", "/"))
    if os.path.exists("factory"):
        for fname in sorted(os.listdir("factory")):
            if fname.endswith(".py") and fname != "__init__.py":
                files_to_read.append(f"factory/{fname}")

    context = []
    for filename in files_to_read:
        if os.path.exists(filename):
            with open(filename, "r", encoding="utf-8") as f:
                context.append(f"--- FILE: {filename} ---\n{f.read()}\n")
    return "\n".join(context) if context else "Repository currently has no extensions."


def run_ruff() -> tuple[bool, str]:
    """Auto-fixes trivial lint issues and checks for remaining errors."""
    result = subprocess.run(
        [sys.executable, "-m", "ruff", "check", "--fix", "--select", "E,F,I", "--ignore", "E501", "factory", "tests"],
        capture_output=True,
        text=True
    )

    output = (result.stdout + "\n" + result.stderr).strip()
    return result.returncode == 0, output


def run_pytest() -> tuple[bool, str]:
    """Executes pytest in a subprocess and returns (passed, output_log)."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-v"],
        capture_output=True,
        text=True
    )
    output = (result.stdout + "\n" + result.stderr).strip()
    return result.returncode == 0, output


def run_pipeline():
    start_time = time.time()
    total_prompt_tokens = 0
    total_candidate_tokens = 0
    total_tokens = 0

    def track_tokens(resp):
        nonlocal total_prompt_tokens, total_candidate_tokens, total_tokens
        p, c, t = extract_tokens(resp)
        total_prompt_tokens += p
        total_candidate_tokens += c
        total_tokens += t

    repo_context = read_repo_context()
    issue_title = os.getenv("ISSUE_TITLE", "").strip()
    issue_body = os.getenv("ISSUE_BODY", "").strip()
    issue_number = os.getenv("ISSUE_NUMBER", "").strip()

    # --- AGENT 1: PRODUCT SCOUT & ARCHITECT ---
    print("🕵️ [1/5] Product Scout & Architect analyzing repository...")
    if issue_title:
        prompt = f"A GitHub Issue was opened:\nTitle: {issue_title}\nBody: {issue_body}\n\nRepo Context:\n{repo_context}\nCreate a FeatureSpec to resolve this."
    else:
        prompt = f"No specific issue provided. Audit this codebase and propose ONE high-value, practical new feature or utility improvement:\n\n{repo_context}"

    spec_resp = generate_with_retry(
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=FeatureSpec,
            system_instruction=(
                "You are a pragmatic Staff Chrome Extension Architect managing up to two Manifest V3 extensions inside 'extensions/' (e.g., 'extensions/quickbrief/'). "
                "Keep everything vanilla Manifest V3 HTML/CSS/JS with zero build steps, never touch 'vendor/' or 'images/' files, and always include bumping the patch version in manifest.json. "
                "Only modify files in factory/ when explicitly requested by a GitHub Issue."
            )
        ),
    )
    track_tokens(spec_resp)
    spec = FeatureSpec.model_validate_json(spec_resp.text)
    print(f"   ↳ Selected Task [{spec.task_type}]: {spec.title} -> Targets: {', '.join(spec.target_files)}")

    # --- AGENT 2 & 3: CODER <-> PYTEST GATE <-> QA REVIEWER LOOP ---
    feedback = ""
    code_out = None
    os.makedirs("tests", exist_ok=True)

    for attempt in range(1, 4):
        print(f"💻 [2/5] Coder Agent writing code & tests (Attempt {attempt}/3)...")
        coder_prompt = (
            f"Implement this FeatureSpec:\n{spec.model_dump_json(indent=2)}\n\n"
            f"Current Repo Context:\n{repo_context}\n"
            f"Previous QA or Pytest Failure Feedback to fix:\n{feedback or 'None'}"
        )
        code_resp = generate_with_retry(
            contents=coder_prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=CodeOutput,
                system_instruction=(
                    "Write clean, runnable Manifest V3 Chrome Extension code (HTML/CSS/JS/JSON) across the target files inside 'extensions/', and maintain pytest validation tests in test_code (saved to tests/test_extensions.py). "
                    "Always bump the patch version in the target extension's manifest.json (e.g., 1.0.0 -> 1.0.1), NEVER add a 'key' field to manifest.json, and keep existing tests in tests/test_extensions.py intact."
                )
            ),
        )
        track_tokens(code_resp)
        code_out = CodeOutput.model_validate_json(code_resp.text)

        # Write all candidate files to disk so pytest can run them
        for change in code_out.changes:
            parent = os.path.dirname(change.file_path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(change.file_path, "w", encoding="utf-8") as f:
                f.write(change.updated_code)
        with open("tests/test_extensions.py", "w", encoding="utf-8") as f:
            f.write(code_out.test_code)

        # Gate A: Automated Ruff Linting
        print("🧹 [3a/5] Running automated ruff linter...")
        lint_passed, lint_log = run_ruff()
        if not lint_passed:
            feedback = f"Ruff linting failed! Fix these style/import issues:\n{lint_log}"
            print(f"   ❌ Ruff Failed:\n{lint_log}")
            continue
        print("   ✅ Ruff Linting Passed!")

        # Gate B: Real Pytest Execution Gate
        print("🧪 [3b/5] Running automated pytest suite...")
        tests_passed, pytest_log = run_pytest()
        if not tests_passed:
            feedback = f"Pytest failed! Fix the code or tests based on this log:\n{pytest_log}"
            print(f"   ❌ Pytest Failed:\n{pytest_log}")
            continue
        print("   ✅ Pytest Suite Passed!")

        all_proposed_code = "\n\n".join(f"--- {c.file_path} ---\n{c.updated_code}" for c in code_out.changes)

        # AI QA Reviewer Agent
        print("🔍 [3b/5] QA Reviewer auditing code & tests...")
        qa_resp = generate_with_retry(
            contents=f"Spec:\n{spec.model_dump_json()}\n\nProposed Code:\n{all_proposed_code}\n\nTests:\n{code_out.test_code}",
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ReviewResult,
                system_instruction="You are a strict QA Engineer. Approve only if all requirements are met and tests verify the feature."
            ),
        )
        track_tokens(qa_resp)
        review = ReviewResult.model_validate_json(qa_resp.text)
        if review.approved:
            print("   ✅ QA Gate Approved!")
            break
        else:
            feedback = review.feedback
            print(f"   ⚠️ QA Rejected: {feedback}")
    else:
        raise RuntimeError(f"Pipeline failed QA/Pytest gates after 3 attempts. Last feedback: {feedback}")

    # --- AGENT 4: DOC MAINTAINER ---
    print("📝 [4/5] Doc Maintainer updating README.md...")
    current_readme = open("README.md", "r", encoding="utf-8").read() if os.path.exists("README.md") else ""
    doc_resp = generate_with_retry(
        contents=(
            f"Update this README.md to document the new change cleanly without removing existing architecture diagrams.\n\n"
            f"Change Summary: {code_out.summary_of_changes}\n"
            f"New Code:\n{all_proposed_code}\n\n"
            f"Existing README:\n{current_readme}"
        ),
        config=types.GenerateContentConfig(
        system_instruction=(
            "Output ONLY raw Markdown content for README.md. Do not include conversational intros, explanations, or markdown code fences wrapping the whole document. "
            "Keep documentation strictly focused on the multi-agent factory and the Manifest V3 Chrome extensions in 'extensions/'."
            )
        ),
    )
    track_tokens(doc_resp)
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(doc_resp.text.strip() + "\n")

    elapsed_time = round(time.time() - start_time, 2)

    # Print summary block
    print("\n=================== PIPELINE EXECUTION SUMMARY ===================")
    print(f"Total Execution Time: {elapsed_time:.2f} seconds")
    print("Token Usage Breakdown:")
    print(f"  - Input/Prompt Tokens:     {total_prompt_tokens}")
    print(f"  - Output/Candidate Tokens: {total_candidate_tokens}")
    print(f"  - Total Tokens:            {total_tokens}")
    print("==================================================================\n")

    # Save rich PR metadata with file-level breakdown for GitHub Actions
    closes_line = f"\n\nCloses #{issue_number}" if issue_number else ""
    changed_files_md = "\n".join(f"- **`{c.file_path}`**" for c in code_out.changes)
    pr_body = (
        f"### 🎯 Rationale\n{spec.rationale}\n\n"
        f"### 📂 File-Level Changes\n"
        f"{changed_files_md}\n"
        f"- **`tests/test_extensions.py`**: Added/updated automated Manifest V3 & JS validation tests for `{spec.title}`.\n"
        f"- **`README.md`**: Updated extension and factory documentation.\n\n"
        f"### ⏱️ Execution & Token Usage\n"
        f"- Total Duration: {elapsed_time:.2f}s\n"
        f"- Total Tokens: {total_tokens} (Prompt: {total_prompt_tokens}, Candidate: {total_candidate_tokens})\n\n"
        f"### 📝 Summary\n{code_out.summary_of_changes}\n\n"
        f"### ✅ Verification\n"
        f"- Automated `pytest` suite passed\n"
        f"- QA Reviewer Agent approved"
        f"{closes_line}"
    )

    pr_meta = {
        "title": f"🤖 [{spec.task_type}] {spec.title}",
        "body": pr_body,
        "execution_time_seconds": elapsed_time,
        "token_usage": {
            "prompt_tokens": total_prompt_tokens,
            "candidate_tokens": total_candidate_tokens,
            "total_tokens": total_tokens,
        },
    }

    with open(".pr_meta.json", "w", encoding="utf-8") as f:
        json.dump(pr_meta, f, indent=2)

    print("🚀 [5/5] Files updated and ready for Pull Request!")


if __name__ == "__main__":
    run_pipeline()
