import argparse
import json
import os
import sys
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from factory.orchestrator import extract_tokens, generate_with_retry
from validation.schemas import ICPReport, PersonaEvaluation

load_dotenv(override=True)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


class CohortBatch(BaseModel):
    evaluations: list[PersonaEvaluation]


def _call_with_fallback(prompt: str, schema, system_instruction: str):
    resp = generate_with_retry(
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema,
            system_instruction=system_instruction,
        ),
    )
    _, _, tokens = extract_tokens(resp)
    return schema.model_validate_json(resp.text), tokens


def run_icp_study(extension_dir: str, positioning_pitch: str, cohorts: list[str], samples_per_cohort: int = 10) -> ICPReport:
    manifest_path = os.path.join(extension_dir, "manifest.json")
    manifest_text = open(manifest_path, "r", encoding="utf-8").read() if os.path.exists(manifest_path) else "{}"
    manifest_data = json.loads(manifest_text) if manifest_text.strip() else {}
    ext_name = manifest_data.get("name", os.path.basename(extension_dir))

    all_evaluations: list[PersonaEvaluation] = []
    total_tokens = 0

    system_msg = (
        "You are a rigorous behavioral market researcher using Semantic Similarity Rating (SSR) "
        "to simulate realistic, skeptical software buyers and browser extension users."
    )

    for idx, cohort in enumerate(cohorts, start=1):
        print(f"👥 [{idx}/{len(cohorts)}] Simulating {samples_per_cohort} diverse personas for cohort: '{cohort}'...")
        batch_prompt = (
            f"Simulate {samples_per_cohort} distinct, varied personas strictly within the '{cohort}' customer segment.\n"
            "Vary their company size, daily workflow, budget sensitivity, and technical comfort so no two personas are alike.\n\n"
            f"Extension Manifest:\n{manifest_text}\n\n"
            f"Positioning Pitch to Test:\n{positioning_pitch}\n\n"
            "CRITICAL ANTI-SYCOPHANCY RULES:\n"
            "- Do NOT flatter the product. Most users ignore or uninstall browser extensions.\n"
            "- Anchor every persona's score strictly to one of the 5 calibrated SSR intent anchors.\n"
            "- Include realistic objections (privacy concerns, existing tools like Excel/Python, subscription fatigue)."
        )
        batch, tokens = _call_with_fallback(batch_prompt, CohortBatch, system_msg)
        all_evaluations.extend(batch.evaluations)
        total_tokens += tokens

    print(f"🧠 Synthesizing final ICP report across {len(all_evaluations)} synthetic users...")
    cohort_averages = {}
    for cohort in cohorts:
        matches = [e.intent_score for e in all_evaluations if cohort.lower() in e.persona_name.lower()]
        if matches:
            cohort_averages[cohort] = round(sum(matches) / len(matches), 2)

    compact_summary = [
        {
            "persona": e.persona_name,
            "score": e.intent_score,
            "objection": e.top_objection,
            "hook": e.winning_hook,
        }
        for e in all_evaluations
    ]

    synthesis_prompt = (
        f"Synthesize this {len(all_evaluations)}-user synthetic market study for '{ext_name}'.\n"
        f"Positioning Tested: {positioning_pitch}\n"
        f"Cohort Score Breakdown: {json.dumps(cohort_averages)}\n\n"
        f"All Persona Results:\n{json.dumps(compact_summary, indent=2)}\n\n"
        "Identify the #1 winning ICP segment, craft the highest-converting Chrome Web Store headline for them, "
        "and pinpoint the single biggest feature gap."
    )

    synthesis, syn_tokens = _call_with_fallback(synthesis_prompt, ICPReport, system_msg)
    total_tokens += syn_tokens

    final_report = ICPReport(
        extension_name=ext_name,
        positioning_tested=positioning_pitch,
        evaluations=all_evaluations,
        top_icp_segment=synthesis.top_icp_segment,
        recommended_store_headline=synthesis.recommended_store_headline,
        top_feature_gap=synthesis.top_feature_gap,
    )

    os.makedirs("validation/reports", exist_ok=True)
    out_path = f"validation/reports/icp_{os.path.basename(extension_dir)}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(final_report.model_dump_json(indent=2))

    print(f"\n✅ 60-User ICP Report saved to {out_path} (Total Tokens: {total_tokens})")
    print(f"🏆 Winning ICP: {final_report.top_icp_segment}")
    print(f"📣 Recommended Store Headline: {final_report.recommended_store_headline}")
    print(f"🛠️ Top Feature Gap: {final_report.top_feature_gap}\n")
    return final_report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Gemini SSR Synthetic Market Research")
    parser.add_argument("--ext", default="extensions/tablesnap", help="Path to extension folder")
    parser.add_argument(
        "--pitch",
        default="Point-and-click any HTML table on a webpage and export to CSV, JSON, or Excel 100% locally in your browser.",
        help="Value proposition pitch to test",
    )
    parser.add_argument(
        "--cohorts",
        default="B2B Sales Lead Researcher, E-commerce Store Owner, Financial Data Analyst, Regulatory & Compliance Analyst, Academic Researcher, Operations & Procurement Manager",
        help="Comma-separated customer cohorts",
    )
    parser.add_argument("--samples", type=int, default=10, help="Synthetic personas per cohort")
    args = parser.parse_args()

    cohort_list = [c.strip() for c in args.cohorts.split(",") if c.strip()]
    run_icp_study(args.ext, args.pitch, cohort_list, args.samples)
