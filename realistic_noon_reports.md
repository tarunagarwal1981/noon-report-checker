# Realistic noon reports (demo set)

Stand-in data until your seafarer contact sends a real anonymised report.
Modelled on a **handysize bulk carrier (~37,000 dwt), laden, at sea** — values
are internally consistent so the checker behaves predictably in a demo. Paste
any block below into the app's "Raw noon report" box.

Vessel particulars assumed (for tuning `schema.py` later):
main engine ~6,500 kW, service speed ~12.5 kn, at-sea ME burn ~24–26 mt/day.

---

## Report A — clean day (expected: 0 findings)

A well-formed report. Every cross-check reconciles, so the app should return an
empty findings table — the "all good" case.

```
Vessel: MV Backyard   IMO: 9876543   Voyage: 14 (Singapore -> Fujairah)
Date: 2026-06-06  1200 UTC   Position: 04 12 N  098 45 E   Course: 287 T
Steaming hours: 24.0   Distance run (obs): 298 nm   Avg speed: 12.4 kn
RPM: 98   Slip: 3.8 %
ME FO cons: 24.6 mt   AE FO cons: 2.3 mt
FO ROB prev: 1142.0 mt   FO ROB: 1115.1 mt   Bunkered: 0 mt
DO ROB: 88.5 mt
Draft fwd: 10.30 m   Draft aft: 10.55 m
Wind: BF4   Sea: DS3
```

---

## Report B — realistic data-entry error (expected: 1 CRITICAL, FO ROB)

The next day, continuing from A. Everything is plausible *except* the fuel ROB:
the officer typed **1097.6** where the carry-over (1115.1 − 27.5 cons) should be
**1087.6** — a 10 mt transposition, exactly the kind of slip that quietly walks
into the office and skews the monthly fuel reconciliation.

```
Vessel: MV Backyard   IMO: 9876543   Voyage: 14 (Singapore -> Fujairah)
Date: 2026-06-07  1200 UTC   Position: 06 38 N  095 02 E   Course: 291 T
Steaming hours: 24.0   Distance run (obs): 305 nm   Avg speed: 12.7 kn
RPM: 99   Slip: 4.1 %
ME FO cons: 25.1 mt   AE FO cons: 2.4 mt
FO ROB prev: 1115.1 mt   FO ROB: 1097.6 mt   Bunkered: 0 mt
DO ROB: 86.0 mt
Draft fwd: 10.28 m   Draft aft: 10.53 m
Wind: BF5   Sea: DS4
```

Expected finding: `CRITICAL · INCONSISTENT_DATA · FO ROB` — ROB doesn't
reconcile (prev 1115.1 − cons 27.5 = 1087.6, reported 1097.6, drift +10.0 mt).

---

## Report C — messy free-text (expected: 0 findings, LLM parse only)

A terse, abbreviated entry — the way a tired officer actually scribbles it. The
numbers are clean, but the offline regex fallback will miss most fields; this is
the one that shows why the LLM parse layer earns its place. Tick **"Use LLM to
parse"** for this one.

```
NR 07/0800Z MV Backyard v.14. Stmg 23.8h, dist 291 obs, spd 12.2k,
me 98rpm slip 3.5. Bunkers used: ME HFO 24.1mt, AE 2.2mt.
ROB FO 1063.3 (was 1089.6), DO 83. Drafts F10.20 / A10.50.
Wx NE'ly F4, sea 3, slt swell. Mng ECDIS course made good 289.
```

Reconciles: 291 nm / 23.8 h = 12.2 kn; prev 1089.6 − 26.3 cons = 1063.3 ROB.

---

## A note on realism

Real noon reports carry far more (ME load/power, scavenge & exhaust temps,
cylinder oil, boiler fuel, ROB by grade, weather route, ETA). This set keeps the
fields the checker reasons over. When the real report lands, the highest-value
tuning is: propeller pitch (`PROP_PITCH_M`) to unlock the slip reconciliation,
and the vessel's true at-sea ME burn band (`ME_FO_RATE_*`) in `schema.py`.
