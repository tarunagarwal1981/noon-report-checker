"""Noon report field schema: expected fields, types, and sane ranges.

Ranges are deliberately broad operational bounds — anything outside is
almost certainly a typo or unit error, not a real reading. Tune these to
the vessel/fleet you're actually checking.
"""

from __future__ import annotations  # allow `float | None` on Python 3.9

from dataclasses import dataclass


@dataclass
class FieldSpec:
    key: str
    label: str
    unit: str
    required: bool
    lo: float | None = None   # inclusive lower bound
    hi: float | None = None   # inclusive upper bound


# Core noon report fields. Extend as needed.
FIELDS: list[FieldSpec] = [
    FieldSpec("report_date",      "Report date",            "date",  True),
    FieldSpec("steaming_hours",   "Steaming hours",         "h",     True,  0,    24),
    FieldSpec("distance_run",     "Distance run (obs.)",    "nm",    True,  0,    900),
    FieldSpec("avg_speed",        "Average speed",          "kn",    True,  0,    30),
    FieldSpec("rpm_avg",          "Average RPM",            "rpm",   False, 0,    120),
    FieldSpec("slip_pct",         "Slip",                   "%",     False, -15,  40),
    FieldSpec("me_fo_cons",       "ME FO consumption",      "mt",    True,  0,    250),
    FieldSpec("ae_fo_cons",       "AE FO consumption",      "mt",    True,  0,    30),
    FieldSpec("fo_rob",           "FO ROB",                 "mt",    True,  0,    6000),
    FieldSpec("do_rob",           "DO ROB",                 "mt",    True,  0,    1500),
    FieldSpec("draft_fwd",        "Draft fwd",              "m",     False, 0,    25),
    FieldSpec("draft_aft",        "Draft aft",              "m",     False, 0,    25),
    FieldSpec("wind_force",       "Wind force (Beaufort)",  "bf",    False, 0,    12),
    FieldSpec("sea_state",        "Sea state (Douglas)",    "ds",    False, 0,    9),
]

REQUIRED = [f.key for f in FIELDS if f.required]
BY_KEY = {f.key: f for f in FIELDS}


# --- Tunable cross-field thresholds ----------------------------------------
# These drive the "advanced" reconciliation checks in validators.py. They are
# deliberately broad and generic. TUNE every one of them to a real vessel with
# your seafarer contact — do not treat the defaults as authoritative.

# Propeller pitch (metres). Needed to reconcile reported slip against engine
# revolutions. Left as None so the slip-reconciliation check stays DISABLED
# until you supply the real pitch — we never fabricate a value to check against.
PROP_PITCH_M: float | None = None         # e.g. 5.6 for a typical handysize CPP

# Reported slip vs. slip computed from RPM x pitch, in percentage points.
SLIP_TOLERANCE_PCT = 5.0

# Plausible ME fuel-oil burn rate band (mt per steaming hour). TUNE.
# Generic handysize at sea ~ 18-32 mt/day -> ~0.75-1.35 mt/h; band kept wide.
ME_FO_RATE_LO_MT_PER_H = 0.4
ME_FO_RATE_HI_MT_PER_H = 3.0

# "Calm" water: at or below this Beaufort, high slip is suspicious (fouling or
# a data error rather than weather).
CALM_WIND_BF = 3
HIGH_SLIP_PCT = 20.0

# "Heavy" weather: at or above this Beaufort, sustaining high speed is suspect.
ROUGH_WIND_BF = 8
HIGH_SPEED_KN = 14.0
