"""Noon Report Sanity-Checker — Gradio app.

Flow: paste raw report -> LLM parse -> deterministic rules -> LLM plausibility
   -> severity-coloured findings panel + parsed-field readback.

Custom theme = the 'Off-Brand' badge. Runs fully local = 'Off the Grid'.
"""

import html as _html
import json
import re

import gradio as gr

from validators import run_all
from mapping import normalize_report
from sample_reports import (RAW_SAMPLE_1, RAW_SAMPLE_2, RAW_SAMPLE_3,
                            RAW_SAMPLE_4, RAW_SAMPLE_5, RAW_SAMPLE_6,
                            RAW_SAMPLE_JSON)
import llm_check

SEV_COLOR = {"CRITICAL": "#b3001b", "ERROR": "#d97706", "WARNING": "#ca8a04"}


def _render_findings(rows) -> str:
    """Render findings as a self-contained HTML panel (no clipping, version-
    independent). `rows` is a list of [severity, category, field, detail]."""
    if rows is None:
        return ('<div style="padding:14px 16px;color:#9aa0a6">'
                'Paste a report and click <b>Check report</b>.</div>')
    if not rows:
        return ('<div style="padding:14px 16px;border-radius:8px;'
                'background:#0f5132;color:#d1e7dd;font-weight:600">'
                '✓ No issues found — every cross-check reconciles.</div>')

    head = ('<tr style="text-align:left;border-bottom:1px solid #444">'
            '<th style="padding:6px 10px">Severity</th>'
            '<th style="padding:6px 10px">Category</th>'
            '<th style="padding:6px 10px">Field</th>'
            '<th style="padding:6px 10px">Detail</th></tr>')
    body = ""
    for sev, cat, field, detail in rows:
        color = SEV_COLOR.get(str(sev), "#555")
        body += (
            '<tr style="border-bottom:1px solid #2a2a2a;vertical-align:top">'
            f'<td style="padding:8px 10px"><span style="background:{color};'
            'color:#fff;padding:2px 8px;border-radius:4px;font-weight:700;'
            f'white-space:nowrap;font-size:12px">{_html.escape(str(sev))}</span></td>'
            f'<td style="padding:8px 10px;white-space:nowrap;color:#bcd">'
            f'{_html.escape(str(cat))}</td>'
            f'<td style="padding:8px 10px;white-space:nowrap">'
            f'{_html.escape(str(field))}</td>'
            f'<td style="padding:8px 10px;line-height:1.45">'
            f'{_html.escape(str(detail))}</td>'
            '</tr>')
    return (
        '<div style="max-height:620px;overflow:auto;border:1px solid #333;'
        'border-radius:8px">'
        '<table style="width:100%;border-collapse:collapse;'
        'font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:13px">'
        f'<thead>{head}</thead><tbody>{body}</tbody></table></div>')


def _maybe_json(text: str):
    """Detect JSON-object input. Returns (report_dict, error_message).
    If the text looks like JSON but won't parse, error_message explains why
    instead of silently falling back to the free-text path."""
    t = text.strip()
    strict = t.startswith("{")               # user clearly intends JSON
    if strict:
        candidate = t
    elif t.endswith("}") and "{" in t:       # JSON block pasted below some text
        candidate = t[t.index("{"):]
    else:
        return None, None
    cleaned = re.sub(r",(\s*[}\]])", r"\1", candidate)  # tolerate trailing commas
    try:
        obj = json.loads(cleaned)
    except json.JSONDecodeError as e:
        if strict:
            return None, (f"Invalid JSON: {e.msg} (line {e.lineno}, column {e.colno}). "
                          "Make sure the box contains ONLY the JSON object.")
        return None, None                    # ambiguous -> fall back to text path
    if not isinstance(obj, dict):
        return (None, "JSON must be an object like {\"field\": value, ...}.") if strict \
            else (None, None)
    return obj, None


def analyse(raw_text, use_llm_parse):
    if not raw_text or not raw_text.strip():
        return _render_findings(None), "{}"

    # 1. parse — JSON input is used directly; otherwise LLM or regex.
    rows = []
    json_report, json_err = _maybe_json(raw_text)
    if json_err is not None:
        return _render_findings([["ERROR", "INPUT", "JSON", json_err]]), "{}"
    if json_report is not None:
        # Unwrap nested exports and map source field names to our schema.
        report = normalize_report(json_report)
        if not report:
            return _render_findings([[
                "ERROR", "INPUT", "JSON",
                "Parsed the JSON but found no recognisable noon-report fields. "
                "Check the field names, or paste the report as free text instead.",
            ]]), json.dumps(json_report, indent=2)
    elif use_llm_parse and llm_check.llm_available():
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
    findings = run_all(report)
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

    return _render_findings(rows), json.dumps(report, indent=2)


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
                s1 = gr.Button("1 · clean day", size="sm")
                s2 = gr.Button("2 · fuel error", size="sm")
                s3 = gr.Button("3 · speed mismatch", size="sm")
            with gr.Row():
                s4 = gr.Button("4 · out of range", size="sm")
                s5 = gr.Button("5 · heavy weather", size="sm")
                s6 = gr.Button("6 · messy + error", size="sm")
            with gr.Row():
                sj = gr.Button("7 · JSON input", size="sm")
            inp = gr.Textbox(label="Raw noon report — paste free text or a JSON object",
                             lines=16, value=RAW_SAMPLE_1)
            use_llm = gr.Checkbox(value=True, label="Use LLM to parse free text "
                                  "(ignored when input is JSON; uncheck for offline regex)")
            btn = gr.Button("Check report", variant="primary")
        with gr.Column(scale=1):
            gr.Markdown("**Findings**")
            out_findings = gr.HTML(_render_findings(None))
            parsed = gr.Code(label="Parsed fields", language="json")

    # Sample buttons load text into the box. Sample 6 is shorthand, so it also
    # switches the LLM parse on (the regex fallback can't read it).
    s1.click(lambda: RAW_SAMPLE_1, outputs=inp)
    s2.click(lambda: RAW_SAMPLE_2, outputs=inp)
    s3.click(lambda: RAW_SAMPLE_3, outputs=inp)
    s4.click(lambda: RAW_SAMPLE_4, outputs=inp)
    s5.click(lambda: RAW_SAMPLE_5, outputs=inp)
    s6.click(lambda: (RAW_SAMPLE_6, True), outputs=[inp, use_llm])
    sj.click(lambda: RAW_SAMPLE_JSON, outputs=inp)

    btn.click(analyse, [inp, use_llm], [out_findings, parsed])

if __name__ == "__main__":
    demo.launch()
