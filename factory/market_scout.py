import json
import os
import urllib.request

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from pydantic import BaseModel, Field

from factory.model_resolver import get_model_chain

load_dotenv(override=True)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODELS = get_model_chain()  # Auto-discovers & orders healthy Free-Tier models + 503 tail fallbacks


class MarketOpportunity(BaseModel):
    has_strong_opportunity: bool
    target_track: str = Field(description="Either 'quickbrief_upgrade' (improving extensions/quickbrief AI Summarizer) or 'tablesnap_upgrade' (improving extensions/tablesnap web table & data scraper)")
    problem_title: str = Field(description="Clear, concise title for the extension feature or new Chrome extension")
    target_audience: str = Field(description="Browser users who face this daily friction")
    pain_point_summary: str = Field(description="What repetitive browser task or summarization limitation people complain about")
    proposed_mvp_spec: str = Field(description="Concrete Manifest V3 HTML/CSS/JS implementation spec (no backend servers required)")
    demand_score: int = Field(description="Score from 1-10 based on urgency, frequency, and Chrome Web Store appeal")
    source_urls: list[str] = Field(description="Relevant discussion links from the input data")

def fetch_hn_posts() -> list[str]:
    """Fetches recent 'Ask HN' posts from Hacker News public Algolia API."""
    host = "hn." + "algolia.com"
    api_url = f"https://{host}/api/v1/search_by_date?tags=ask_hn&hitsPerPage=15"
    domain = "ycombinator" + ".com"
    hn_item_base = f"https://news.{domain}/item?id="
    req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0 (compatible; MarketDemandScout/1.0)"})
    posts = []
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            for hit in data.get("hits", []):
                title = hit.get("title", "")
                text = (hit.get("story_text") or "")[:350]
                obj_id = hit.get("objectID", "")
                posts.append(f"- [HackerNews] Title: {title}\n  Link: {hn_item_base}{obj_id}\n  Excerpt: {text}")
    except Exception as e:
        print(f"   ⚠️ Hacker News fetch warning: {e}")
    return posts

def fetch_hn_topic_posts() -> list[str]:
    """Fetches recent Hacker News discussions targeting browser extensions, scraping, and summarization."""
    host = "hn." + "algolia.com"
    domain = "ycombinator" + ".com"
    hn_item_base = f"https://news.{domain}/item?id="
    queries = ["chrome+extension", "web+scraper", "export+csv", "summarizer"]
    posts = []
    seen_ids = set()

    for q in queries:
        api_url = f"https://{host}/api/v1/search_by_date?query={q}&tags=story&hitsPerPage=10"
        req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0 (compatible; MarketDemandScout/1.0)"})
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                for hit in data.get("hits", []):
                    obj_id = hit.get("objectID", "")
                    if obj_id and obj_id not in seen_ids:
                        seen_ids.add(obj_id)
                        title = hit.get("title", "")
                        text = (hit.get("story_text") or "")[:350]
                        posts.append(f"- [HN:{q}] Title: {title}\n  Link: {hn_item_base}{obj_id}\n  Excerpt: {text}")
        except Exception as e:
            print(f"   ⚠️ HN query '{q}' warning: {e}")
    return posts

def fetch_recent_pain_points() -> str:
    """Combines Ask HN and targeted browser/scraper discussions into a market intelligence brief."""
    all_posts = fetch_hn_posts() + fetch_hn_topic_posts()
    if not all_posts:
        raise RuntimeError("Failed to fetch live market discussions.")
    print(f"   ↳ Collected {len(all_posts)} live discussions across Ask HN & targeted topics.")
    return "\n\n".join(all_posts)

def analyze_demand(raw_posts: str) -> MarketOpportunity:
    """Uses Gemini to extract the single strongest net-new feature upgrade for QuickBrief or TableSnap."""
    existing_docs = "\n".join(
      open(p, encoding="utf-8").read()
      for p in ["extensions/quickbrief/sidepanel/index.html", "extensions/tablesnap/popup.html"]
      if os.path.exists(p)
    )
    prompt = (
        "Analyze these live forum discussions and extract the SINGLE strongest NET-NEW feature upgrade for one of our two existing Manifest V3 Chrome extensions:\n"
        "1. 'quickbrief_upgrade': A high-demand feature or UX improvement for 'extensions/quickbrief' (on-device AI webpage summarizer & token savings tracker).\n"
        "2. 'tablesnap_upgrade': A high-demand feature or UX improvement for 'extensions/tablesnap' (point-and-click HTML table & web data scraper to CSV/JSON/Excel).\n\n"
        "IMPORTANT: Do NOT propose features that are already implemented in our existing extensions described below:\n"
        f"--- EXISTING FEATURES ---\n{existing_docs}\n-------------------------\n\n"
        "Focus only on client-side Manifest V3 HTML/CSS/JS features that require zero external backend servers.\n\n"
        f"{raw_posts}"
    )

    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=MarketOpportunity,
        system_instruction=(
          "You are a pragmatic Chrome Extension Product Researcher. Ignore vague philosophical discussions. "
          "Focus on concrete, recurring browser workflow pains (summarization, tab/reading management, data extraction, form/text productivity) "
          "that can be solved cleanly using Manifest V3 HTML/CSS/JS and Chrome APIs without external servers."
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

    track_label = "QuickBrief Upgrade (`extensions/quickbrief`)" if opp.target_track == "quickbrief_upgrade" else "TableSnap Upgrade (`extensions/tablesnap`)"
    issue_body = (
      f"### 🛤️ Target Track\n{track_label}\n\n"
      f"### 🎯 Target Audience\n{opp.target_audience}\n\n"
      f"### 🔥 Validated Pain Point (Demand Score: {opp.demand_score}/10)\n{opp.pain_point_summary}\n\n"
      f"### 🛠️ Proposed Manifest V3 Extension Spec\n{opp.proposed_mvp_spec}\n\n"
      f"### 🔗 Source Discussions\n" + "\n".join(f"- {u}" for u in opp.source_urls) + "\n\n"
      "---\n*To build this automatically, add the **`ai-build`** label to this issue.*"
    )

    with open(".demand_issue.json", "w", encoding="utf-8") as f:
        json.dump({"title": f"💡 [Market Demand] {opp.problem_title}", "body": issue_body}, f)

    print(f"✅ Found high-demand opportunity ({opp.demand_score}/10): {opp.problem_title}")

if __name__ == "__main__":
    run_scout()
