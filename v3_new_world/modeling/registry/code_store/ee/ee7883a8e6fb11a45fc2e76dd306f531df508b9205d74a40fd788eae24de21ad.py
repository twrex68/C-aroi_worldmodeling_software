"""record_leverD.py -- R81 lever D build + result; session running log; manifest ⭐ row; complete record §3.6."""
from pathlib import Path

P = Path(__file__).resolve().parents[4]

LEVER_D = """
## Lever D build (level-pool lake storage routing, L8 only)

- **Router `cearoi_route_v3`** (patcher `_s10_patchers/make_route_lib_v3.py`). It is v2 plus `lake_level_pool` and
  `accumulate_phases_storage`; v2's pass-through path is unchanged.
  - At each SPILLING lake: dS/dt = I − E − Q, with S = A·h.
  - The outlet is a broad-crested weir, Q = 1.7·w·h^1.5, with w = 5·Q̄^0.5 (hydraulic geometry; W_COEF declared).
  - The periodic steady state over 16 phases is solved by backward Euler (24 sub-steps per phase, Newton per step),
    then rescaled so annual out = annual net.
  - Annual decisions (spill, endorheic, deficit) are untouched.
- **Earth anchor** (`earth_anchor_level_pool`, Ladoga → Neva, A 17,700 km², Q̄ 2,500 m³/s, a stylised ±100% May
  snowmelt inflow). Observed Neva: ±15–20%, peak July–August.

  | w_coef | outflow half-range | peak month |
  |---|---|---|
  | 2.5 | ±19% | Aug |
  | **5 (declared)** | ±30% | Jul |
  | 10 | ±44% | Jul |

  The timing is right throughout. The amplitude is bracketed; the Neva's measured ~350 m source width alone would
  imply ~7. W_COEF 5 is carried as the middle.
- **Driver `c1_l8_route_sheet_v16 --lake-storage`** (patcher `make_route_v16.py`).
  - **Null regression:** v16 without storage (`l8_routing_20260924_v16_p2d_null_kal_torith`) reproduces
    `…v15_p2c_kal_torith`, **17/17 arrays identical**.
- **Chain** `c1_pass2_leverD_chain_v1.ps1`, on lever C's freeze of record `climate_stage_freeze_20260924_exp_p2c_f7`.
  - Output `l8_routing_20260924_v16_p2d_<slug>` on all eleven sheets. Every step is tracked; the done-check requires
    PROVENANCE.
  - Annual mass is identical to lever C on every sheet.

## Lever D result (`l8_pass2_leverD_compare_20260924_v1`, `c1_pass2_compare_v2`, against lever C)

- **17,054 spilling lakes are level-pool routed.** Every sheet converges except LP (next bullet). Pre-rescale closure
  is ≤ 2.4e-5.
  - Median seasonal level range: 1.7–2.3 m (Polnaria 0.8 m); the largest 9–17 m.
  - **LP: 3 of 5,359 lakes did not reach periodicity in 400 spin-up years** (closure residual up to 6.6% before
    rescale). These are century-scale lakes whose outflow is nearly constant. Annual mass is conserved by the rescale.
  - *Debt:* a Newton-on-periodicity initialisation.
- **Great-lake outlets now flow year-round:**
  - the Carrand 0–349,389 → **144,525–152,760 m³/s**;
  - ET-61's lake 1: 11,870–121,123 → 42,837–49,904;
  - Kal Ushar 1: 2,223–24,419 → 13,010–14,582;
  - Alturasia 2: 0–7,061 → 1,573–2,111;
  - Kethara 1: 1,587–49,359 → 10,772–29,312;
  - LP 3: 4,198–61,379 → 13,265–14,792.
- **Large rivers (Q̄ ≥ 1,000 m³/s) with a phase below 10% of their mean:** Kal Ushar 65 → 42%, Alturasia 84 → 64%,
  LP 88 → 77%. Dry-phase river cells: Polnaria 1.3 → 0.0%, LP 0.1 → 0.0%.
- **Unchanged by design:** deficit lakes (10), Köppen, runoff ratios, endorheic shares, annual discharges.
- **Finding for tuning:** rivers that no lake feeds stay very flashy. ET's largest river runs 621–184,654 m³/s, and
  Sironia and Kethara are 100% / 88% "weak-phase". L8 moves each phase's runoff to the mouth in the same phase: there
  is no channel travel time and baseflow is thin. Earth's large rivers swing about 2–5× between low and high flow,
  not about 300×.
  - *Debt:* channel routing delay (a Muskingum or linear-reservoir reach) and groundwater baseflow.

## Pass 2 complete

**Levers A–D are done.** The state of record is **experiment** status:
- climate: `climate_stage_freeze_20260924_exp_p2c_f7`;
- hydrology: `l8_routing_20260924_v16_p2d_<slug>`.

Adopting it (freeze v17) is ADQ-53 (`CEAROI_S11_HANDOFF_2026-09-23.md` §0).
"""
r81 = P / "AUTHOR_RULINGS_2026-09-23_R81.md"
t = r81.read_text(encoding="utf-8")
assert "## Lever D build" not in t
r81.write_text(t.rstrip("\n") + "\n" + LEVER_D, encoding="utf-8")

sr = P / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
t = sr.read_text(encoding="utf-8").rstrip("\n")
t += """
- **Author, 2026-09-23 (entry 57):** *"proceed"* → lever D.
- **Running log (pass 2, lever D):**
  - `cearoi_route_v3` (level-pool storage) and driver v16. The null regression is 17/17 identical.
  - The Earth anchor, Ladoga–Neva, has the right timing, amplitude bracketed by w_coef 2.5–5.
  - 11 sheets are done. The Carrand now runs 144.5–152.8k m³/s across the year (was 0–349k); every great-lake outlet
    flows year-round; annual results are unchanged. Non-lake rivers stay flashy (finding: no channel delay or
    baseflow).
  - **PASS 2 COMPLETE.**
- **Author, 2026-09-23 (entry 58):** *"once this is done document all work and write a comprehensive session description
  including all discussions, mistakes, successes, findings, data, and files. then write a handoff for taking this
  finalized work and doing one more high detail cosmetic carve into the topography layer before preserving everything
  for layer 9 build, creation of the ~30k world map, and the associated continent images, and building the 3d
  multilayer globe artifact with data overlays, and point to point route measuring on the surface."*
  - Written: `CEAROI_S10_COMPLETE_RECORD_2026-09-23.md`, `CEAROI_S11_HANDOFF_2026-09-23.md` and derivation 44.
  - ADQ-53…59 were added to the decision queue.
"""
sr.write_text(t + "\n", encoding="utf-8")

mf = P / "CEAROI_CURRENT_STATE_MANIFEST.md"
t = mf.read_text(encoding="utf-8")
old = "Lever D (lake storage routing) next. Registry"
assert t.count(old) == 1
t = t.replace(old, "**Lever D DONE** (level-pool lake storage, `cearoi_route_v3` + driver v16 `--lake-storage`; "
              "`l8_routing_20260924_v16_p2d_<slug>`; compare `l8_pass2_leverD_compare_20260924_v1`): great-lake outlets "
              "flow year-round (Carrand 144.5–152.8k m³/s). **PASS 2 COMPLETE, experiment status; adoption = ADQ-53.** "
              "Next: `CEAROI_S11_HANDOFF_2026-09-23.md`. Registry", 1)
mf.write_text(t, encoding="utf-8")

cr = P / "CEAROI_S10_COMPLETE_RECORD_2026-09-23.md"
t = cr.read_text(encoding="utf-8")
old = "### 3.6 Lever D: lake storage routing\n*(filled in below when the eleven-sheet run and the comparison complete)*\n"
assert t.count(old) == 1
t = t.replace(old, """### 3.6 Lever D: lake storage routing (entry 57; R81 lever D; derivation 44 §4)
- **The pass-1 flag:** the per-phase lake buffering let the Carrand fall to about 3 m³/s in one phase, and under lever C
  its outlet ran 0–349,389 m³/s across the year.
- **The build:**
  - Level-pool routing at every spilling lake: S = A·h, a weir outlet Q = 1.7·w·h^1.5, w = 5·Q̄^0.5, periodic steady
    state (`cearoi_route_v3`; driver v16 `--lake-storage`).
  - **The null regression:** v16 without storage matches v15, 17/17 arrays.
  - **The Earth anchor, Ladoga → Neva:** the peak lags the inflow by 2–3 months (observed July–August). Amplitude is
    ±19% at w_coef 2.5 and ±30% at 5, against the observed ±15–20%.
- **The result:**
  - 17,054 lakes are routed. The Carrand runs **144,525–152,760 m³/s**; every great-lake outlet flows year-round.
  - Annual flows, deficits and Köppen are unchanged by design.
  - Three century-scale LP lakes did not reach periodicity in 400 years (rescaled; declared).
- **The finding:** rivers that no lake feeds stay far flashier than Earth's (ET's largest river 621–184,654 m³/s),
  because L8 has no channel travel time and thin baseflow. This is a tuning-pass item.
""", 1)
t = t.replace("| **D** | level-pool lake storage routing in L8 | *see §3.6* | unchanged (L8-only) | unchanged (annual) | Earth anchor Ladoga–Neva |",
              "| **D** | level-pool lake storage routing in L8 | 10 (unchanged) | unchanged (L8-only) | 0.504 (annual unchanged) | Carrand 0–349k → 144.5–152.8k m³/s; Earth anchor Ladoga–Neva |", 1)
cr.write_text(t, encoding="utf-8")
print("recorded")
