import os
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from dotenv import load_dotenv
from google import genai

load_dotenv(override=True)

EXCLUDED_KEYWORDS = (
    "image", "nano-banana", "omni", "tts", "embedding",
    "live", "transcribe", "decision", "genie", "lyria", "aqa"
)

STATIC_FALLBACK_MODELS = [
    "gemini-2.5-flash",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.6-flash",
    "gemini-3.7-flash",
    "gemini-3.8-flash",
    "gemini-4-hydrogen",
]

def _version_sort_key(model_name: str) -> tuple:
    """Sort ascending: older -> newer (2.5 -> 3.1 -> 3.5 -> 3.6 -> 3.8 -> 4.0)."""
    match = re.search(r"gemini-(\d+)(?:\.(\d+))?", model_name)
    major = int(match.group(1)) if match else 99
    minor = int(match.group(2)) if (match and match.group(2)) else 0
    is_preview = 1 if ("preview" in model_name or "exp" in model_name) else 0
    is_lite = 1 if "lite" in model_name else 0
    return (major, minor, is_preview, is_lite, model_name)

def _probe_single_model(client: genai.Client, model_name: str) -> tuple[str, str]:
    """Probes one model and returns (model_name, 'ok' | '503' | 'drop')."""
    try:
        resp = client.models.generate_content(
            model=model_name,
            contents="Reply with OK",
            config={"max_output_tokens": 128},
        )
        if resp and resp.text and "ok" in resp.text.lower():
            print(f"   ✅ [OK]   {model_name}")
            return model_name, "ok"
        print(f"   ⚠️ [EMPTY] {model_name} -> {resp.text!r}")
        return model_name, "drop"
    except Exception as e:
        err_first_line = str(e).splitlines()[0]
        if "503" in err_first_line or "UNAVAILABLE" in err_first_line:
            print(f"   ⏳ [503]  {model_name} -> {err_first_line}")
            return model_name, "503"
        print(f"   ❌ [DROP] {model_name} -> {err_first_line}")
        return model_name, "drop"

def get_model_chain() -> list[str]:
    """
    Pull allowed text models and probe all candidates in parallel at runtime:
    - 200 OK models go first (sorted older -> newer)
    - Transient 503 models go at the tail as secondary fallback
    - 404 / 429 (Free Tier limit: 0) models are dropped
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return STATIC_FALLBACK_MODELS

    client = genai.Client(api_key=api_key)

    candidates = []
    try:
        for m in client.models.list():
            name = m.name.replace("models/", "")
            actions = getattr(m, "supported_actions", []) or []
            if not name.startswith("gemini-"):
                continue
            if any(bad in name for bad in EXCLUDED_KEYWORDS):
                continue
            if actions and "generateContent" not in actions:
                continue
            candidates.append(name)
    except Exception as e:
        print(f"   ⚠️ Model listing failed ({e}); using STATIC_FALLBACK_MODELS")
        return STATIC_FALLBACK_MODELS


    healthy_models = []
    transient_503_models = []

    with ThreadPoolExecutor(max_workers=min(12, max(1, len(candidates)))) as pool:
        futures = {pool.submit(_probe_single_model, client, name): name for name in candidates}
        for future in as_completed(futures):
            name, status = future.result()
            if status == "ok":
                healthy_models.append(name)
            elif status == "503":
                transient_503_models.append(name)

    healthy_models.sort(key=_version_sort_key)
    transient_503_models.sort(key=_version_sort_key)

    ordered_models = healthy_models + transient_503_models
    return ordered_models if ordered_models else STATIC_FALLBACK_MODELS


if __name__ == "__main__":
    t0 = time.time()
    models = get_model_chain()
    print(f"Resolved {len(models)} models in {time.time() - t0:.2f}s (OK first -> 503 tail fallback):")
    for idx, m in enumerate(models, 1):
        print(f"  {idx}. {m}")
