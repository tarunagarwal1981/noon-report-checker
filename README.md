---
title: Noon Report Sanity-Checker
emoji: ⚓
colorFrom: blue
colorTo: gray
sdk: gradio
sdk_version: 5.50.0
python_version: "3.11"
app_file: app.py
pinned: false
short_description: Flag errors in a ship's noon report with a small model
---

# ⚓ Noon Report Sanity-Checker

A small Gradio app for the **Build Small Hackathon** (Backyard AI track). Paste a
ship's daily noon report and a small model (Qwen2.5-14B, ≤32B) flags missing
fields, out-of-range values, arithmetic inconsistencies, and implausible
operational readings — so a real seafarer can catch reporting errors before they
reach the office.

## The one idea worth understanding

Validation is split into two layers, and that split is the whole point:

- **Deterministic layer (`validators.py`)** — the cheap, certain stuff. Missing
  fields, out-of-range values, and cross-field reconciliations (speed vs.
  distance ÷ hours, fuel ROB carry-over, draft trim). No model. Instant. 100%
  reliable. **This is the source of truth for anything numeric.**
- **LLM layer (`llm_check.py`)** — Qwen does only two things: parse the pasted
  free text into structured fields, and add plausibility judgments the rules
  can't make (consumption too high for the speed/weather, etc.).

The model never does arithmetic — that's where small models hallucinate. The
rules never do judgment. *"Why I didn't let the LLM do the math"* is also the
spine of the Field Notes write-up.

## Files

| File | Role |
|------|------|
| `app.py` | Gradio UI + orchestration |
| `validators.py` | Deterministic rule checks (no LLM) |
| `llm_check.py` | Qwen parse + plausibility layer (HF router or Ollama) |
| `schema.py` | Field definitions + ranges — **tune to a real vessel** |
| `sample_reports.py` | Clean + broken example reports |
| `tests/test_validators.py` | pytest suite pinning the rules |

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then paste your HF token into .env
```

## LLM provider (two options, swap via `.env`)

**Default — Hugging Face Inference Providers** (hosted Qwen, what the credits
are for; OpenAI-compatible router):

```
LLM_BASE_URL=https://router.huggingface.co/v1
LLM_API_KEY=hf_xxx
LLM_MODEL=Qwen/Qwen2.5-14B-Instruct
```

**Off the Grid — local Ollama** (fully offline; earns the badge):

```bash
ollama pull qwen2.5:14b-instruct && ollama serve
# in .env:
# LLM_BASE_URL=http://localhost:11434/v1
# LLM_API_KEY=not-needed
# LLM_MODEL=qwen2.5:14b-instruct
```

No code changes between the two — only env vars.

## Run

```bash
python app.py          # http://127.0.0.1:7860
pytest -q              # run the validator tests
```

Untick **"Use LLM to parse"** in the UI to exercise the offline regex fallback —
the app works with no model at all.

## Hugging Face Spaces note

A deployed Space can't reach your local Ollama. Ship the Space with the HF
router secrets (`LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`) set as Space secrets,
and the regex fallback as the safety net. Record the demo video locally if you
want to show the genuinely-offline Ollama path for the Off the Grid badge.

## Before the hack closes (June 15)

Get **one anonymised real noon report** from the seafarer you know and tune the
ranges in `schema.py` to that vessel. That's what turns this from a demo into
"solved a real problem for someone I know" — exactly what the Backyard AI track
rewards.
