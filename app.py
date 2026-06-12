"""Noon Report Sanity-Checker — Gradio app.

Flow: paste raw report -> LLM parse -> deterministic rules -> LLM plausibility
   -> severity-coloured findings table + parsed-field readback.

Custom theme = the 'Off-Brand' badge. Runs fully local = 'Off the Grid'.
"""

import gradio as gr
import pandas as pd

from validators import run_all
from sample_reports import RAW_SAMPLE_1, RAW_SAMPLE_2, RAW_SAMPLE_3
import llm_check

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
    """Regex fallback so the app degrades gracefully with no LLM. Handles the
    clean-label samples (1 & 2); the shorthand sample (3) needs the LLM parse."""
    import re
    pats = {
        "course_deg":     r"course[:\s]+(\d+(?:\.\d+)?)",
        "steaming_hours": r"steaming\s*(?:hours?|hrs?)[:\s]*(\d+(?:\.\d+)?)",
        "distance_run":   r"distance[^\d]*(\d+(?:\.\d+)?)",
        "avg_speed":      r"avg(?:erage)?\s*speed[:\s]+(\d+(?:\.\d+)?)",
        "rpm_avg":        r"RPM[:\s]+(\d+(?:\.\d+)?)",
        "slip_pct":       r"slip[:\s]+(-?\d+(?:\.\d+)?)",
        "me_power_kw":    r"ME power[:\s]+(\d+(?:\.\d+)?)",
        "me_load_pct":    r"ME load[:\s]+(\d+(?:\.\d+)?)",
        "me_fo_cons":     r"ME FO cons[:\s]+(\d+(?:\.\d+)?)",
        "ae_fo_cons":     r"AE FO cons[:\s]+(\d+(?:\.\d+)?)",
        "boiler_fo_cons": r"Boiler FO cons[:\s]+(\d+(?:\.\d+)?)",
        "cyl_oil_cons":   r"Cyl(?:inder)?\s*oil cons[:\s]+(\d+(?:\.\d+)?)",
        "fo_rob_prev":    r"FO ROB prev[:\s]+(\d+(?:\.\d+)?)",
        "fo_rob":         r"FO ROB[:\s]+(\d+(?:\.\d+)?)",
        "fo_bunkered":    r"Bunkered[:\s]+(\d+(?:\.\d+)?)",
        "do_rob":         r"DO ROB[:\s]+(\d+(?:\.\d+)?)",
        "fw_rob":         r"FW ROB[:\s]+(\d+(?:\.\d+)?)",
        "fw_produced":    r"FW produced[:\s]+(\d+(?:\.\d+)?)",
        "draft_fwd":      r"Draft fwd[:\s]+(\d+(?:\.\d+)?)",
        "draft_aft":      r"Draft aft[:\s]+(\d+(?:\.\d+)?)",
        "wind_force":     r"Wind[:\s]+BF\s*(\d+(?:\.\d+)?)",
        "sea_state":      r"Sea[:\s]+DS\s*(\d+(?:\.\d+)?)",
        "swell_m":        r"Swell[:\s]+(\d+(?:\.\d+)?)",
        "air_temp":       r"Air temp[:\s]+(-?\d+(?:\.\d+)?)",
        "sea_temp":       r"Sea temp[:\s]+(-?\d+(?:\.\d+)?)",
    }
    out = {}
    for k, p in pats.items():
        m = re.search(p, text, re.I)
        if m:
            out[k] = float(m.group(1))
    # text fields (not numeric)
    m = re.search(r"Vessel[:\s]+([A-Za-z0-9 .'\-]+?)(?:\s{2,}|\s+IMO|\n|$)", text)
    if m:
        out["vessel_name"] = m.group(1).strip()
    m = re.search(r"Date[:\s]+(\d{4}-\d{2}-\d{2})", text)
    if m:
        out["report_date"] = m.group(1)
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
            gr.Markdown("**Load a sample report:**")
            with gr.Row():
                s1 = gr.Button("Sample 1 · clean day", size="sm")
                s2 = gr.Button("Sample 2 · fuel error", size="sm")
                s3 = gr.Button("Sample 3 · messy text", size="sm")
            inp = gr.Textbox(label="Raw noon report", lines=16, value=RAW_SAMPLE_1)
            use_llm = gr.Checkbox(value=True, label="Use LLM to parse "
                                  "(uncheck for offline regex fallback)")
            btn = gr.Button("Check report", variant="primary")
        with gr.Column(scale=1):
            out_df = gr.Dataframe(label="Findings",
                                  headers=["Severity", "Category", "Field", "Detail"],
                                  wrap=True)
            parsed = gr.Code(label="Parsed fields", language="json")

    # Sample buttons load text into the box. Sample 3 is shorthand, so it also
    # switches the LLM parse on (the regex fallback can't read it).
    s1.click(lambda: RAW_SAMPLE_1, outputs=inp)
    s2.click(lambda: RAW_SAMPLE_2, outputs=inp)
    s3.click(lambda: (RAW_SAMPLE_3, True), outputs=[inp, use_llm])

    btn.click(analyse, [inp, use_llm], [out_df, parsed])

if __name__ == "__main__":
    demo.launch()
