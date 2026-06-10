# Cursor Prompt — Noon Report Sanity-Checker (Build Small Hackathon)

Copy everything below this line into Cursor (as your first chat message, or save as `PROJECT_BRIEF.md` in the repo root and reference it).

---

## Project Brief

You are helping me build a **Noon Report Sanity-Checker** — a Gradio app for the Hugging Face "Build Small Hackathon" (Backyard AI track: solve a real problem for someone you know). The user is a ship officer who pastes a daily noon report; the app flags anomalies before the report reaches the office.

I am a maritime product manager with 20+ years of vessel operations experience. Treat me as the domain expert — ask me about maritime semantics, don't guess.

## Hard Constraints (hackathon rules — never violate)

1. **Model ≤ 32B parameters.** We use **Qwen2.5-14B-Instruct**, served locally via Ollama (OpenAI-compatible endpoint at `http://localhost:11434/v1`). Never silently add a cloud LLM API call — we're targeting the "Off the Grid — no cloud APIs" bonus badge.
2. **Built on Gradio, deployed to Hugging Face Spaces.** Final deliverable must run as a HF Space.
3. **Submission deadline: Mon, June 15, 2026 23:59 UTC** — bias toward shipping working increments over perfect architecture.
4. Bonus badges we're targeting: **Off the Grid** (no cloud APIs), **Off-Brand** (custom Gradio frontend/theme), **Field Notes** (blog post — keep a `NOTES.md` of decisions worth writing about).

## Core Design Principle (do not deviate)

**Two-layer validation. The LLM never does arithmetic.**

- **Layer 1 — Deterministic (`validators.py`):** missing required fields, out-of-range values, cross-field arithmetic reconciliation. Pure Python, instant, 100% reliable. This layer is the source of truth for anything computable.
- **Layer 2 — LLM (`llm_check.py`):** only two jobs: (a) parse free-text noon reports into a structured dict, (b) operational plausibility judgments rules can't make (e.g., consumption too low for speed/draft/weather, speed implausible for reported Beaufort force). The LLM must never re-check or contradict Layer 1 arithmetic.

A 14B model will hallucinate math; the deterministic layer keeps the app honest. This split is the project's whole thesis.

## Existing Scaffold (already written — start from these)

I have 5 working files; I'll paste them into the repo. Do not rewrite them from scratch — extend them.

```
noon-report-checker/
├── app.py              # Gradio Blocks UI: textbox → findings DataFrame + parsed JSON
├── validators.py       # Finding dataclass; missing/range/consistency checks; severity sort
├── llm_check.py        # parse_report() + reason() via OpenAI client → Ollama
├── schema.py           # FieldSpec dataclass; 14 noon-report fields with units + ranges
├── sample_reports.py   # (empty — needs creating)
└── requirements.txt    # gradio, openai, pandas
```

Current state: validators are tested and correctly catch (1) avg-speed vs distance/hours mismatch >5%, (2) FO ROB carry-over drift >1mt, (3) trimmed-by-head warning. Severity taxonomy: `CRITICAL | ERROR | WARNING`; categories: `MISSING_DATA | OUT_OF_RANGE | INCONSISTENT_DATA | PLAUSIBILITY`.

## Build Plan (work in this order)

### Milestone 1 — Local app runs end-to-end (June 5–6)
- Set up venv, install requirements, verify `python app.py` launches.
- Create `sample_reports.py`: 5 sample reports — 1 clean, 4 with planted errors (unit typo, ROB drift, speed mismatch, missing fields). Add a dropdown in the UI to load them.
- Add `tests/test_validators.py` (pytest): one test per check, plus edge cases (zero steaming hours, empty report, non-numeric values). Validators must be 100% covered — they're the trust anchor.

### Milestone 2 — More domain checks (June 6–8)
Extend `validators.py` (I'll supply domain numbers when you need them):
- **Slip vs. RPM/speed consistency**: slip% should reconcile with RPM, propeller pitch (make pitch a configurable vessel parameter), and observed speed.
- **SFOC sanity**: ME FO cons per steaming hour vs. expected band for the power implied by RPM.
- **DO ROB carry-over** (same pattern as FO).
- **Date continuity**: if previous report date supplied, gap should be ~24h.
- Make vessel parameters (propeller pitch, max RPM, range bounds) a `vessel_profile.json` the user can edit — different ships, different sanity bands.

### Milestone 3 — LLM layer hardening (June 8–10)
- Add retry + JSON-repair on LLM parse failures (one retry with the error appended, then fall back to regex parser).
- Show a clear UI badge for which parser ran: "LLM parse" vs "offline fallback".
- Prompt-test `reason()` against the 5 samples; tune REASON_SYS so it doesn't duplicate Layer-1 findings.
- Add a "Why?" expander per LLM finding showing the model's one-line rationale.

### Milestone 4 — Off-Brand UI + Spaces deploy (June 10–13)
- Custom Gradio theme: maritime feel, severity-coloured findings (CRITICAL=#b3001b, ERROR=#d97706, WARNING=#ca8a04), monospace parsed-fields panel. Distinctive, not default-Gradio.
- **Spaces deployment reality check:** HF Spaces can't reach my local Ollama. Plan: deploy with the regex fallback as default ON, plus a `LLM_BASE_URL` env/Space secret so I can point it at a hosted inference endpoint of the *same* Qwen2.5-14B model if available. Keep the local-first story intact for the demo video (recorded locally, fully offline). Never substitute a different/bigger model to make Spaces work.
- `README.md` with HF Spaces metadata header (`sdk: gradio`), setup instructions for both local-Ollama and Space modes.

### Milestone 5 — Submission assets (June 13–15)
- 2–3 min demo video script: paste broken report → instant deterministic flags → LLM plausibility insight → fix → clean pass.
- `NOTES.md` → Field Notes blog post draft: "Why I didn't let the LLM do the math."
- Social post draft.

## Working Conventions

- Python 3.11+, type hints everywhere, dataclasses over dicts for internal structures.
- Keep modules small and single-purpose; no frameworks beyond Gradio + openai client + pandas + pytest.
- Every new check gets: a test, a severity, a category, and a message that tells the officer *what to fix*, not just what's wrong.
- When you need a maritime constant or realistic value range, **ask me** — do not invent domain numbers.
- Run pytest before declaring any milestone done.
- Append every non-obvious design decision to `NOTES.md` with a one-line rationale (feeds the blog post).

## Definition of Done

A HF Space where a ship officer pastes a real (anonymised) noon report and gets a severity-sorted findings table in <10s (fallback mode) that catches: missing fields, unit typos, ROB drift, speed/distance mismatch, and at least one LLM-only plausibility insight — with zero cloud API calls in the local configuration.

Start with Milestone 1. First action: set up the project structure, venv, and confirm the existing scaffold runs.
