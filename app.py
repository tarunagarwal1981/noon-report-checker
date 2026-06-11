"""Noon Report Sanity-Checker — Gradio app.

Flow: paste raw report -> LLM parse -> deterministic rules -> LLM plausibility
   -> severity-coloured findings table + parsed-field readback.

Custom theme = the 'Off-Brand' badge. Runs fully local = 'Off the Grid'.
"""

import gradio as gr
import pandas as pd

from validators import run_all
import llm_check

SAMPLE = """Vessel: MV Example  Date: 2026-06-05
Steaming hrs: 23.5   Distance: 360 nm   Avg speed: 14.2 kn
RPM: 78   Slip: 4%
ME FO cons: 38.5 mt   AE FO cons: 3.2 mt
FO ROB prev: 980 mt   FO ROB: 938 mt   Bunkered: 0
DO ROB: 210 mt
Draft fwd: 8.1 m   Draft aft: 8.9 m
Wind: BF5   Sea: DS4"""

SEV_COLOR = {"CRITICAL": "#b3001b", "ERROR": "#d97706", "WARNING": "#ca8a04"}


def analyse(raw_text, use_llm_parse):
    if not raw_text or not raw_text.strip():
        return pd.DataFrame(columns=["Severity", "Category", "Field", "Detail"]), "{}"

    # 1. parse
    rows = []
    if use_llm_parse and llm_check.llm_available():
        try:
            report = llm_check.parse_report(raw_text)
        except Exception as exc:
            report = _naive_parse(raw_text)
            rows.append([
                "WARNING", "MISSING_DATA", "LLM parse",
                f"LLM unavailable ({type(exc).__name__}); used offline regex fallback. "
                "Check LLM_API_KEY in .env and restart the app after editing.",
            ])
    else:
        report = _naive_parse(raw_text)

    # 2. deterministic checks
    findings = [f for f in run_all(report)]
    rows.extend(f.as_row() for f in findings)

    # 3. LLM plausibility layer (best-effort; skip silently if endpoint down)
    try:
        extra = llm_check.reason(report, [dict(zip(
            ["severity", "category", "field", "message"], r)) for r in rows])
        for e in extra:
            rows.append([e.get("severity", "WARNING"), "PLAUSIBILITY",
                         e.get("field", "-"), e.get("message", "")])
    except Exception:
        pass

    df = pd.DataFrame(rows, columns=["Severity", "Category", "Field", "Detail"])
    import json
    return df, json.dumps(report, indent=2)


def _naive_parse(text: str) -> dict:
    """Tiny regex-free fallback so the app degrades gracefully offline."""
    import re
    pats = {
        "steaming_hours": r"steaming hrs?[:\s]+([\d.]+)",
        "distance_run":   r"distance[:\s]+([\d.]+)",
        "avg_speed":      r"avg speed[:\s]+([\d.]+)",
        "me_fo_cons":     r"ME FO cons[:\s]+([\d.]+)",
        "ae_fo_cons":     r"AE FO cons[:\s]+([\d.]+)",
        "fo_rob_prev":    r"FO ROB prev[:\s]+([\d.]+)",
        "fo_rob":         r"FO ROB[:\s]+([\d.]+)",
        "do_rob":         r"DO ROB[:\s]+([\d.]+)",
        "draft_fwd":      r"Draft fwd[:\s]+([\d.]+)",
        "draft_aft":      r"Draft aft[:\s]+([\d.]+)",
    }
    out = {}
    for k, p in pats.items():
        m = re.search(p, text, re.I)
        if m:
            out[k] = float(m.group(1))
    return out


def style_severity(df: pd.DataFrame):
    def color(val):
        return f"color: white; background-color: {SEV_COLOR.get(val, '')}; font-weight: 600"
    return df.style.applymap(color, subset=["Severity"])


with gr.Blocks(theme=gr.themes.Base(
        primary_hue="cyan", secondary_hue="slate",
        font=[gr.themes.GoogleFont("IBM Plex Sans"), "sans-serif"]),
        title="Noon Report Sanity-Checker") as demo:

    gr.Markdown("## ⚓ Noon Report Sanity-Checker\n"
                "Paste a daily vessel report. Flags missing fields, "
                "out-of-range values, arithmetic inconsistencies, and "
                "implausible operational readings — before they reach the office.")

    with gr.Row():
        with gr.Column(scale=1):
            inp = gr.Textbox(label="Raw noon report", lines=14, value=SAMPLE)
            use_llm = gr.Checkbox(value=True, label="Use LLM to parse "
                                  "(uncheck for offline regex fallback)")
            btn = gr.Button("Check report", variant="primary")
        with gr.Column(scale=1):
            out_df = gr.Dataframe(label="Findings",
                                  headers=["Severity", "Category", "Field", "Detail"],
                                  wrap=True)
            parsed = gr.Code(label="Parsed fields", language="json")

    btn.click(analyse, [inp, use_llm], [out_df, parsed])

if __name__ == "__main__":
    demo.launch()
