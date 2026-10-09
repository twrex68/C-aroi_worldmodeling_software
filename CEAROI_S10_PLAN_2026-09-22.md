# Cëaroi — S10 plan: repair, verify, then solve

**Drafted 2026-09-22 (start of S10). Derived from
`CEAROI_S10_HANDOFF_2026-09-22.md` §2/§3, the Codex audit
`ChatGPT/CEAROI_S9_L3_L9_READINESS_AUDIT_2026-09-22.md` (15 findings, 11 P1),
and rulings R43–R51.**

Status of this document: **gates answered — R52. Steps 0–5 are AUTHORIZED
and in progress.** Gate A (release of the R47 ocean-solve hold) still stands
before step 6.

---

## §0 — Author gates — ALL THREE ANSWERED (R52)

| gate | question | ruling |
|---|---|---|
| **G1** | Scope of the R47 hold. | **R52-2: the hold covers the OCEAN SOLVE ONLY.** Steps 0–5 may run now. **Gate A stands** before any ocean run. |
| **G2** | ADQ-39 — the mass/radius licence call. | **R52-1: option (a), licence ACCEPTED**, with an authored cause — a planet-wide depletion of elements heavier than silicon. Quantified: it closes **37.8%** of the gap; **+11.6% residual licence** remains even at zero core; canon's radius implies **CMF = −0.592**, so no rocky solution exists at any composition. **M, R and g stand exactly as written; the map scale is safe.** |
| **G3** | ADQ-38 — the canon validity audit's three proposals. | **R52-3** mark `canon_final/03` at the file head, survivors listed, forty numbers left alone. **R52-4** re-derive `02`'s hypsometry now, **with a standing rider that the figures are provisional pending the full climate pass and sign-off** — the ice cap especially. **R52-5** one acceptance table at the end, **plus an early §2b habitability read after step 6** so the ridge decision is not the first word on the ocean result. |

Also open and closable in one line whenever convenient, not blocking:
**ADQ-31** (W-ISL-03/04 one island or two), **ADQ-32** (does ARC-02 take the
name Sana Ger), **ADQ-33** (the §2c arid-drift flag — already deferred to the
L6/L7 gate, step 9), **ADQ-26** (PASS-NORTH — deferred to the sea/climate
runs, step 6), and **D3** — *which radius is authoritative*, canon's
**10,512 km** or the build's **`RADIUS_KM = 10509.0`**? A 0.03% difference
that has been open since the stage-A reconciliation; every distance in the
build uses the latter. One line closes it (R52-6b).

---

## §1 — Sequence

Dependency-ordered. The audit's warning governs throughout: **do not change
multiple levers at once and attribute the outcome to one of them.**

### Step 0 — Configuration-only work. No map, no hold, no risk.

Everything here is *configuration-derived* under §3b and therefore survives
the redraw untouched.

| id | work | output |
|---|---|---|
| **D05** | Re-derive the midnight-sun and polar-night band starts at 24° obliquity. The canon figures (67.9° / 70.1°) are 21°-derived; at 24° the polar circle moves to 66° and **both bands grow**. Flagged in canon, never rescaled. | new band table + canon-edit proposal |
| **D12** | Update `reference/CEAROI_PLANETARY_REFERENCE.md` to R51 (620 Ed, 1.526 AU, 24°, sidereal day 27.947 Eh) and replace the "internally consistent three ways" claim with the ADQ-39 finding — those checks are arithmetic, not physical. | edited reference + provenance note |
| **F15** | Reconcile `CEAROI_CURRENT_STATE_MANIFEST.md` — it carries contradictory "current" states. One pointer per artifact class, per R14-5. | repaired manifest |
| **D11** | Backfill **derivations 28+** for S9's bathymetry v5, winds v2 and the L4 re-point. Master prompt §3 requires them and they do not exist. | `derivations/28…` |
| **R52-3** | Mark `canon_final/03` **at the file head** as provisionally invalid, listing the four survivors (Hadley terminus 20.8–21.3°, westerly max 42.5°, circumpolar closure above +55°, R_CHAN = 0). Forty individual numbers left alone — step 9 replaces them. | header block |
| **R52-4** | Re-derive `canon_final/02` hypsometry — land mean/median, band fractions, mountain-belt and dissected-upland areas, passes/valleys, lakes, ice cap — from `world_stitch_20260921_v1`. **Every figure carries the standing rider: provisional pending the full climate pass and sign-off.** The ice cap in particular cannot be final before the climate run. | new-vs-old table, held for acceptance |
| **R52-6a** | Correct the two stale rows in `CEAROI_CANON_VALIDITY_AUDIT_2026-09-22.md` §1 — tilt 21° → **24°**, year 616.5 → **620.0 Ed** (R51 landed after the audit was written). | corrected audit |
| **R52-6b / D3** | Pin the radius: canon 10,512 km vs the build's `RADIUS_KM = 10509.0`. Put the question to the author with the reference edit. | one-line author call |

### Step 1 — Bed v6: F03 + F10a, one generation, then re-gate.

The handoff is explicit that these two go together.

1. **Fix the trench far field (F03).** Replace
   `np.maximum(depth, abyssal_m + add)` at `c1_bathymetry_stageb_v5.py:311`
   and `:345` with a compact-support operator that **returns continuously to
   the local pre-existing bed** outside an explicit influence radius.
2. **Prove far-field identity BEFORE re-tuning.** Run the *old* trench spec
   through the *new* operator and assert cell-for-cell equality outside the
   influence radius — in particular that a 100 m shelf 600 km from an axis is
   still 100 m. Only then touch the abyssal mean. Re-tuning first would hide
   the bug inside a recalibration.
3. **Move the deep (R47-4 / R50-2).** The −11,500 m deep leaves Kethara west
   and goes to the **Karas Guran west margin, −12° to −35°** — the
   subtropical, upwelling-favourable, already-dry section. It does **not**
   run onto −40° to −60°, where the westerlies are onshore and the coast must
   stay wet. **B7 Boreal stays spared** — the northern sill is a designed
   habitability feature (R45).
4. **Re-run `c1_bathymetry_gates_v2.py`.** Replace any unconditional gate
   (F04: "nine numerical gates green" overstated what was tested).
5. **§3b compare.** Ocean mean depth against canon's **3,834 m** and deepest
   trench against **−12,000 m** (both written into canon by R43). Tabulate
   old/new/delta; ask for acceptance.
6. **Appearance plate** for the **gate-10** sign-off. A numerical pass is not
   an appearance pass (§4 reflex 5).

**Carried, not fixed here:** **D13**, the longitude seam in the bathymetry
noise (mean jump 358 m) — the known OP-NOISE wrap debt.

### Step 2 — F01-verify: the fixture suite.

The v2 wet-ring island repair is **reasoned, not proven**. Build synthetic
fixtures and compare assembled operators on known geometry:

- rectangular island under uniform stress;
- the same under latitude-varying stress;
- contour orientation (the sign of the circulation integral);
- the periodic seam at 0°/360°;
- **and, per the audit's own recommendation 3:** constant-depth basin, the
  poles, a controlled ridge/sill, a constrained strait.

Verify mass and heat budgets, residuals, the expected response, and mesh
sensitivity. This is the step that decides whether the existing ocean method
needs a bounded extension — it is cheap and it is what makes step 6
believable.

### Step 3 — F02: passage contracts as first-class solver inputs.

v2 *loads* the authored Minith throat; the operator does not *apply* it.
Make edge widths, sill depths, water-body IDs and exchange explicit solver
inputs, and **test at every consuming resolution** — a throat 60 km wide
does not survive naive resampling to a 481×1024 grid. Covers Minith, the
Jenti western connection, and PASS-NORTH when ADQ-26 closes.

### Step 4 — F08 + D01: one versioned input graph.

Schemas, units, coordinate frames, phase times, water-body IDs, producer
hashes. **Reject stale inputs rather than falling back** — today
`l4_thermocline_v20` silently defaults to `l4_ocean_v13.npz`. Point the L4
port at **`l5_winds_20260922_v2/`** (**D01**); v1 was built at 21° obliquity.

### Step 5 — F10b/D03 + D04: the adapters.

- **Physics mask (D03).** The resampled mask reads **31.52% land** against
  the accepted **28.9%**; thermal capacity and evaporation currently see the
  former. Build it **fraction-aware**. **Do not erode coastlines to hit a
  percentage.** Give lakes a freshwater identity — the world NPZ has none,
  and L6/L8 need it.
- **Polar (D04).** The full-land south cap at 500 m is ~32,674 km² larger
  than the polar report's own off-grid estimate and throws away the real
  polar elevation and coast pattern. Use approved native Polnaria.

### ▸ GATE A — request release of the R47 hold.

Presented as one package: bed v6 accepted, fixtures green, contracts applied
and tested, input graph live, adapters built. **The hold is the author's to
release; the audit does not release it and neither does this plan.**

### Step 6 — (a) friction sensitivity. R51-4's first step.

Run the repaired port on winds v2. Cheap; bounds the magnitude of barotropic
steering before anything is concluded from it. Reports the change in northern
heat delivery to the Sironia/Maris coasts — the standing R47-3 test.

**Expect the old benchmark not to reproduce** (ACC 210 Sv, gyres 102/68/137):
those were solved with Polnaria at 14.81 M sq mi against today's 4.33.

### Step 7 — F07 + F09/D02: strip the calibration, port the thermal chain.

**F07 first, and alone.** `ebm_v20.py:90` fits albedo and A to
**0.31506 / 14.20 °C**; `l6_precip_v23.py:280` does
`alpha = 980.6/land_mean; P_ann *= alpha` — **the whole precipitation field is
rescaled to old canon on every run**. Re-pointing without removing these
would reproduce old canon on the new map *and look like a result.* Remove, or
declare openly as scenario constraints; **report pre/post values either way.**

Then **2-D seasonal winds (F09/D02)**: port `l5_winds_v20`'s spatial
construction and integrate stress over phases as the **mean of |u|·u, not the
stress at the mean wind.** Note the legacy 2-D field is **annual-only** — it
supplies structure, not seasonal reversal.

Then port `l4_thermocline_v20`, `l4_advect_relax_v20`, `sst_overturning_v20`,
`sea_temperature_v20`, `q_ocean_v20`, `ebm_2d_v20`.

### Step 8 — (c) the thermal decision path, then the matched ridge experiment.

**D08.** No-ridge versus the coarse Jenti–Sironia candidate (~340°E→20°E,
+10° to +50°N), **same forcing, same calibration, same stopping rule.**
Measure regional heat delivery in PW, SST, seasonal air T and P. Per R51-4:
**(b)**, the depth-aware f/H steering extension, is built **only if (a) or
(c) shows the barotropic steering is load-bearing.** The ridge moves if it
deflects warmth away from those coasts — the author's caveat is standing.

### Step 9 — F11/D06: calendar basis, then L6/L7.

Model on **16 phases of 38.75 Ed**; classify Köppen on **twenty 30-Earth-day
windows plus a weighted 20-Ed remainder** (R51-2) — a 38.75-day phase is 29%
longer than the Earth month Köppen thresholds assume. Store actual phase
times and duration weights. **Report BW separately from all B**: the 0.5–3%
goal is true desert, not steppe. **This is where ADQ-33, the arid-drift flag,
is decided** — with numbers rather than with the redraw's area shares.

### Step 10 — F12 + F13: hydrology and hazards.

**F12.** The legacy runoff `clip(1 − φ/(1+φ)^1.2, 0, 0.7)` is mathematically
wrong — it *rises* in the dry limit (0.437 → 0.607 → 0.700 at φ = 10/100/1000).
Use correct Fu: **`Q/P = (1+φ^ω)^(1/ω) − φ`**. Blanket depression filling
would erase the protected closed basins; the unexplained 0.8 loss factor goes
or gets justified. Preserve the authored channels and the Riftlands exception.

**F13.** L9 storms and comfort diagnostics as a **labelled hazard
climatology**, keeping supported seasonal propensity distinct from unmodelled
event frequency.

### Step 11 — F14/D07: the delivery pipeline.

The **tiled pyramid at 259.4 px/deg** (93,368 × 43,766 equivalent, ~707 m/px)
plus the **32,768 × 15,360 (~2 km/px) intermediate** for flat overlays and the
globe (R51-5). Native sheets stay the detail source; **physics stays coarse
and is downscaled.** No `downscale.py`, `query_location_v3.py` or globe app
exists, and the old renderer re-carves terrain — it cannot be revived as-is.
Flat maps, sheets, globe and query must answer identically from identical
sources.

### Step 12 — the remaining marine and naming debt.

**D09** marine stages C–G (connected relief, events/burial, materials,
reconciliation, delivery) — only stage B is built. **D10** the Titha regional
build at a **0.5–2 km tier**: 500 m plateau, single broad shield, cliffed
south tip, jungle plains N/W, black sand, NW fringing reef — it is ~15 world
cells across and cannot be built on the world grid. **D14** gazetteer rounds
3+ — 416 islands unnamed, 28 plates already out.

---

## §2 — Standing obligations at every step

1. **§2b habitability read-out** — every layer that changes the world ends
   with what it would be like to live there, naming which outcomes trace to a
   movable drawing decision while changing it is still cheap.
2. **§2c drift handling** — habitable drift: inform and keep going. Arid or
   inhospitable drift: **flag with a mechanistic diagnosis and a proposed fix,
   and wait.** Never accept quietly.
3. **§3a search before building** — S9 rebuilt L4/L5 while a solved chain sat
   in `modeling/cearoi_model/scripts/`. Read
   `modeling/cearoi_model/VERSION_LOG.md` before re-running any of it.
4. **§3b audit and ask at every completion** — a completed layer that has not
   been compared against canon is not complete.
5. **§3c check `CEAROI_SOURCE_LIST.md` before asserting physics** — a
   deviation from an Earth value is a finding only when the **scaling** is
   violated, not when the value differs.
6. **Verify an audit at source before adopting it — and before dismissing
   it.** Every Codex P1 claim checked in S9 reproduced; F03 reproduced again
   at the head of this session.
7. **Preserve superseded generations and the defect that retired them.**
8. **Never fit a constant to canon silently.** Present the range and wait.
9. **Derivation per generation** — D11 exists because this was skipped.

---

## §3 — What this plan does not do

- It does not release the R47 hold.
- It does not edit canon. Canon-edit proposals are prepared and held (§3b).
- It does not change the approved R40 terrain, the heights, or the stitch.
- It does not decide the ridge, the third trench, or ADQ-33. Those are
  decided by the experiments in steps 8 and 9, and by the author.
