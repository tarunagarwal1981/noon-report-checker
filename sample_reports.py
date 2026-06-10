"""Example noon reports for the demo and the test suite.

CLEAN — a well-formed report that should produce zero deterministic findings.
BROKEN — the same report with three planted problems:
    1. avg speed disagrees with distance / steaming hours  (INCONSISTENT_DATA)
    2. FO ROB carry-over doesn't reconcile                 (INCONSISTENT_DATA)
    3. wind force out of Beaufort range                    (OUT_OF_RANGE)
"""

# --- Raw free-text (what an officer pastes into the app) -------------------

CLEAN_TEXT = """Vessel: MV Backyard  Date: 2026-06-06
Steaming hrs: 24.0   Distance: 336 nm   Avg speed: 14.0 kn
RPM: 78   Slip: 4%
ME FO cons: 38.5 mt   AE FO cons: 3.2 mt
FO ROB prev: 980 mt   FO ROB: 938.3 mt   Bunkered: 0
DO ROB: 210 mt
Draft fwd: 8.1 m   Draft aft: 8.9 m
Wind: BF5   Sea: DS4"""

BROKEN_TEXT = """Vessel: MV Backyard  Date: 2026-06-06
Steaming hrs: 24.0   Distance: 336 nm   Avg speed: 18.0 kn
RPM: 78   Slip: 4%
ME FO cons: 38.5 mt   AE FO cons: 3.2 mt
FO ROB prev: 980 mt   FO ROB: 950 mt   Bunkered: 0
DO ROB: 210 mt
Draft fwd: 8.1 m   Draft aft: 8.9 m
Wind: BF14   Sea: DS4"""

# --- Pre-parsed structured form (skips the LLM; used by the test suite) -----

CLEAN = {
    "report_date": "2026-06-06",
    "steaming_hours": 24.0,
    "distance_run": 336.0,
    "avg_speed": 14.0,
    "rpm_avg": 78.0,
    "slip_pct": 4.0,
    "me_fo_cons": 38.5,
    "ae_fo_cons": 3.2,
    "fo_rob_prev": 980.0,
    "fo_rob": 938.3,
    "fo_bunkered": 0.0,
    "do_rob": 210.0,
    "draft_fwd": 8.1,
    "draft_aft": 8.9,
    "wind_force": 5.0,
    "sea_state": 4.0,
}

# distance/hours = 14.0 kn but avg_speed reported 18.0  -> speed mismatch
# prev 980 - cons 41.7 + 0 = 938.3 but ROB reported 950 -> ROB drift
# wind_force 14 > Beaufort max 12                        -> out of range
BROKEN = {
    **CLEAN,
    "avg_speed": 18.0,
    "fo_rob": 950.0,
    "wind_force": 14.0,
}
