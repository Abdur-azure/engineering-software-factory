import json
import os
import urllib.request
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from pydantic import BaseModel, Field

load_dotenv(override=True)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODELS = ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]

class MarketOpportunity(BaseModel):
    has_strong_opportunity: bool
    problem_title: str = Field(description="Clear, concise title for a software tool solving this pain point")
    target_audience: str = Field(description="Who has this problem (e.g., freelancers, Shopify sellers, developers)")
    pain_point_summary: str = Field(description="What manual or frustrating task people are complaining about")
    proposed_mvp_spec: str = Field(description="Concrete 3-bullet Python CLI or automation tool spec to solve it")
    demand_score: int = Field(description="Score from 1-10 based on urgency and willingness to pay")
    source_urls: list[str] = Field(description="Relevant discussion links from the input data")

def fetch_recent_pain_points() -> str:
    """Fetches recent 'Ask HN' and software workflow posts from Hacker News public Algolia API."""
    host = "hn." + "algolia.com"
    api_url = f"https://{host}/api/v1/search_by_date?tags=ask_hn&hitsPerPage=20"
    domain = "ycombinator" + ".com"
    hn_item_base = f"https://news.{domain}/item?id="
    req = urllib.request.Request(api_url, headers={"User-Agent": "MarketDemandScout/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            posts = []
            for hit in data.get("hits", []):
                title = hit.get("title", "")
                text = (hit.get("story_text") or "")[:400]
                obj_id = hit.get("objectID", "")
                posts.append(f"- Title: {title}\n  Link: {hn_item_base}{obj_id}\n  Excerpt: {text}")
            return "\n\n".join(posts)
    except Exception as e:
        raise RuntimeError(f"Failed to fetch market feed: {e}")

def analyze_demand(raw_posts: str) -> MarketOpportunity:
    """Uses Gemini to extract the single strongest monetizable software pain point."""
    prompt = (
        "Analyze these recent developer/founder forum posts and identify the SINGLE strongest "
        "unmet software or workflow automation pain point that could be built as a focused Python tool.\n\n"
        f"{raw_posts}"
    )
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=MarketOpportunity,
        system_instruction=(
            "You are a pragmatic SaaS Product Researcher. Ignore vague philosophical discussions. "
            "Focus on concrete, recurring workflow pains (data parsing, invoicing, reporting, compliance, developer productivity) "
            "where users would pay $10-$50/month or a one-time license to save hours of manual work."
        ),
    )
    for model_name in MODELS:
        try:
            resp = client.models.generate_content(model=model_name, contents=prompt, config=config)
            return MarketOpportunity.model_validate_json(resp.text)
        except errors.APIError as e:
            if e.code in (404, 429, 500, 503):
                continue
            raise
    raise RuntimeError("All Gemini models unavailable for Market Demand Scout.")

def run_scout():
    print("📡 [1/2] Fetching live market discussions...")
    raw_posts = fetch_recent_pain_points()

    print("🧠 [2/2] Analyzing posts for validated software demand...")
    opp = analyze_demand(raw_posts)

    if not opp.has_strong_opportunity or opp.demand_score < 7:
        print(f"ℹ️ No high-scoring opportunity found today (Score: {opp.demand_score}/10). Skipping issue creation.")
        return

    issue_body = (
        f"### 🎯 Target Audience\n{opp.target_audience}\n\n"
        f"### 🔥 Validated Pain Point (Demand Score: {opp.demand_score}/10)\n{opp.pain_point_summary}\n\n"
        f"### 🛠️ Proposed Python MVP Spec\n{opp.proposed_mvp_spec}\n\n"
        f"### 🔗 Source Discussions\n" + "\n".join(f"- {u}" for u in opp.source_urls) + "\n\n"
        f"---\n*To build this automatically, add the **`ai-build`** label to this issue.*"
    )

    with open(".demand_issue.json", "w", encoding="utf-8") as f:
        json.dump({"title": f"💡 [Market Demand] {opp.problem_title}", "body": issue_body}, f)

    print(f"✅ Found high-demand opportunity ({opp.demand_score}/10): {opp.problem_title}")

if __name__ == "__main__":
    run_scout()
