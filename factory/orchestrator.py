import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from schemas import FeatureSpec, CodeOutput, ReviewResult

load_dotenv(override=True)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.5-flash"

def read_repo_context() -> str:
    """Reads existing Python files and README to give agents full context."""
    context = []
    for filename in ["app.py", "README.md"]:
        if os.path.exists(filename):
            with open(filename, "r", encoding="utf-8") as f:
                context.append(f"--- FILE: {filename} ---\n{f.read()}\n")
    return "\n".join(context) if context else "Repository currently has no app.py."

def run_pipeline():
    repo_context = read_repo_context()
    issue_title = os.getenv("ISSUE_TITLE", "").strip()
    issue_body = os.getenv("ISSUE_BODY", "").strip()

    # --- AGENT 1: PRODUCT SCOUT & ARCHITECT ---
    print("🕵️ [1/5] Product Scout & Architect analyzing repository...")
    if issue_title:
        prompt = f"A GitHub Issue was opened:\nTitle: {issue_title}\nBody: {issue_body}\n\nRepo Context:\n{repo_context}\nCreate a FeatureSpec to resolve this."
    else:
        prompt = f"No specific issue provided. Audit this codebase and propose ONE high-value, practical new feature or utility improvement:\n\n{repo_context}"

    spec_resp = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=FeatureSpec,
            system_instruction="You are a pragmatic Staff Software Architect. Keep scope focused to a single Python file."
        ),
    )
    spec = FeatureSpec.model_validate_json(spec_resp.text)
    print(f"   ↳ Selected Task [{spec.task_type}]: {spec.title} -> Target: {spec.target_file}")

    # --- AGENT 2 & 3: CODER <-> QA REVIEWER LOOP ---
    feedback = ""
    code_out = None

    for attempt in range(1, 4):
        print(f"💻 [2/5] Coder Agent writing code (Attempt {attempt}/3)...")
        coder_prompt = (
            f"Implement this FeatureSpec:\n{spec.model_dump_json(indent=2)}\n\n"
            f"Current Repo Context:\n{repo_context}\n"
            f"Previous QA Feedback to fix: {feedback or 'None'}"
        )
        code_resp = client.models.generate_content(
            model=MODEL,
            contents=coder_prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=CodeOutput,
                system_instruction="Write clean, production-ready, well-commented Python code. Return the FULL file content."
            ),
        )
        code_out = CodeOutput.model_validate_json(code_resp.text)

        # Deterministic Python Syntax Gate
        try:
            compile(code_out.updated_code, code_out.file_path, "exec")
        except SyntaxError as e:
            feedback = f"Python SyntaxError on line {e.lineno}: {e.msg}"
            print(f"   ❌ Syntax Gate Failed: {feedback}")
            continue

        # AI QA Reviewer Agent
        print("🔍 [3/5] QA Reviewer auditing code...")
        qa_resp = client.models.generate_content(
            model=MODEL,
            contents=f"Spec:\n{spec.model_dump_json()}\n\nProposed Code:\n{code_out.updated_code}",
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ReviewResult,
                system_instruction="You are a strict QA Engineer. Approve only if all requirements are met with no obvious bugs."
            ),
        )
        review = ReviewResult.model_validate_json(qa_resp.text)
        if review.approved:
            print("   ✅ QA Gate Approved!")
            break
        else:
            feedback = review.feedback
            print(f"   ⚠️ QA Rejected: {feedback}")

    if not code_out:
        raise RuntimeError("Pipeline failed to produce valid code.")

    # Write the approved code to disk
    with open(code_out.file_path, "w", encoding="utf-8") as f:
        f.write(code_out.updated_code)

    # --- AGENT 4: DOC MAINTAINER ---
    print("📝 [4/5] Doc Maintainer updating README.md...")
    current_readme = open("README.md", "r", encoding="utf-8").read() if os.path.exists("README.md") else ""
    doc_resp = client.models.generate_content(
        model=MODEL,
        contents=(
            f"Update this README.md to document the new change cleanly without removing existing architecture diagrams.\n\n"
            f"Change Summary: {code_out.summary_of_changes}\n"
            f"New Code:\n{code_out.updated_code}\n\n"
            f"Existing README:\n{current_readme}"
        ),
        config=types.GenerateContentConfig(
            system_instruction="Output ONLY raw Markdown content for README.md. Do not include conversational intros, explanations, or markdown code fences wrapping the whole document."
        ),
    )
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(doc_resp.text.strip() + "\n")

    # Save PR metadata for GitHub Actions to read
    with open(".pr_meta.json", "w", encoding="utf-8") as f:
        json.dump({"title": spec.title, "body": f"{spec.rationale}\n\n### Changes\n{code_out.summary_of_changes}"}, f)

    print("🚀 [5/5] Files updated and ready for Pull Request!")

if __name__ == "__main__":
    run_pipeline()
