# Cëaroi — S9 handoff: synthesis of the integrator build and the Codex audit

**Written 2026-09-22. Supersedes `CEAROI_S9_HANDOFF_2026-09-21.md` for
forward work.** Read with `CEAROI_CURRENT_STATE_MANIFEST.md` (pointer rows
corrected today) and `CEAROI_S9_SESSION_RECORD_2026-09-22.md`.

---

## 0. The one-paragraph version

The Codex audit `ChatGPT/CEAROI_S9_L3_L9_READINESS_AUDIT_2026-09-22.md`
reviewed this session's bathymetry, winds, ocean port and proposed sequence.
**Its P1 findings are largely right, and I reproduced every concrete claim I
checked at source before adopting any of it.** The bed's authored constraints
(mean 3,834.0 m, deepest −12,000 m, land mask matching the stitch) are
independently confirmed; what fails is the *machinery around them* — an
island-drag bug in the port, a trench operator that destroys distant
shelves, gates that declared rather than measured, a face contract nothing
consumes, and a legacy chain that would silently restore old-map canon
values. **Three repairs are already applied. The rest is a fix queue, and
five items need the author rather than the integrator.**

---

## 1. Verification — what reproduced at source

The standing lesson is *verify audits and counterexamples at source before
adopting*. Done:

| finding | claim | my reproduction | verdict |
|---|---|---|---|
| **F01** | island loop evaluates drag on the LAND cell; ~32× too large | 29,382 shoreline faces; median ratio **33.88**, p90 39.92, **max 55.25** (audit: 32.37 / 40.36 / 55.25) | **CONFIRMED** |
| **F03** | trench tail replaces distant shelf with 4,250 m | a 100 m shelf 600 km from the axis → **4,250.000629 m**; at 1,000 km still 4,250 | **CONFIRMED** |
| **F04** | gates 3/5/6/7/9 are hardcoded `pass: True` | all five confirmed by source scan | **CONFIRMED** |
| **F07** | legacy chain bakes in old canon targets | `ebm_v20.py:90` `ALB_CANON, T_CANON = 0.31506, 14.20`, fitted; `l6_precip_v23.py:280` `alpha = 980.6/land_mean; P_ann *= alpha` | **CONFIRMED — the precipitation field is rescaled to old canon every run** |
| **F08** | schema mismatch | `l4_thermocline_v20.py:72` defaults to `l4_ocean_v13.npz`, reads key `psi_full`; my port wrote `psi` | **CONFIRMED** |
| **F10** | bed v5 predates R47 | bed v5 axes are B3/B10/B5/B7 — the −11,500 m still at Kethara west, not Karas Guran | **CONFIRMED** |
| **F15** | manifest pointer contradicts itself | header read "v13" / S8 / S6 long after R40 approved v14 | **CONFIRMED — fixed today** |
| **F02** | face contract not consumed | the port read bed + winds only | **CONFIRMED** |

**The audit is credible.** It also correctly credits what stands: the R40
terrain, the freezes and contracts, and the bed's realized authored
constraints.

---

## 2. Already incorporated (done this session)

| fix | what changed |
|---|---|
| **F01, F02, F08** → `c1_l4_ocean_repointed_v2.py` | island drag now evaluated on the **wet ring** with the v20 tangential contour stress (both components); Minith face contract **loaded and reported** (loading ≠ applying — stated, not papered over); output writes **both `psi` and `psi_full`** plus an explicit schema so a stale default cannot be picked up silently. Still held unrun per R47. |
| **F04** → `c1_bathymetry_gates_v2.py` | the hardcoded booleans are gone. Gates now report **pass / deferred / not_applicable / pending**: 5 measured pass, 3 deferred (passages, reference character, consequences), 1 not applicable (sediment — stage D unrun), 1 pending (appearance). "Nine gates green" was an overstatement and the report now says so. |
| **F15** → manifest | the three pointer rows corrected to the **selected** generations (LP v15 / ET v14-v2 / nine v14, all R40-approved), the S9 record as handoff, and the rev-2 proposal as governing plan — each annotated with why it was wrong. |

---

## 3. The fix queue — synthesized, in order

**Nothing below should run before the author releases the R47 hold.**

### Tier 1 — correctness, blocks any climate interpretation

1. **Bed v6** — two changes in one generation:
   - **F03**: replace `maximum(depth, 4250 + add)` with an explicit
     influence radius and a profile that returns **continuously to the
     pre-existing local bed**. Verify the far-field identity (a 100 m shelf
     600 km away must stay 100 m), cross-sections and footprint *before*
     re-tuning the global mean.
   - **F10/R47-4**: move the −11,500 m deep from Kethara west to the
     **Karas Guran west margin, −12° to −35°**. Keep B7 Boreal spared.
   - Re-run gates v2; expect the mean to move and need re-tuning.
2. **Island-rule fixture suite** (audit F01 tail) — rectangular island,
   uniform and latitude-varying stress, contour orientation, periodic seam.
   Compare assembled operators on synthetic geometry *before* attributing
   any transport change to the new map. My v2 repair is reasoned, not yet
   proven.
3. **Passage contracts as first-class solver inputs** (F02) — edge widths,
   sill depths, water-body IDs, exchange. Test Minith at every consuming
   resolution with conservation across contracted faces.
4. **Input schema and provenance across the chain** (F08) — one versioned
   graph, explicit units/coordinates/hashes, and **reject stale inputs
   rather than falling back**. The v13 default in `l4_thermocline_v20` is
   exactly the failure mode.

### Tier 2 — before any climate number is quoted

5. **Strip the old-map calibration from the legacy chain** (F07). This is
   the most consequential finding for ADQ-36. `ebm_v20` fits albedo and A to
   **0.31506 / 14.20 °C**; `l6_precip` multiplies the whole precipitation
   field by **980.6 / modeled_land_mean**. Re-pointing the chain *without
   removing these* would reproduce old canon on the new map and look like a
   result. Remove them, or disclose them as deliberate scenario constraints
   — and report pre/post-calibration values either way.
6. **Correct the prior-work survey's "constants travel" claim** (F08).
   `thermo_constants` *derives* h₀ from wind pumping, basin length and
   stratification, and g′ from temperature-dependent density. **The methods
   travel; 318 m and the old g′ profile do not.** My survey said they
   travelled — that was wrong and is corrected here.
7. **2-D seasonal winds** (F09) — the largest known debt. Integrate stress
   over phases (mean of |u|u, not stress at mean wind). Note the ported 2-D
   L5 gives spatial structure but **not** seasonal reversal.
8. **Physics mask adapter** (F10) — the resampled mask is **31.52% land**
   against the accepted **28.9%** reporting figure. Thermal capacity and
   evaporation currently see the former. Build a fraction-aware adapter;
   do **not** erode coastlines to hit a percentage. Also: lakes have no
   freshwater identity in the world NPZ, which L6/L8 need.
9. **Polar adapter** (F10) — my full-land south cap at 500 m is cruder than
   I represented: it is ~32,674 km² larger than the polar report's own
   off-grid land estimate and discards the real polar elevation/coast
   pattern. Use approved native Polnaria.

### Tier 3 — layer completion

10. **L8 runoff** (F12) — the legacy Budyko–Fu implementation is wrong:
    `clip(1 − φ/(1+φ)^1.2, 0, 0.7)` **rises** in the dry limit (0.437 →
    0.607 → 0.700 for φ = 10, 100, 1000). Correct form
    `Q/P = (1+φ^ω)^(1/ω) − φ`. Also: blanket depression filling would erase
    protected closed basins.
11. **L9 storms and comfort diagnostics** (F13) — currently absent.
12. **Downscaler / query / globe** (F14) — not implemented; the old renderer
    re-carves terrain and cannot be revived as the R40-approved renderer.
13. **Derivations** — the numbered sequence stops at 27. S9's bathymetry,
    winds and ocean work needs derivations 28+.

---

## 4. What I need you to decide

These are where I am **not confident my method beats your goals**, so I am
asking rather than choosing.

| # | question |
|---|---|
| **Q1 — constants** | The audit records that you confirmed **620 Earth days and provisional 24° obliquity**. Canon carries **616.5 Ed and 21°**, and my L5 winds were built on 21°. Which is authoritative? If 620/24°, the canon block, the source list, the validity audit and L5 all need correcting together — and my "Hadley terminus confirmed" result shifts slightly. I have **not** adopted 620/24° silently. |
| **Q2 — the ridge test (F05)** | My plan was "run L4, see if the ridge warms Sironia/Maris". The audit is right that the barotropic operator has **no f/H topographic steering** — it has local drag and planetary β only — so it cannot test the isobath mechanism the ridge is supposed to act through. Options: **(a)** limit the experiment honestly to *friction sensitivity* and say so; **(b)** build a depth-aware extension first (real work, delays everything); **(c)** defer ridge siting until the thermal chain runs. I lean (a) then (c) — but this is your call on effort vs rigour. |
| **Q3 — the trench rationale (F06)** | You chose the Karas Guran subtropical placement partly on my reasoning that *a trench can only dry a coast*. I verified the shelf–upwelling mechanism against the literature and it is real — **but the audit is right that I over-applied it**: upwelling depends on wind *relative to shoreline orientation*, and my wind is zonal-only, so I cannot actually diagnose alongshore stress there; and the 11.5 km trench floor is not the source of upwelled water. **Your placement stands unless you say otherwise — but you should know the rationale I gave was weaker than I presented it.** Keep it as an authored candidate, or revisit? |
| **Q4 — calendar convention (F11)** | The build plan requires **16 seasonal phases**; legacy L6/L7 use 12 phases then 21 samples labelled "30-day months" that sum to **630 days (1.61% over)**. The v3 constants doc says 30 **local** days; the build instructions say 30 **Earth** days. Which convention governs, and do you want the 16-phase axis enforced now or at L6? |
| **Q5 — delivery scope (F14)** | The architecture calls for an **8192×3848 detailed world** plus a coarse physics plane and a shared downscaler/query/globe. The current stitch is **1024×481** and none of the downscaler/query/globe exists. Is building that pipeline in scope for the next stretch, or does climate come first? |

---

## 5. Where the audit and I differ, and why it matters little

- **On the trench rationale (F06)** the audit calls my reasoning "mistaken
  generalization". I would put it as *correct mechanism, overstated
  application*: narrow/steep shelves genuinely do intensify upwelling
  (verified against the shelf-slope literature), but that does not license
  a categorical claim about a specific coast under a zonal-only wind. The
  practical consequence is the same — it becomes a hypothesis to test, not
  a rationale to rule on. **Q3 asks you anyway, because you ruled partly on
  my framing.**
- **On "nine gates green"** I have no defence; the audit is simply right and
  the gates now say so.
- The audit's recommended sequence and mine converge: **repair, prove on
  fixtures, then run.** I had the repair step implicit; it should have been
  explicit.

---

## 6. State after today

| layer | state |
|---|---|
| L1/L2 geography | stitched, frozen, stage A closed (R43–R45) |
| L3 topography | v14/v15, R40 approved — **manifest pointer now says so** |
| L3 bathymetry | bed v5 realized to its authored constraints; **needs bed v6 for F03 + R47-4** |
| L4 ocean | port **repaired (F01/F02/F08), still held unrun** |
| L5 winds | v1 built; 2-D and seasonal structure absent (F09) |
| L6–L9 | none valid on the new map |
| Canon | `01` valid · `02` mixed · `03` invalidated (R47) · R_CHAN corrected |
| Gates | honest states, not a green count |

**Open author items:** Q1–Q5 above, plus ADQ-31/32/33/36/38/39 and gate 10
(bathymetry appearance).
