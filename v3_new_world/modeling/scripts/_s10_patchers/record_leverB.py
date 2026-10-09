from pathlib import Path

P = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")

r81 = P / "AUTHOR_RULINGS_2026-09-23_R81.md"
t = r81.read_text(encoding="utf-8")
assert "## Lever A result" not in t
t = t.rstrip("\n") + """

## Lever A result (`l8_pass2_leverA_compare_20260923_v1`)

- Deficit great lakes 18 → 17; only Alturasia lake 3 crosses (inflow/evaporation 0.965 → 1.007).
- Runoff ratios rise 1–3 points; the endorheic share falls (ET 13.4 → 9.0%, LP 8.6 → 6.0%).
- Köppen A 8.8 → 8.9, B 26.5 → 24.8, C 21.9 → 22.6, D 39.9 → 40.7, E 3.0 → 3.0.
- The Carrand rises from 117k to 132k m³/s.

## Lever B build

- **L6:** `c1_l6_precip_v10 --lake-field --land-et` → `l6_precip_20260924_v10_p2b`. Lever A is retained.
  - Each land cell becomes a moisture source: esat(T) · β_k · (1 − f_lake), where β_k = AET/PET per phase. It comes
    from the lever-A stage A (`l8_water_balance_20260923_v2_p2a`); the land-mean β is 0.408.
  - The fixed 40% recycling discount on the land sink is removed.
  - It completed on attempt 2.
  - Land precipitation is **1,775 mm per Cëaroi year** (lever A 1,397, **+27%**). The interior-to-coast gradient
    flattens.
  - The 55–70° band p50 is 1,339 mm per 360 Ed (Earth ~450). This is flagged.
- **Earth check:** `c1_l6_recycling_diag_v1` → `l6_recycling_diag_20260924_v1_p2b`. It is a tagged solve with
  land-only sources on the same operator, which reproduces the checked moisture to within 6e-4.
  - The share of land precipitation recycled from land evaporation is **0.448** (Earth ~0.40; v9 assumed 0.40).
  - By |lat|: 0–10 0.47, 10–25 0.58, 25–40 0.34, 40–55 0.43, 55–70 0.40, 70–90 0.34.
- **Downstream chain:** `c1_pass2_leverB_chain_v1.ps1`.
  - Experiment freeze `climate_stage_freeze_20260924_exp_p2b_v1`.
  - L7 `l7_koppen_20260922_v3_p2b`; stage A `l8_water_balance_20260923_v2_p2b`.
  - L8 `l8_routing_20260923_v15_p2b_<slug>` on all eleven sheets.
  - The Maris wrapper crashed after the producer finished, leaving no provenance. That folder was set aside as
    `..._p2b_maris_NOPROV_a1` and Maris was re-run tracked; all 17 arrays are **bit-identical**.

## Lever B result (`l8_pass2_leverB_compare_20260923_v1`, against lever A)

- **Deficit great lakes 17 → 11.**
  - Crossing: Alturasia 2 and 4, Karas Guran 2 and 4, Kethara 2, Maris 1.
  - Still in deficit: Arisca 1–5 (nearly unmoved, 0.35–0.94), Alturasia 1 and 5, Karas Guran 1, 3 and 5, and LP 4.
- **Köppen:** A 8.9 → 8.9, **B 24.8 → 18.0**, C 22.6 → 27.0, D 40.7 → 43.0, E 3.0 → 3.0.
- **Land water balance (stage A):** P 1,397 → 1,775 mm; AET/P 0.585 → 0.518; runoff ratio 0.415 → **0.482**
  (Earth ~0.35–0.40).
  - By sheet: Maris 0.70, Sironia 0.71, Kal Torith 0.66.
- **Largest rivers:**
  - Ela Tarëm 40.8k → 66.4k m³/s; Maris 5.7k → 10.5k m³/s.
  - The Carrand is unchanged at ~131k m³/s.
  - LP lake 3's outflow falls from 16.0k to 12.7k m³/s. This is flagged for inspection.
- **Endorheic share:** ET 9.0 → 5.0%, LP 6.0 → 4.3%, Alturasia 4.0 → 2.4%.
- **Feedback:** β recomputed on the lever-B climate is 0.456 (was 0.408). The loop is positive but damped: the next
  iteration adds roughly another ~5% of land precipitation. It is carried to the convergence pass.
- **Read:** the recycling physics is on the Earth anchor, but the land is now **wetter than Earth's balance**: runoff
  ratio above the anchor, B below Earth's ~30%. The R45 §2c arid drift is reversed and overshot. It is tuned when all
  four levers are in (R79-2).
"""
r81.write_text(t + "\n", encoding="utf-8")

sr = P / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
t = sr.read_text(encoding="utf-8")
assert "entry 50" not in t
t = t.rstrip("\n") + """
- **Author, 2026-09-23 (entry 50):** *"second l4-8 pass"* → **R81**.
  - Entry 51: all four levers A–D approved, run in order, each measured before the next.
  - Entry 52: *"retry"*, after a session break.
  - Entry 53: *"proceed"*, after a second session break.
- **Running log (pass 2):**
  - **Lever A:** lake field (13.77 M km²), L6 v9 p2a after 14 attempts (host), then the chain → deficit lakes
    18 → 17 and B 26.5 → 24.8.
  - **Lever B:** L6 v10 p2b, recycling diagnostic 0.448 (Earth ~0.40), chain.
    - The Maris re-run was bit-identical.
    - Deficit lakes 17 → 11; B 24.8 → 18.0; land runoff ratio 0.482. The land is now wetter than the Earth anchor.
    - Recorded in R81.
"""
sr.write_text(t + "\n", encoding="utf-8")

mf = P / "CEAROI_CURRENT_STATE_MANIFEST.md"
t = mf.read_text(encoding="utf-8")
old = "| next | **L4–L8 pass 2** (R79-2:"
assert t.count(old) == 1
t = t.replace(old, "| L8 pass 2 (R81, in progress) | Lever A DONE (`l6_precip_20260924_v9_p2a` → `*_p2a` chain; compare "
              "`l8_pass2_leverA_compare_20260923_v1`). Lever B DONE (`l6_precip_20260924_v10_p2b` → `*_p2b` chain; compare "
              "`l8_pass2_leverB_compare_20260923_v1`; recycling `l6_recycling_diag_20260924_v1_p2b` = 0.448). Deficit lakes "
              "18 → 17 → 11; Köppen B 26.5 → 24.8 → 18.0. Experiment freezes `climate_stage_freeze_20260924_exp_p2a_v1` / "
              "`_p2b_v1`. Levers C (snow albedo) and D (lake storage routing) next |\n" + old, 1)
mf.write_text(t, encoding="utf-8")
print("recorded")
