# Consulting proposal: the portable world model, finite cell areas, and the path to a real terrain-and-water product

**Status (2026-10-10):** the author ACCEPTED A1–A5 and A7, CLOSED A6, and noted A8 as understood. See [2026-10-10_author_decisions_on_proposal.md](2026-10-10_author_decisions_on_proposal.md).

**Claude (advisory), 10 October 2026.** This is a draft for the author and for the maintainer, Codex. It is advice only: no project file, ruling, or code was changed. Every check was read-only and ran from my scratchpad. The scripts and results are in [`2026-10-10_checks/`](2026-10-10_checks/).

**Scope (agreed with the author):**
- The finite-cell-area milestone ([HANDOFF_FINITE_CELL_AREAS.md](../ChatGPT/world_model/HANDOFF_FINITE_CELL_AREAS.md), [FINITE_CELL_AREAS.md](../ChatGPT/world_model/FINITE_CELL_AREAS.md)) in depth.
- The wider `ChatGPT/world_model/` effort.
- How that effort fits the production terrain and water pipeline.

**Precision target (the author's answer):** *physically plausible*, meaning defensible to a scientifically aware reader. An area error of about 0.1–1% is acceptable if it is known and documented.

**Grounding rule:** each finding rests on one of two things:
- a check that can be repeated (script and result named), or
- an authoritative third-party source: a government lab, a university, or a peer-reviewed paper (listed at the end).

Where a source was confirmed only through secondary citation, I say so.

---

## Part A: Decision summary for the author

| # | Finding (short) | Evidence | Decision I recommend |
|---|---|---|---|
| A1 | The new area code is **mathematically correct**. | My checks agree with an independent closed form; its 17 tests pass. | Accept it, but as a **test reference**, not as the production path. |
| A2 | Production **already had accurate cell areas**. The old formula agrees with the new code to **≤ 3 parts in a billion** on all ten native sheets, and Polnaria's is about 4 × 10⁻¹⁰. | Check C2 | No terrain or climate result needs re-running because of cell areas. |
| A3 | The real uncertainty in "how big is this land or lake" is **the coastline, not the formula**. The ±½-cell coastline placement is worth **0.09–0.27%** per sheet, and the 2026-09-21 stitch's coastline dilation was **≈9.5%** of world land (R43). | Check C4; R43 | Adopt a written **uncertainty budget** (Part C, item 1) and spend precision effort where the budget says it matters. |
| A4 | Lake and water budgets are dominated by **climate forcing**. Evaporation alone is uncertain by about 10–15% even with the best Earth methods. | USGS (Winter 1981; Healy et al. 2007) | Lake numbers carry stated ranges; no 12-digit areas. |
| A5 | The new area code is **about 75,000× slower** than a plain array formula: about 4 h vs 0.2 s for 44.7 M cells. It is also capped at 16,384 cells per call. | Check C1 | Codex uses the fast closed form for whole sheets (Part B, W1). The planned streaming/caching work for areas becomes unnecessary. |
| A6 | The open **Kethara pole-crossing cell is ocean**, and no land cell on any native sheet crosses a pole. | Check C3 | Close that open item. |
| A7 | **No production code uses the world model yet**, and the inherited medium runner still selects stale producers (C23/D41/seam6/glacial5, verified). | Checks C5, C6 | Before any new component, prove **one real lake catchment end to end** (Part B, W4). |
| A8 | The PC's microcode is **0x133**, which is at or past Intel's final Vmin-shift fix (0x12F). Intel states microcode does not repair a part that has already degraded. | Check C7; Intel | If crashes continue on this microcode, pursue **hardware replacement** under Intel's extended warranty (through Dell, as the OEM). Keep the bounded-job workaround until then. |

**What this changes in practice.** The world-model work is careful and correct, but its effort has gone into precision that doesn't change any map, lake, or novel-facing number. What would change them is wiring the work to real terrain and water: one catchment first, then all eleven sheets.

---

## Part B: Work items for the maintainer (each with a pass/fail test)

### W1. Fast production cell areas, with the interval code as reference

The degree-affine footprint integral in FINITE_CELL_AREAS.md is exact. It can be evaluated over a whole array in float64:

```text
A = R² |det J| (π/180)² · cos φc · sinc(a/2) · sinc(b/2)
```

Here `a` and `b` are the per-column and per-row latitude increments in radians. Near a pole, evaluate cos φc as θ·sinc θ, as the project already does.

- **Evidence that this suffices.** Check C1 found that this formula agrees with the interval API to 6.8 × 10⁻¹⁴ relative on Cëaroi's radius, at 4.4 ns/cell vs 0.33 ms/cell. The project's existing midpoint method (`cearoi_native_geom_v1.NativeTransform.cell_area_km2`) has a provable relative error of exactly 1 − sinc(a/2)·sinc(b/2), which is ≤ 2.2 × 10⁻⁹ on every native sheet (Check C3, the `midpoint_area_rel_error` column).
- **Acceptance tests.**
  1. On ≥ 24 random cells per sheet, all 11 sheets, the vectorized result lies inside the interval API's enclosure, or within 10⁻¹² relative of it.
  2. Whole-sphere and cap closure is within 10⁻¹² relative, using the existing test geometry.
  3. One full native sheet (8,192 × 8,156) is computed in under 5 s within the 256 MiB policy.
- **Keep** `cell_area.py` unchanged as the oracle and the test reference. **Retire** the 16,384-cell cap from production usage.
- **Remove from the backlog** "streaming aggregation / caching for areas" (handoff next-work item 1). A per-row (or per-affine-row) vector covers it.

### W2. Masks: weight areas by land fraction, and preserve area when resampling

Check C4 measured shoreline cells at 0.18–0.55% of each sheet's land area. R43 already recorded the counter-case: the world stitch's coastline dilation produced 13.48 M sq mi, 89.3% of the +10.7% land-fraction gap.

- **Method.** Sum fine-cell areas into coarse cells; this is conservative "area-weighted" regridding. Do not upsample masks with nearest-neighbour or dilation.
- **Acceptance tests.**
  1. For each sheet, the land area summed on the native grid equals the land area summed after resampling to `map32k` and `physics65`, within ±0.5%. That is twice the largest measured ±½-cell coastline term, and twenty times smaller than the R43 artifact.
  2. Report the ±½-cell shoreline band as the area uncertainty of every land or lake total.

### W3. Lake and water budgets carry stated ranges, plus plausibility checks against Earth science

1. **Forcing ranges.** Propagate P, E and runoff as low/central/high, starting with ±15% on evaporation and ±10% on precipitation. These are illustrative defaults drawn from the measurement-uncertainty discussion in Healy et al. (2007) and the range commonly cited from Winter (1981); confirm against the primary text. Report lake areas and levels as ranges.
2. **Closed-lake equilibrium check.** At steady state, lake area × (E − P over the lake) equals runoff from the rest of the basin, plus or minus a stated seepage. This is the relationship analysed by Mason et al. (1994). They also report closed-lake equilibrium response times of **1.5–350 years**, against days to 2 years for open lakes. This supports Codex's choice in `lake_storage.py` to **solve the periodic state directly** (bracketed) instead of spinning up year by year. Keep it.
   - **Test:** for each terminal lake in the pilot, the equilibrium area from `lake_area.py` matches the single-band closed form within its own enclosure, and the implied response time is reported.
3. **Authored-atlas lake beds (the cheap alternative in LAKE_ACCOUNTING.md).** Estimate mean depth from the slope of the surrounding terrain, as HydroLAKES does: Messager et al. (2016) estimated the volume of 1.4 million lakes with a geostatistical model based on surrounding topography. This yields a labelled, defensible bed without a physical bed solve.
   - **Test:** depth and volume for each pilot lake fall within the HydroLAKES-style model's stated uncertainty for lakes of that area class. Label the beds "illustrative (topography-predicted)".

### W4. One real catchment end to end before more components

Today, no file in `v3_new_world/` imports `world_model` (Check C5). The 147 tests are component and contract tests.

- **Pilot.** One real lake catchment, preferably a closed basin already under a ruling: the ET R75-3 exception or a Kethara lake from R143. Run it through:
  1. exact current terrain (F80 candidate, labelled as a candidate);
  2. partition and land fraction (W2);
  3. W1 areas;
  4. receiver routing (the existing `receiver_cycles` check);
  5. forcing with ranges (W3);
  6. the lake equilibrium (W3);
  7. one plate for the author.
- **Acceptance tests.**
  - The water balance closes within the propagated forcing range.
  - The catchment area equals the sum of contributing cell areas exactly, as a check on integer cell membership.
  - The route graph is acyclic.
  - The lake area is plausible by Mason's balance.
  - A second run from a clean checkout reproduces the result bit for bit.
- **Hold point.** Add no new component operators until this pilot passes. It is the shortest route to the Stage 3 exit and to the author's 5 × 5 km / 2 × 2 km window goal.

### W5. Repair the runner before it is used

Check C6 found that `c1_s12_medium_chain_v3.py` names `l3_uplift_field_v23`, `l3_mountain_lem_v41`, `l3_seam_grade_v6` and `l3_glacial_v5`. The installed set is v25/v43/v7/v10.

- **Test:** a dry-run mode lists the producer versions it would launch and fails if any differs from the S13 handoff's installed set. Completion requires the new `completion.py` record, not an existing directory (R01/R02).

### W6. Keep the evidence load proportionate

The world model has about 75 Python modules against about 1,000 evidence files. Of the 117 MB, `host_debugger/` accounts for 107 MB of symbols and dumps.

- **Suggested policy:** one test-run record per commit, plus delivery receipts only where a receipt checks something the tests don't. Keep debugger symbols out of the repository and record a path and hash instead.
- **Test:** `git count-objects` growth per commit stays bounded (for example, under 5 MB) unless the commit message justifies it.

### W7. Close the documented area caveats

Record in FINITE_CELL_AREAS.md:
- The Kethara (0, 8155) refusal is **ocean**: `land_final` is False in `partition_20260924_v17b_kethara`, the whole top row has no land, and the 50 × 50 corner block has no land.
- No land cell on any of the ten native sheets has a footprint beyond ±90°.

Separately, record that **Kal Torith has 43,284 land cells whose footprints extend beyond the 84.375° world frame**. This matters for any stitch onto the truncated frame, and it is consistent with the standing note that ±84.375° is an export artifact and new grids must span ±90°.

### W8. Host: follow the vendor path (for the author; outside the code)

- **Intel's account.** Intel traced the 13th/14th-gen "Vmin shift" instability to a clock-tree circuit that ages under elevated voltage and temperature. The final microcode mitigations are 0x12B, and 0x12F as a supplement. Intel recommends Intel Default Settings and BIOS with 0x12F or later, and says microcode cannot reverse damage already done. Intel extended the warranty on affected boxed processors to five years.
- **This machine.** It reports microcode **0x133** (BIOS 2.25.0, 6 Jul 2026), so the mitigation is in place.
- **Interpretation.** Python crashes continuing on this microcode fit an already-degraded part, but they don't prove it. The 2026-10-09 terrain audit's memtest, XMP-off and reseat steps remain good discriminators.
- **Test before replacement:** the crash rate (WER Python events per day) under Intel Default Settings with XMP off, measured over 7 days.

---

## Part C: Cross-cutting recommendations

1. **Write a one-page uncertainty budget** (`PRECISION_POLICY.md`). Rank each term per quantity, using the measured values below. A term more than 100× smaller than the largest gets no further engineering.

| Term | Typical size | Source |
|---|---|---|
| Cell-area formula, existing midpoint method | ≤ 3 × 10⁻⁹ | C2, C3 |
| Cell-area formula, interval operator | ≤ 10⁻¹² | Project receipts |
| Coastline ±½ native cell | 0.1–0.3% of land area | C4 |
| Resampling or stitch coastline handling | up to ≈ 9.5% (R43 artifact) | R43 |
| Climate forcing (P, E) | ≈ 10–15% or more | Winter 1981; Healy 2007 |
| Registration of the hand-drawn sheets | sheet-specific, often km-scale | Project registration records |

2. **Keep what is good.** Several of Codex's choices are well grounded:
   - typed contracts;
   - refusal instead of silent clipping;
   - area-weighted accumulation (production L8 v16 already weights runoff by true cell area, `c1_l8_route_sheet_v16.py:560–614`);
   - the periodic lake solve;
   - immutable failed evidence;
   - a serial bounded host policy while the hardware is suspect.

   The recommendation is to **redirect effort, not to undo work**.
3. **Measure progress by the product.** Each milestone should end with a number or a plate the author can see on Cëaroi: a lake area, a catchment, a map window.

---

## Appendix 1: Checks run (read-only; scripts in `2026-10-10_checks/`)

| ID | What was checked | Result |
|---|---|---|
| C1 | `bench_area.py`: interval API vs vectorized closed form, 0.01° cells near 62°N, Cëaroi radius 10,512,070 m and the example world | 0.332 ms/cell vs 4.4 ns/cell (≈ 75,800×); max relative difference 6.8 × 10⁻¹⁴ (Cëaroi) and 3.9 × 10⁻¹¹ (2,400 km example world, inside its 10⁻⁵ m² absolute tolerance). Projected for 44,744,704 cells: 4.1 h vs 0.20 s. |
| C2 | `cross_check.py`: production `cearoi_sheet_geom_v2.area_km2` (the L8 v16 path) vs `world_model.finite_cell_area`, 12 random cells per sheet | Worst relative difference per sheet between 1.2 × 10⁻⁹ and 3.0 × 10⁻⁹ on all ten native sheets. |
| C3 | `sheet_checks.py` → `sheet_checks.json`: exact midpoint error per sheet; land cells with footprint beyond ±90° and beyond 84.375°; the Kethara corner | Midpoint error 1.5 × 10⁻¹⁰ to 2.2 × 10⁻⁹. Land beyond ±90°: 0 on every sheet. Land beyond 84.375°: Kal Torith 43,284, others 0. Kethara (0, 8155): ocean. |
| C3b | Polnaria midpoint error at the pole cell, α²/36 with 149 px per degree of colatitude | 3.8 × 10⁻¹⁰ |
| C4 | `coast_share.py`: area-weighted share of land in shoreline cells, partitions v17b | Per sheet 0.18–0.55%; all ten sheets 0.38% of 388.6 M km² (±½ cell gives about ±0.19%). |
| C5 | Search of `v3_new_world/` for `world_model` imports | None (also found by the repository survey). |
| C6 | Producer names in `c1_s12_medium_chain_v3.py` | uplift v23, lem v41, seam v6, glacial v5 (stale, as the handoff states). |
| C7 | Registry: CPU `Update Revision`; BIOS | i9-14900F, microcode 0x133; BIOS 2.25.0 (2026-07-06). |
| C8 | `python -m unittest world_model.tests.test_cell_area` (no bytecode written) | 17 tests, OK, 0.27 s. |

Partitions read were the `partition_20260924_v17b_<slug>` sets. If F80's current candidate partitions differ on a sheet, C3 and C4 should be rerun on them; the scripts take the path as a constant at the top.

## Appendix 2: Sources

- **Intel**, *Intel Core 13th and 14th Gen Desktop Processor Vmin Shift Instability Issue* (support article 000102331): <https://www.intel.com/content/www/us/en/support/articles/000102331/processors.html>
- **Intel Community**, *Intel Core 13th and 14th Gen Desktop Instability Root Cause Update* (Intel's root-cause post): <https://community.intel.com/t5/Blogs/Tech-Innovation/Client/Intel-Core-13th-and-14th-Gen-Desktop-Instability-Root-Cause/post/1633239>
- **Healy, R.W., Winter, T.C., LaBaugh, J.W., Franke, O.L.**, 2007, *Water budgets: Foundations for effective water-resources and environmental management*, U.S. Geological Survey Circular 1308, 90 p., doi:10.3133/cir1308: <https://pubs.usgs.gov/publication/cir1308>
- **Winter, T.C.**, 1981, *Uncertainties in estimating the water balance of lakes*, Water Resources Bulletin 17(1):82–115. *Confirmed through secondary citation, including a USGS report; verify the primary text before relying on the 10–15% figure.* Related USGS work: Neff & Nicholas, *Uncertainty in the Great Lakes water balance*, SIR 2004-5100: <https://pubs.usgs.gov/publication/sir20045100>
- **Mason, I.M., Guzkowska, M.A.J., Rapley, C.G., Street-Perrott, F.A.**, 1994, *The response of lake levels and areas to climatic change*, Climatic Change, doi:10.1007/BF01093590 (the abstract gives the 1.5–350 yr closed-lake and 2.9 day–2 yr open-lake response times; verify volume and pages): <https://link.springer.com/article/10.1007/BF01093590>
- **Messager, M.L., Lehner, B., Grill, G., Nedeva, I., Schmitt, O.**, 2016, *Estimating the volume and age of water stored in global lakes using a geo-statistical approach*, Nature Communications 7:13603, doi:10.1038/ncomms13603 (McGill University; the HydroLAKES database, already listed in the project's source index).
- **Snyder, J.P.**, 1987, *Map Projections: A Working Manual*, U.S. Geological Survey Professional Paper 1395, doi:10.3133/pp1395 (the azimuthal equidistant projection, §25; supports the Polnaria sinc area density): <https://pubs.usgs.gov/publication/pp1395>
- The project's own derivation and its cited references (GDAL geotransform, PROJ aeqd, NIST DLMF 4.19 and 3.5) are in [FINITE_CELL_AREAS.md](../ChatGPT/world_model/FINITE_CELL_AREAS.md). I checked the affine sinc derivation independently: ∫cos(φc + a u + b v) du dv over the unit square equals cos φc · sinc(a/2) · sinc(b/2), and it agrees numerically (C1).

## Appendix 3: Questions still open for the author

1. Should the pilot (W4) be the ET R75-3 terminal lake or a Kethara lake? They differ in available forcing and in ruling status.
2. Is "illustrative (topography-predicted)" an acceptable label for authored-atlas lake beds in the novel-facing atlas?
3. Do you want me to review Codex's response to this proposal, or the pilot's results when they exist?
