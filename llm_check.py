"""LLM reasoning layer.

Two jobs:
  1. parse_report() — turn pasted free-text noon report into structured dict
  2. reason()       — plausibility judgment the deterministic rules can't make

LLM access is via the OpenAI client configured purely through env vars, so the
provider is swappable with zero code changes. Two supported paths:

  DEFAULT — Hugging Face Inference Providers (hosted Qwen, OpenAI-compatible).
      What the hackathon credits are for; fast; makes the Space work.
        LLM_BASE_URL=https://router.huggingface.co/v1
        LLM_API_KEY=hf_xxx
        LLM_MODEL=Qwen/Qwen2.5-14B-Instruct

  OFF THE GRID — local Ollama, fully offline (earns the 'Off the Grid' badge).
        LLM_BASE_URL=http://localhost:11434/v1
        LLM_API_KEY=not-needed
        LLM_MODEL=qwen2.5:14b-instruct

Copy .env.example to .env and fill in your key. The deterministic validators
are always the source of truth — the LLM NEVER does arithmetic.
"""

import json
import os
from openai import OpenAI

try:  # load .env if python-dotenv is installed (optional convenience)
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Defaults target the HF router; override any of these via environment / .env.
BASE_URL = os.getenv("LLM_BASE_URL", "https://router.huggingface.co/v1")
MODEL = os.getenv("LLM_MODEL", "Qwen/Qwen2.5-14B-Instruct")
API_KEY = os.getenv("LLM_API_KEY", "")

client = OpenAI(base_url=BASE_URL, api_key=API_KEY or "not-needed")


def llm_available() -> bool:
    """True if we have what we need to call the configured endpoint.

    HF router (and any hosted provider) needs a real key; local Ollama does not.
    The app uses this to decide whether to offer the LLM path or fall back to
    the offline regex parser.
    """
    if "localhost" in BASE_URL or "127.0.0.1" in BASE_URL:
        return True
    return bool(API_KEY) and "xxxx" not in API_KEY


PARSE_SYS = """You extract structured data from a ship's noon report.
Return ONLY a JSON object, no prose, no markdown fences.
Use these keys when present (omit if absent):
vessel_name, report_date, position, course_deg,
steaming_hours, distance_run, avg_speed, rpm_avg, slip_pct,
me_power_kw, me_load_pct,
me_fo_cons, ae_fo_cons, boiler_fo_cons, cyl_oil_cons,
fo_rob, fo_rob_prev, fo_bunkered, do_rob, fw_rob, fw_produced,
draft_fwd, draft_aft,
wind_force, sea_state, swell_m, air_temp, sea_temp.
Notes: wind_force is the Beaufort number, sea_state the Douglas number.
vessel_name and position stay as strings; everything else numeric.
All numeric values as numbers, not strings. Do not invent values."""


def parse_report(raw_text: str) -> dict:
    resp = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": PARSE_SYS},
            {"role": "user", "content": raw_text},
        ],
    )
    txt = resp.choices[0].message.content.strip()
    txt = txt.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        return json.loads(txt)
    except json.JSONDecodeError:
        return {}


REASON_SYS = """You are a senior marine superintendent reviewing a noon report.
You are given the parsed report and a list of findings already detected by
deterministic rules. Do NOT repeat those findings or re-check arithmetic.

Add ONLY operational-plausibility observations a rules engine can't make:
- consumption that looks too high/low for the speed, draft, and weather
- speed vs. weather mismatch (e.g. high speed in BF8)
- slip out of step with weather/fouling
- anything that looks physically implausible

Be concise. Output a JSON array; each item:
{"severity": "WARNING"|"ERROR", "field": "...", "message": "..."}
Empty array [] if nothing to add. No prose, no fences."""


def reason(report: dict, existing_findings: list[dict]) -> list[dict]:
    payload = {
        "report": report,
        "already_flagged": existing_findings,
    }
    resp = client.chat.completions.create(
        model=MODEL,
        temperature=0.2,
        messages=[
            {"role": "system", "content": REASON_SYS},
            {"role": "user", "content": json.dumps(payload)},
        ],
    )
    txt = resp.choices[0].message.content.strip()
    txt = txt.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        items = json.loads(txt)
        return items if isinstance(items, list) else []
    except json.JSONDecodeError:
        return []
