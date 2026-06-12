# Demo video — shot list (~75–90s)

Record at the live Space: https://tarunagarwal1981-noon-report-checker.hf.space
Keep `realistic_noon_reports.md` open in another tab to copy/paste fast.
Do one dry run first. Narrate, or add captions in iMovie afterward.

---

**0:00–0:12 — Hook + context**
Show the app header. Say:
> "Every ship writes a noon report by hand, every day. They contain errors —
> a fuel figure that doesn't add up, a distance that doesn't match the speed.
> This catches them before they reach the office, using a small model."

**0:12–0:30 — Report A: the clean day**
Paste Report A → click *Check report*.
> "A clean report — every cross-check reconciles, so it stays quiet. No noise."
(Show the empty findings table.)

**0:30–0:55 — Report B: the planted error (the payoff)**
Paste Report B → *Check report*.
> "Same vessel, next day. One number is wrong — the fuel remaining was typed
> as 1097.6 instead of 1087.6. Watch."
Point at the CRITICAL row.
> "It flags the exact 10-tonne discrepancy, with the arithmetic shown. And
> notice — the language model never did that subtraction. Deterministic rules
> own the math. The model isn't allowed near it. That's the whole design."

**0:55–1:15 — Report C: why the model earns its place**
Tick *Use LLM to parse*. Paste Report C (the shorthand one) → *Check report*.
> "Real reports aren't tidy. This is officer-shorthand — abbreviations, run-on.
> A regex parser would choke. The small model reads it, extracts every field,
> and the rules then confirm the numbers are clean."
(Show the parsed-fields panel + empty findings.)

**1:15–1:30 — Close**
> "A 7-billion-parameter model, on a Hugging Face Space, that also runs fully
> offline — which is the real constraint at sea. Built small, on purpose."

---

## Optional: Off the Grid badge segment (record separately)
Run the app locally with Ollama, Wi-Fi OFF, and capture 10–15s of it working
with no connection. Splice it in near the close as proof of the offline claim.

## Practical tips
- Cap it at ~90s (check the hackathon's max length on the rules page).
- Zoom the browser to ~125% so text is legible in the recording.
- Pre-stage the three reports in a scratch note for instant paste.
- If the LLM path is slow on a cold provider, click once and let it load before
  recording the C segment — or pre-warm it with a throwaway run.
