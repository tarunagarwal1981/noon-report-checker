"""Example noon reports for the demo and the test suite.

Two kinds of fixtures live here:

1. RAW_SAMPLE_1/2/3 — full free-text reports wired to the app's "Sample"
   buttons. Modelled on a handysize bulk carrier, laden, at sea. Internally
   consistent so they behave predictably in a demo:
       Sample 1 — clean day            -> 0 findings
       Sample 2 — fuel ROB typo        -> 1 CRITICAL (FO ROB)
       Sample 3 — officer shorthand    -> 0 findings (LLM parse only)

2. CLEAN / BROKEN — pre-parsed dicts used by the test suite.
       BROKEN plants: speed/distance mismatch, FO ROB drift, wind out of range.
"""

# --- Raw free-text reports (the app's Sample buttons) ----------------------

RAW_SAMPLE_1 = """Vessel: MV Backyard   IMO: 9876543   Voyage: 14 (Singapore -> Fujairah)
Date: 2026-06-06  1200 UTC
Position: 04 12 N  098 45 E   Course: 287 T
Steaming hours: 24.0   Distance run (obs): 298 nm   Avg speed: 12.4 kn
RPM: 98   Slip: 3.8 %   ME power: 6200 kW   ME load: 72 %
ME FO cons: 24.6 mt   AE FO cons: 2.3 mt   Boiler FO cons: 0.4 mt   Cyl oil cons: 118 L
FO ROB prev: 1142.0 mt   FO ROB: 1115.1 mt   Bunkered: 0 mt
DO ROB: 88.5 mt   FW ROB: 312 mt   FW produced: 18 mt
Draft fwd: 10.30 m   Draft aft: 10.55 m
Wind: BF4   Sea: DS3   Swell: 1.5 m   Air temp: 29 C   Sea temp: 30 C"""

RAW_SAMPLE_2 = """Vessel: MV Backyard   IMO: 9876543   Voyage: 14 (Singapore -> Fujairah)
Date: 2026-06-07  1200 UTC
Position: 06 38 N  095 02 E   Course: 291 T
Steaming hours: 24.0   Distance run (obs): 305 nm   Avg speed: 12.7 kn
RPM: 99   Slip: 4.1 %   ME power: 6350 kW   ME load: 74 %
ME FO cons: 25.1 mt   AE FO cons: 2.4 mt   Boiler FO cons: 0.4 mt   Cyl oil cons: 121 L
FO ROB prev: 1115.1 mt   FO ROB: 1097.6 mt   Bunkered: 0 mt
DO ROB: 86.0 mt   FW ROB: 305 mt   FW produced: 17 mt
Draft fwd: 10.28 m   Draft aft: 10.53 m
Wind: BF5   Sea: DS4   Swell: 2.0 m   Air temp: 28 C   Sea temp: 30 C"""

RAW_SAMPLE_3 = """NR 07/0800Z MV Backyard v.14. Pos 07 02N 094 30E, co 289T.
Stmg 23.8h, dist 291 obs, spd 12.2k, me 98rpm slip 3.5, load ~73%.
Bunkers used: ME HFO 24.1mt, AE 2.2mt, blr 0.3, cyl oil 115L.
ROB FO 1063.3 (was 1089.6), DO 83, FW 298 (made 16).
Drafts F10.20 / A10.50. Wx NE'ly F4, sea 3, swell 1.2m, air 29 sea 30."""

# --- Pre-parsed structured fixtures (used by the test suite) ----------------

CLEAN = {
    "vessel_name": "MV Backyard",
    "report_date": "2026-06-06",
    "position": "04 12 N 098 45 E",
    "course_deg": 287.0,
    "steaming_hours": 24.0,
    "distance_run": 336.0,
    "avg_speed": 14.0,
    "rpm_avg": 78.0,
    "slip_pct": 4.0,
    "me_power_kw": 6200.0,
    "me_load_pct": 72.0,
    "me_fo_cons": 38.5,
    "ae_fo_cons": 3.2,
    "boiler_fo_cons": 0.4,
    "cyl_oil_cons": 118.0,
    "fo_rob_prev": 980.0,
    "fo_rob": 938.3,
    "fo_bunkered": 0.0,
    "do_rob": 210.0,
    "fw_rob": 312.0,
    "fw_produced": 18.0,
    "draft_fwd": 8.1,
    "draft_aft": 8.9,
    "wind_force": 5.0,
    "sea_state": 4.0,
    "swell_m": 1.5,
    "air_temp": 29.0,
    "sea_temp": 30.0,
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
