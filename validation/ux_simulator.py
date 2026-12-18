import argparse
import os
import sys

from google.genai import types

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from factory.orchestrator import extract_tokens, generate_with_retry
from validation.schemas import UXWalkthroughReport


def load_extension_source(extension_dir: str) -> str:
    chunks = []
    for root, dirs, files in os.walk(extension_dir):
        dirs[:] = [d for d in sorted(dirs) if d not in {"vendor", "node_modules", "images", "icons"}]
        for fname in sorted(files):
            if fname.endswith((".json", ".html", ".js", ".css")):
                fpath = os.path.join(root, fname).replace("\\", "/")
                with open(fpath, "r", encoding="utf-8") as f:
                    chunks.append(f"--- FILE: {fpath} ---\n{f.read()}\n")
    return "\n".join(chunks)


def run_ux_walkthrough(extension_dir: str, persona: str) -> UXWalkthroughReport:
    print(f"🔍 Loading extension source from '{extension_dir}'...")
    ext_code = load_extension_source(extension_dir)
    prompt = (
        f"Simulate a realistic first-time user walkthrough of this Chrome Extension.\n"
        f"Persona: {persona}\n\n"
        f"Extension Source Code:\n{ext_code}\n\n"
        "Trace the exact user journey from clicking the extension icon to completing the core task. "
        "Cite exact filenames and DOM element IDs/classes where friction, confusion, or missing error handling occurs."
    )

    print("🧠 Running UX walkthrough via Gemini (with automatic 503/429 retry)...")
    resp = generate_with_retry(
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=UXWalkthroughReport,
            system_instruction=(
                "You are a UX researcher executing spec-grounded synthetic user walkthroughs. "
                "Ground every finding strictly in the provided HTML, CSS, JS, and manifest.json code."
            ),
        ),
    )
    _, _, t_tok = extract_tokens(resp)
    report = UXWalkthroughReport.model_validate_json(resp.text)

    os.makedirs("validation/reports", exist_ok=True)
    out_path = f"validation/reports/ux_{os.path.basename(extension_dir)}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(report.model_dump_json(indent=2))

    print(f"\n✅ UX Walkthrough saved to {out_path} (Tokens used: {t_tok})")
    print(f"📊 Overall UX Score: {report.overall_ux_score}/5.0 | Friction Points Found: {len(report.friction_points)}\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Grounded Synthetic User UX Walkthrough")
    parser.add_argument("--ext", default="extensions/tablesnap", help="Path to extension folder")
    parser.add_argument(
        "--persona",
        default="Corporate FP&A Analyst trying to export a messy legacy portal table to Excel in under 30 seconds",
        help="Target persona description",
    )
    args = parser.parse_args()
    run_ux_walkthrough(args.ext, args.persona)
