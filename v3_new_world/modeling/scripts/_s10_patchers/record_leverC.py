"""record_leverC.py -- R81 lever C build + result, the preservation pass, session running log, manifest row."""
from pathlib import Path

P = Path(__file__).resolve().parents[4]

r81 = P / "AUTHOR_RULINGS_2026-09-23_R81.md"
t = r81.read_text(encoding="utf-8")
assert "## Lever C build" not in t
t = t.rstrip("\n") + """

## Lever C build

- **air2d v5:** `c1_l4_air2d_v5 --snow-wb l8_water_balance_20260923_v2_p2b`, patcher `_s10_patchers/make_air2d_v5.py`.
  - **Null regression:** v5 without snow (`l4_air2d_20260924_v5_p2c_null`) reproduces the adopted `v4_r69_sth`,
    **12/12 arrays identical**.
  - **Lever run** (`l4_air2d_20260924_v5_p2c`): land-column albedo 0.223 to 0.561. The change in annual absorbed
    shortwave is 3.3e-16 (energy-neutral, asserted), and the seasonal-mean regression holds at 9.6e-7 °C.
- **Wind lags move** (`c1_l5_lag_check_v1` → `l5_lag_check_20260924_v1_p2c`): land 107.6 → 119.5 Ed and circulation
  123.9 → 127.1 Ed. Snow delays the spring warm-up. That is a third of a phase, so the whole L4 loop was re-run.
- **Loop** (`c1_pass2_leverC_chain_v1.ps1`, the R71 replay order; stage freezes `climate_stage_freeze_20260924_exp_p2c_f0…f7`):
  - winds v7 p2c (`--lag-entry air2d`), ocean v7 `p2c_ocean`, thermal core v3 p2c;
  - coupling v3 p2c: A 199.5765 against 199.5765 at baseline, ice unchanged in the fourth decimal, target mean 14.40 °C;
  - air2d v5 `p2c_loop`.
  - **Fixed point:** the lags from `p2c_loop` equal those from p2c to 0.01 Ed, so no second loop is needed.
- **Downstream:** L6 v10 p2c, with lever A's lake field and lever B's p2a land evaporation carried unchanged so only
  C moves. Then L7 p2c, stage A p2c, and L8 `v15_p2c_<slug>` on all eleven sheets. Every step was tracked, and the
  done-check requires PROVENANCE.

## Lever C result (`l8_pass2_leverC_compare_20260923_v1`, against lever B)

- **Deficit great lakes 11 → 10** (Arisca 5 crosses, 0.94 → 1.02).
  - Still in deficit: Arisca 1–4, Alturasia 1 and 5, Karas Guran 1, 3 and 5, and LP 4.
- **Köppen:** A 8.9 → 9.1, B 18.0 → 17.5, **C 27.0 → 25.4, D 43.0 → 45.3**, E 3.0 → 2.6. Colder snow-season
  winters move C to D; warmer summers shrink E.
- **Land water balance:** P 1,775 → 1,819 mm; PET 1,633 → 1,604; AET 920 → 902; Q 855 → 918; runoff ratio
  0.482 → **0.504**.
  - More snow storage and a later melt make runoff more efficient.
  - The 55–70° band's P p50 rises again, 1,339 → 1,426 mm (Earth ~450).
- **Rivers:** the Carrand 131k → 150k m³/s; runoff ratios up 1–5 points on every sheet.
- **Read:** lever C sharpens the seasons as designed. The land keeps moving wetter than the Earth anchor, so the
  wet-side tuning (entry 54) carries more weight.

## Preservation pass (author, entry 56: "Preserve every generation, its exact source and its reasoning")

- **62 scratchpad scripts** were archived into `scripts/_s10_patchers/`, hash-verified (`PATCHER_MANIFEST.json`,
  README catalogue).
- **44 backfilled provenance sidecars** (`c1_provenance_backfill_pass2_v1`): the 10 pass-2 experiment freezes (exact
  overrides diffed against v16) and the chain logs.
- **Lever A Kal Ushar** had no PROVENANCE (wrapper crash). It was re-run tracked; **17/17 arrays identical**; the
  original is set aside as `_NOPROV_a1`.
- **Erratum E003:** the loader's v16 hash was reconstructed exactly (the FREEZE-pointer re-point) and stored.
- **`registry/SET_ASIDE_REGISTER.json`** (`c1_set_aside_register_v1`) records all 25 set-aside folders with their
  ledger runs and reasons.
- **Registry v5** (`c1_generation_registry_v5`, tolerant of code-less sidecars) → `GENERATION_REGISTRY_20260923_v5`:
  714 generations; every pass-2 generation is grade A/B.
"""
r81.write_text(t + "\n", encoding="utf-8")

sr = P / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
t = sr.read_text(encoding="utf-8")
t = t.rstrip("\n") + """
- **Running log (pass 2, lever C):**
  - air2d v5 passed the null regression (12/12 identical); the lever run was energy-neutral (3e-16).
  - The wind lags moved +12 / +3 Ed, so the full L4 loop was re-run and reached a fixed point.
  - L6–L8 ran on all eleven sheets.
  - Results: deficit lakes 11 → 10; C 27.0 → 25.4 and D 43.0 → 45.3; runoff ratio 0.504; the Carrand 150k m³/s.
  - Preservation pass done (R81); registry v5. **Lever D (lake storage routing) is next.**
"""
sr.write_text(t + "\n", encoding="utf-8")

mf = P / "CEAROI_CURRENT_STATE_MANIFEST.md"
t = mf.read_text(encoding="utf-8")
old = "Levers C (snow albedo) and D (lake storage routing) next |"
assert t.count(old) == 1
t = t.replace(old, "Lever C DONE (air2d v5 seasonal snow albedo, energy-neutral; full L4 loop at a fixed point; freezes "
              "`climate_stage_freeze_20260924_exp_p2c_f0…f7`, f7 = lever C's L8 freeze; compare "
              "`l8_pass2_leverC_compare_20260923_v1`): deficit lakes → 10, Köppen A 9.1 / B 17.5 / C 25.4 / D 45.3 / E 2.6. "
              "Lever D (lake storage routing) next. Registry `GENERATION_REGISTRY_20260923_v5`; set-aside register "
              "`registry/SET_ASIDE_REGISTER.json` |")
mf.write_text(t, encoding="utf-8")
print("recorded")
