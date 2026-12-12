import os
import time
import qrcode
from dotenv import load_dotenv
from google import genai


# 1. Load your Gemini API key (override=True ensures .env wins)
load_dotenv(override=True)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def ask_agent(agent_name: str, task: str) -> str:
    """Calls Gemini to act as one of the satirical factory agents."""
    print(f"\n🤖 [{agent_name}] is thinking...")
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=(
            f"You are {agent_name} inside an absurdly over-engineered 'Enterprise Software Factory'. "
            f"Keep your response to 2-3 short, hilarious sentences full of corporate buzzwords, "
            f"YAML obsession, and fake rigor. Task: {task}"
        ),
    )
    output = response.text.strip()
    print(f"   ↳ {output}")
    time.sleep(1)
    return output

def run_factory():
    print("==================================================")
    print("🏭 INITIALIZING ENTERPRISE SOFTWARE FACTORY v4.1")
    print("==================================================")

    # --- STAGE 1: INTAKE ---
    bug = input("\n🚨 Enter an urgent customer bug (e.g., 'Checkout broken since Oct'): ")
    print(f"\n📥 [Intake Triage] Bug received: '{bug}'")
    print("❄️  [Auto-Triage] Status: OUT OF SCOPE -> Moved to Backlog Icebox (Est. Q4 2029).")
    time.sleep(1)

    print("\n📱 [VP] Just read an X post about Software Factories! Loading factory.yaml v4.1...")
    yaml_spec = "version: 4.1\nrigor: maximum\nsynergy: true\nactual_code: false\n"

    # --- STAGE 2: ENTERPRISE SOFTWARE FACTORY ---
    ask_agent("Spec Linter Agent", "Validate the indentation of factory.yaml v4.1 and complain about a missing trailing space.")
    
    print("\n⚙️  [Orchestrator Agent] Spinning up sub-agents...")
    rfc = ask_agent("RFC Writer Agent", "Draft RFC-419 proposing we add 4 more layers of abstraction before touching any product code.")
    rigor_note = ask_agent("Prompt Refiner Agent", "Add extreme enterprise rigor to RFC-419 without solving the customer's checkout bug.")
    
    print("\n🧹 [Whitespace Quota Agent] Merging 10,000 whitespace-only PRs to boost velocity metrics...")
    for i in range(1, 4):
        print(f"   ✓ Merged PR #{i * 3333}: Fixed 1 space in factory.yaml")
        time.sleep(0.4)

    ask_agent("Spec Reviewer Agent", "Review your own proposal (v4.2) and enthusiastically approve your own PR.")

    # Governance Loop
    print("\n⚖️  [Governance Gate] Evaluating v4.2...")
    time.sleep(1)
    print("❌ [Governance Gate] REJECTED: Needs more rigor!")
    print("🧬 [Sub-Factory Generator] Spawning Meta-Factory v1.0 to generate meta-prompts...")
    ask_agent("Meta-Factory v1.0", "Generate a prompt that tells the Orchestrator to generate better prompts.")
    
    print("\n⚖️  [Governance Gate] Re-evaluating after Meta-Factory intervention...")
    time.sleep(1)
    print("✅ [Governance Gate] APPROVED!")
    print("📊 [Eval Harness] Grading YAML formatting... Factory Dashboard updated: 99.4% RIGOR SCORE!")

    # --- STAGE 3: GOVERNANCE & SYNERGY ---
    print("\n📅 [Factory Sync] 48 attendees joined the MWF call.")
    print("💡 [Action Item] Migrating factory.yaml + RFC-419 into factory.qr.png...")
    
    qr_payload = f"FACTORY v4.2 (99.4% RIGOR)\n{yaml_spec}\nRFC-419: {rfc[:120]}..."
    qr_img = qrcode.make(qr_payload)
    qr_img.save("factory.qr.png")
    print("🖼️  Saved 'factory.qr.png' to your repository!")

    print("\n⏱️  [Factory Sync] 2 minutes left on the call... Briefly checking 'Actual Product'...")
    print("⛔ [Actual Product] Still blocked on Meta-Factory v2. Returning to Backlog Icebox (Q4 2029).")

    print("\n==================================================")
    print("🎉 Q4 DELIVERABLE COMPLETE!")
    print("🥔 Net Output: 1 (one) poteto")
    print("==================================================")

if __name__ == "__main__":
    run_factory()
