from pathlib import Path
ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
d = ROOT / "v3_new_world/modeling/derivations/42_l8_hydrology_pilot.md"
t = d.read_text(encoding="utf-8")
assert "## Addendum: R75" not in t
t = t.rstrip("\n") + """

## Addendum: R75 decisions and pilot p6 (`l8_routing_20260923_v6_p6`)

### R75-2 / R75-2a: calibration refused, standard kept

The one-lever calibration of the Earth anchor was run (`c1_l8_water_balance_v3.py`). It **refused**,
because the 0.35 target is unreachable in the published range:

| lever | Earth-anchor runoff ratio |
|---|---:|
| baseline | 0.246 |
| alpha 1.00 | 0.304 |
| soil capacity 50 mm (scratch sweep) | 0.288 |
| AET curve 1.0 | 0.262 |

At alpha 1.00, Cëaroi's own runoff ratio would have been 0.459 (against 0.403).

The author kept **alpha 1.26**. Stage A of record is `v2_a2`. The refused run's log is kept.

### R75-1: meander noise (`c1_l8_route_sheet_v6.py`)

**How it works:**
- Reservoirs are identified on the un-noised copy.
- Seeded smooth noise is added to a second routing copy:
  - seed 20260918, keys (slug, "l8_meander", octave);
  - octaves 6 / 15 / 40 km;
  - amplitude 0.5·g·15 km, capped at 25 m.
- Excluded from the noise: reservoirs (+3 px), lakes, rings, ports and courses.
- On Ela Tarëm, 14.9 M px were noised (p50 1.9 m, p99 25 m).

**Result:**
- Main-stem reach sinuosity (100 km reaches, 10 largest rivers): **p50 1.234** (p25 1.14, p75 1.33),
  against the R26 target of ~1.15–1.24.
- Max Strahler order rose from 6 to 7, as trunks merge.
- Endorheic share (17.9%), lake balances and mass balance are unchanged, so the noise created no
  basins.

### R75-3: ET lake 2

Lake 2 reports a 0.479 km³/yr author-sustained inflow (spring/aquifer). It is no longer flagged.

### Plate

`ela_tarem_l8_plate.png` (p6), with a copy in `Review/overlays and ai output/`. The pilot awaits
the author's sign-off before rollout.
"""
d.write_text(t, encoding="utf-8")
s = ROOT / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
u = s.read_text(encoding="utf-8")
assert "pilot p6" not in u
u = u.rstrip("\n") + """
- **Running log, 2026-09-23:** R75-2 calibration refused (0.35 is unreachable within the physical ranges).
  - **Author: keep α 1.26 (R75-2a).**
  - Pilot p6 (R75-1 meander noise + R75-3): sinuosity p50 1.234 (target 1.15–1.24); endorheic
    17.9% unchanged; mass balance closes.
  - Plate sent for sign-off.
"""
s.write_text(u, encoding="utf-8")
print("p6 recorded")
