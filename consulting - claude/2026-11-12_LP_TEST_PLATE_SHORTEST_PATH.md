# Shortest viable path to the Lishan/Palantine 50 m test plate, 12 November 2026

**From:** Claude (advisory). **Status:** proposal for the author and the integrating session. Nothing here approves a run, allowance, footprint or version change. No code, data, ledger, manifest or root file was changed; no execution was charged.

**Task (author, verbatim scope):** "find shortest viable path to the high detail production run". Done means software ready to generate the LP test plate, with the Libera Sea, Kunis Sea and the shelves off the rest of the continent, at the level of detail needed, observing authored work, filling unspecified terrain logically from direction and neighboring terrain, at 50 m with enough retained to rerun later refinements.

**Sources read:** `AGENTS.md` (through the 12 November receiving-stencil entry), `README.md` at `e1cdace5a`, `RECEIVING_STENCIL_AND_SCALING_2026-11-12.md`, manifest v6, `LP_TEST_PLATE_MARINE_SCOPE_2026-11-08.md`, `TERRAIN_REFERENCE_ASSEMBLY_BRIEF_2026-11-09.md`, `CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md`, the decision queue P1c/P1d/P1e records, `canon_final/HABITABILITY_v12.md`, both 12 November Claude audits, the reference register Google Doc.

## 1. Verdict

The current work is sound but is sized for **one basin**. The plate is about **2,100 times larger** than the unit-1 frame that has not yet been generated, and four plate-level pieces of software do not exist yet: a **plate tiler/scheduler with inter-tile ports**, a **district dispatcher with a labelled logical-fill path**, a **marine/shelf stage at a chosen spacing**, and a **50 m retention design** that fits on this disk. None of them requires new Earth acquisition. Five author decisions gate them (section 5); two of them are one-line answers that unblock most of the design.

## 2. Scale of the plate (measured inputs, arithmetic only)

| Quantity | Value | Basis |
|---|---|---|
| Lishan + Palantine land | 62.78 M km2 (24.24 M sq mi) | canon `HABITABILITY_v12.md`; native-shore area not yet registered |
| LP-sheet district inventory, all 105 instances | about 99.5 M km2 | assembly brief section 2 (includes neighboring sheet land on the target map) |
| 50 m land cells | 2.5 to 4.0 x 10^10 | area / 0.0025 km2 |
| Unit-1 frame | 1.19 x 10^7 cells | 4,179 x 2,839 |
| Multiplier | about 2,100 to 3,350 | |
| Final heights, float32 | 100 to 160 GB | 4 bytes per cell |
| All 16 retained stage fields | 1.7 to 2.7 TB | measured 68 bytes per cell |
| Free disk now | 439 GB, about 370 GB above the 64 GiB floor | `Get-PSDrive C`, this session |
| Visible array working set | 261 bytes per cell, native workspace excluded | memory_r3 audit |
| Tiles at about 10 M cells (fits a 4 to 8 GiB worker) | about 2,500 to 4,000 | plus collar overhead |
| Libera + Kunis water | about 108.8 M km2 | illustrative source-pixel areas (P1c 63.5, P1e 45.3) |
| Marine cells at 1 km / 500 m / 250 m / 50 m | 1.1 x 10^8 / 4.4 x 10^8 / 1.7 x 10^9 / 4.4 x 10^10 | |

**Consequences:**

1. **Full-stage retention cannot fit.** "Enough data retained for refinement reruns" must mean: final 50 m heights plus every input, control, seed, code identity and tile journal needed to regenerate any intermediate deterministically, with full stage retention only inside named refinement areas. This is consistent with the README's reproducibility goal but needs the author's yes (decision D4).
2. **The plate is a tiled batch job,** not one run. Runtime cannot be estimated until one real-frame carve is measured; the formula is plate hours = (seconds per million cells from unit 1) x 25,000 to 40,000 / (3,600 x parallel workers). At an illustrative 20 s per million cells and three workers, that is about 46 to 74 hours.
3. **Marine at 50 m is not practical** on this host; at 250 to 500 m it is small next to the land.

## 3. What exists and is reused (do not rebuild)

- **Parent surface for logical fill everywhere:** the accepted S12/S13 LP sheet candidates (audit F80 lineage) at native sheet resolution. The unit-1 50 m controls are already bilinear baselines from this native support. This parent already encodes authored direction, mountain carving, routed drainage (W1: every basin routed or ruled endorheic) and district joins, so it is the natural carrier of "fill in logically from direction and neighbors".
- **Carver component:** plains v140 metric component (cut-only repair, spherical widths, compiled receiving roots), descriptor referee (`reference_use.py` under manifest v6 plus the compliant `district_descriptors.py` measures), one qualified bank (A1, eight examples, 12,322 km2, four continents).
- **Interface machinery:** the two-cell receiving witness and fixed collar (5,318 in, 4,436 out edges proven), route v3, `checkpoint_v2` streaming file commits, `owned_process_v3`, tracked-run wrapper.
- **Marine:** accepted Libera (P1c) and Kunis (P1e) source-map footprints; drafting snapped polygons already authorized by the P1 answer; the bathymetry package `ChatGPT/bathymetry_creation_instructions_20260925/` and S12 work packages B-0 to B-7; marine proofs P1 to P3 (Minith throat exact).
- **Export:** the receiving-join GIS export adapter with CRS equality and TIFF readback; ArcGIS readback validation.
- **Reuse candidates for tiling** (check before writing anything new): the S12 mountain driver tile plans (v35/v36 group tiles, chunked checkpoints), `scripts/s13_windows_v1.json`, the S12 rollout chains' per-tile resume from archived tiles.

## 4. Missing software, in critical-path order

| # | Piece | What it must do | Pass condition |
|---|---|---|---|
| S1 | **Unit-1 real-frame carve** (already Codex's next step) | Complete working-set plan, worker memory above 4 GiB within the 32 GiB ceiling, one attempt and one layout | Fixed cells and anchor exact; every cell reaches a witnessed port; no conditioning raises; descriptors inside the A1 envelope; novelty gate; whole-basin render free of parallel/grid-aligned drainage. **Records seconds and peak bytes per million cells**, the input to every later cost |
| S2 | **Manifest v7 50 m binding** | Replace the 25 m stage contract (v6 still declares `land_spacing_m: 25` on all 14 stages) with the 50 m carver route, tiler, dispatcher, marine and export stages, pinned and held | Readiness validator passes with the new stages observed and `production_ready: false` until approval |
| S3 | **Plate tiler and scheduler** | Cut the plate into tiles with fixed collars from the parent baseline; derive every tile's inflow/outflow ports from the parent routing (generalizing the receiving witness); per-tile seeds from world seed and tile ID; per-tile journal through `checkpoint_v2`; resume, double-launch refusal, stale-lock refusal | 3 x 3 tile block around unit 1: seam height jumps below a declared bound, cross-tile flow continuity exact against parent ports, kill/resume bit-exact |
| S4 | **District dispatcher with logical fill** | Map each cell's district category to its module. Categories with a qualified bank carve against their envelope; categories without one use a **parent-conditioned fill** (bounded detail consistent with parent relief, neighbor envelopes and authored direction), labelled `fill` in provenance; transitions blend envelopes across context-measured widths; non-Earth border deviation fraction from configuration (default 0) | Every LP district instance has a module or an explicit fill label; no unlabelled substitution; authored features exact |
| S5 | **Mountain, fjord and glacial 50 m path** | Downscale the accepted carved parent (ridges, valleys, fjord troughs) to 50 m without moving accepted features, as fill until their banks qualify | Ridgeline/valley topology preserved against parent (critical-point comparison); fjord mouths and authored outlets exact |
| S6 | **Marine and shelf stage** | Snap Libera/Kunis footprints to the 50 m-derived coast (confirm plate), generate shelf, slope and basin at the chosen spacing from the bathymetry package recipes, respect R107 (no sea cliff above 1,100 m), R116 reefs, R117 fjord rule; land/sea seam at the 50 m coast | Polygons confirmed; shelf continuity at every coast cell; Minith contract still exact |
| S7 | **Plate assembly, export and review** | Tiled COG plus linked features with persistent IDs, review plates with locator/scale/legend/question | Independent readback of every tile; plates per R117 conventions |

S3 and S4 are the largest new code. S1 is the one measurement everything else depends on. S5 and S6 can be designed in parallel with S3 because they touch different files.

**Not on this path:** further A1 acquisition; banks for the other 22 categories before the dispatcher exists; the hydrology/climate/refinement feedback cycle (it follows the first plate, per the README flow); GEDI calibration; the historical 7,774 km2 fitting test.

## 5. Author decisions that gate the path

| ID | Decision | Why it matters | Suggested default |
|---|---|---|---|
| D1 | **Bathymetry spacing** for the plate's seas and shelves | Sizes S6; open since 1 November | 250 m on shelves and coastal water, 1 km in deep basins (about 0.3 to 0.5 x 10^9 cells) |
| D2 | **Marine extent:** the two seas plus a fixed-width shelf strip off the remaining coast, or all water inside the target-map window | Sizes S6 and the polygon work | Two seas plus shelf to the shelf break off the remaining coast |
| D3 | **Logical fill for the first plate:** may categories without a qualified bank (everything except A1 today) use labelled parent-conditioned fill, with Earth-informed carving added category by category later? | Without it the plate waits for 22 more banks | Yes, labelled fill, with A1 Earth-informed; next banks chosen by area (D02 collision front, D08 plateau, D13 lake-rich, D17 river-mouth) |
| D4 | **Retention meaning at 50 m:** final heights plus full regeneration recipe everywhere, full stage retention only in named refinement areas | Full retention needs 1.7 to 2.7 TB against about 370 GB usable | Yes as stated |
| D5 | **Execution allowance** for S1 (one attempt, one layout, time, storage, worker memory), then for the 3 x 3 block in S3 | Attempts 14/14 and layouts 126/126 are exhausted; about 348 owned seconds remain | Requested by the integrating session with its working-set plan |

## 6. Recommended order

1. Author answers D1 to D4 (no compute).
2. Integrating session finishes the working-set plan and requests D5; runs S1.
3. In parallel, without execution: design S3 against the reuse candidates in section 3 and write S2's v7 draft; design S6 once D1/D2 are answered.
4. S3 proof on the 3 x 3 block (second allowance), with S4 dispatch on the A1 tiles and fill elsewhere.
5. S5 and S6 proofs on one coastal block that includes a fjord and a Libera or Kunis shore.
6. Plate costing from measured S1/S3 rates; full-plate allowance request; S7.

## 7. Limitations of this note

Areas are canon or illustrative source-pixel values, not native-shore GIS areas. The 261 bytes per cell excludes native workspace. Runtime is unmeasured and the 20 s per million cells figure is illustrative only. The reuse candidates for tiling were identified from records, not re-read in code. Nothing here was tested.
