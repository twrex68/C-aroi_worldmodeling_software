# RUNBOOK_comb_repair_v1 — COMBS AND ORIENTATION repair (Worker B design, R120-2 / R121-1)

For a **Sonnet 5 runner** executing the integrator's accepted design. You run fully specified commands, read named
JSON fields, and report numbers. You decide and fix nothing. No installs (numba 0.67.0, numpy, scipy, matplotlib are
already present; if anything is missing, STOP and report). One heavy process at a time, ≤ 6 GB; confirm free RAM ≥ 20 GB
before each heavy run. Never point `--work` at the archive; copy checkpoints to a fresh work dir. Never edit an existing
script — author new versions only, via `_s12_patchers/` patchers whose null path is bit-exact by construction.

All Worker B tooling lives in
`...\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\worker_B\` (metric suite `cearoi_comb_metrics_v1.py`, atlas
`build_defect_atlas_v1.py`, ladder `cause_ladder_v1.py`, proofs `repair_proofs_v1.py` + `proof_erod_bands_v1.py`,
renderer `cearoi_diag_render_v2.py`, plate drivers `plates_cause_v1.py` / `plates_repair_v1.py`). It ONLY reads
`rf1`. Use the diagnostic renderer **cearoi_diag_render_v2** (A1's renderer with the locator-overlap flaw fixed) for
every plate.

---

## 0. What is already established (do not re-derive)

- **Metric suite** (ETOPO-calibrated): `axis_lock` (raster-axis energy over uniform; 1 = none; real terrain ≤ ~1.6 on
  rough windows), structure-tensor `coherence`, `orient_entropy`, and `comb_spectral` (narrow radial peak prominence,
  its spacing km and **angle from the raster**). Discriminator: an **artificial comb** is raster-locked (high axis_lock
  and/or a spectral peak at angle ≈ 0°); **legitimate** fold/basin-range parallelism (e.g. ETOPO `appalachian_vr`:
  coherence 0.73) has its grain **oblique** to the raster (low axis_lock, peak angle ≈ 9–14°). Never equate a texture
  score with realism.
- **Atlas** (`out/defect_atlas_v1.json`): severity is **excess over the matched ETOPO family reference**, led by
  axis_lock. Per-sheet lead signal is the production `routing_qa.grid_alignment_index` (channel-network comb).
- **Cause ladder** (`out/cause_ladder_v1.json`): metrics through C(start)→D raw→D fit→seam→glacial→F→integrity localise
  each artifact to its generating stage.
- **Repair proofs**: tier-1 `out/repair_proofs_v1.json`; tier-4/3 `out/proof_erod_bands_v1.json`.

---

## 1. Baseline inputs (b1 stitch sources, per sheet)

Resolve each sheet's stage generations from `worker_A1/out/gate_table_scan_raw_v1.json` (already walks the PROVENANCE
chain). Stage arrays, per sheet `<s>`, inside the discovered folders:
`<s>_lem_start.npy` (Stage-C seed), `<s>_lem_raw.npy` (grown, pre-fit), `<s>_lem.npy` (fitted) [stage_d];
`<s>_seam_graded.npy` [seam]; `<s>_glacial.npy` [glacial]; `<s>_elev_v17.npy` [plains_f]; `<s>_elev_integrity.npy`
[integrity]. The **raw field `<s>_lem_raw.npy` is the reusable asset** for fit-only repairs (no re-growth).

---

## 2. The cause → repair decision (from the ladder; apply per catchment/family, not per sheet)

| Cause (ladder signature) | Where | Repair tier | Re-evolve? |
|---|---|---|---|
| axis_lock rises / periodic peak appears at **D_fit** while **D_raw is dendritic** (KT & Kethara fjord uplands) | post-growth fit | **1 fit-only** | NO |
| axis_lock rises at **glacial** on a fjord upland (regular parallel troughs) | glacial fjord-carve | fold into **step-2 fjord re-carve** (Worker C); dendritic dissection | NO (done in fjord carve) |
| comb present in **D_raw** (axis_lock high in raw; LP volcanic; Maris/Sironia fine-cell ranges) | grown drainage skeleton | **3 routing** (+ **4 bands**) | YES |
| axis_lock **flat across all stages** AND ≤ reference (LP himalaya) | none — **render/aliasing** | A1 renderer only | NO (no terrain change) |
| straight/axis-locked **class or relief boundary** (ET canyon rim, LP range front) | Stage-C support / seam apron | **2 support/taper** | NO |
| comb first appears at **Stage F** in a plain (Sironia plains sample 2) | plains operator | **2/4 in Stage F** (destripe + bands in the plains carve) | NO (Stage F rerun) |

---

## 3. Producer versions to author (patchers; null path bit-exact by construction)

Author each with a `_s12_patchers/make_<producer>_vNN.py` using `stageH_patchcore_v1.PC.run(REPL, HEAD_OLD, HEAD_NEW,
src_must_start=...)`. **Every change is argument-only / gated behind a default-off flag**, so with the flag absent the
output runs the source's exact code path (null = bit-exact). Always run the patcher with `--check` and record `src`/`out`
sha256; then prove the null path by running the new version with the flag OFF on one window and asserting
`np.array_equal` against the current producer's output. Use the **latest compatible source at execution time** (today:
driver `l3_mountain_lem_v37`, Stage C `l3_uplift_field_v22`, seam `l3_seam_grade_v5`, glacial `l3_glacial_v5`, plains
`l3_plains_stage_v8`; confirm before patching).

### 3a. Stage-D driver `l3_mountain_lem_v38` (from v37) — the COMBINED re-evolution driver
Add FOUR independent, composable, default-off flags. Coordinate with **Worker MI**: MI's mountain-interior flags
(interior-raise, range-front apron, plateau-core guard) go on the **same v38** so the integrator runs **ONE** combined
re-evolution per tile. Keep each flag orthogonal (separate `if a.flag:` blocks; the tile signature `sig` string gains a
suffix only when a flag is active, so a flag-off tile re-uses the existing checkpoint bit-for-bit).

1. `--routing {d8,dinf}` (default `d8`): the less-directionally-constrained receiver. Requires new engine
   **`cearoi_erosion_v7`** (new file; copies v6 and adds D-infinity (Tarboton 1997) receiver + MFD-style accumulation
   kernels alongside the D8 ones, selected by a `routing=` param of `erode()`; depression handling, incision, sediment
   routing and validation must all use the D-inf path consistently — a flow overlay alone cannot fix the skeleton).
   **Reference numpy implementation**: `repair_proofs_v1.dinf_dirs()` (facet method, validated against D8 on windows).
   Null: `routing='d8'` dispatches the v6 kernels unchanged → bit-exact.
2. `--erod-bands rel=<kvar>;along=<km>;across=<km>` (default off): spatially correlated erodibility bands with a
   geological grain. **Reference**: `proof_erod_bands_v1.oriented_bands()` — anisotropic correlated noise, long
   correlation ALONG the range strike (from the low-pass structure tensor), short across; `K *= exp(kvar·band)`.
   **Seed is a DETERMINISTIC geographic hash** (`hashlib.sha256(f"erodband2:{slug}")`), never `hash()`, never a tile
   index. Must be irregular (no imposed wavelength). Applied DURING growth only (continuation is proven ineffective).
3. `--fit-texture-preserve margin=<m>` (default off): the tier-1 fit. **Reference**:
   `repair_proofs_v1.texture_preserving_fit()` — keep the fitted low-pass envelope (heights/ruled relief unchanged) but
   restore the RAW normalised high-pass texture at the fitted local amplitude, on the upland/fjord-upland fitted cells.
   Insertion point: the driver's post-growth fit section (after the envelope/knee fit that writes `<s>_lem.npy`). Null:
   flag off → existing fit path.
4. (MI's flags compose here.)

### 3b. Stage C `l3_uplift_field_v23` (from v22) — tier-2 support/taper (canyon + geometric edges)
`--support-taper km=<8>` (default off): smooth the canyon-outline / caprock support mask and the plateau/rough support
edges with a bounded SDF taper so the generated boundary is not axis-locked (preserve small plateau tops and ruled
sharp joins per R121-3's plateau-core guard — coordinate with MI). **Reference**: `repair_proofs_v1.boundary_normal_lock`
+ the SDF-smooth proxy. Null: flag off.

### 3c. seam `l3_seam_grade_v6` (from v5) — tier-2 lobed plain–upland join
`--join-destripe` (default off): where the apron/seam meets the plain, replace the universal lobed envelope with a
slope-and-drainage-following taper (compose with MI's range-front apron — the apron is built in the same pass per R121-2).
Null: flag off.

### 3d. Stage F `l3_plains_stage_v9` (from v8) — tier-2/4 plain combs + terrain-derived rivers hook
`--plain-destripe` + `--plain-erod-bands` (default off): remove the raster-locked channel combs introduced in the plains
carve (Sironia-type), using the same oriented-band principle; and (separate, Worker D's scope) remove old-mouth seeding /
30-px snapping from the super-river path. Keep these as independent flags. Null: flags off.

> The integrator confirms the exact anchor strings against the current source when authoring; the gating pattern
> guarantees the null path without needing to re-measure it beyond the one window bit-exact assertion.

---

## 4. Window-proof commands (re-verify before any tile; Sonnet runs these verbatim)

```
cd <worker_B>
python build_defect_atlas_v1.py          # -> out/defect_atlas_v1.json  (atlas; per-sheet + top-25 flagged)
python cause_ladder_v1.py                # -> out/cause_ladder_v1.json   (stage attribution at the 7 sites)
python repair_proofs_v1.py               # -> out/repair_proofs_v1.json  (tier-1 fit, tier-3 D8-vs-Dinf, tier-2 boundary)
python proof_erod_bands_v1.py            # -> out/proof_erod_bands_v1.json (tier-4, DETERMINISTIC; run twice, assert equal)
python plates_cause_v1.py                # -> plates/cause_*.png
python plates_repair_v1.py               # -> plates/repair_proofs_tier1_tier34.png
```
Open every plate and confirm the R117-2 furniture: a world locator that overlaps nothing, a scale bar, lat/lon
graticule, a legend/annotation, and a caption stating footprint, km/px, palette and what is decided.

---

## 5. Pre-flight (what re-evolves vs what is cheap)

**Cheap, NO re-evolution (do first, all sheets that need it):**
- tier-1 fit (`--fit-texture-preserve`): re-fit from the saved `<s>_lem_raw.npy` (reuse all growth), then re-run
  downstream seam→glacial→F→integrity→QA. Cost ≈ the recorded downstream sum (seam/E/F/integrity/QA ≈ 11–27 min/sheet;
  all-eleven downstream was 185 min total). Sheets: KT, Kethara fjord uplands first; scan the atlas/ladder for other
  fit-crush families.
- tier-2 taper/destripe (Stage C support, seam, Stage F plain): same order of cost; no growth.
- render-only (LP himalaya-type): A1 renderer; zero terrain compute.

**Expensive, RE-EVOLUTION (tier-3 routing + tier-4 bands), minimum rollout:**
- Scope = catchments/tiles whose **D_raw** is combed: LP volcanic range; the fine-cell sheets' genuine raw combs
  (Maris, Sironia — and KT where not covered by the fjord re-carve). Identify tiles from the driver's group/component
  map; re-evolve ONLY those, from copies of the archived raw tiles (never `--work` the archive).
- **Giant Stage-D tiles took 7.7–13.1 h each** (handoff anchor). A finer grid grows cost quadratically; no universal
  multiplier without a benchmark. More workers do not speed one serial tile.
- **First scale-up = ONE affected full evolution tile** (recommend the LP volcanic range tile, a self-contained
  mid-size coastal range) on `l3_mountain_lem_v38 --routing dinf --erod-bands ...` (+ MI's flags if that tile also needs
  interior-raise, run as ONE combined job). Validate: axis_lock drop vs baseline, gates intact, controls unchanged,
  measured wall-time + disk. THEN bounded batches of affected tiles, one at a time.
- If the effective repair demands more than one giant tile, document the evidence and request a scope change under the
  master prompt's long/wide-compute pre-flight (this does NOT re-ask the medium decision).

Disk: each new Stage-D tile set ≈ the current per-tile checkpoint footprint (the current full-sheet integrity arrays are
~0.22–0.25 GB each; group-tile checkpoints are larger — size the fresh `--work` dir from the archived tile it copies).

---

## 6. Comb-oddity shortlist (author keeps ≤ 2) — see report §comb-oddity

Retain NONE unless a candidate is genuinely credible. **[PROPOSED] "small"**: one contiguous combed patch
≤ ~1,500 km² (≈ a single 40 km window) and ≤ ~2 % of the sheet's land, documented with coordinates, area, geology,
image and an exception ID. Candidates are listed in the final report; do not create any exception without the author's
pick. A broad district exemption is not acceptable.

---

## 7. Gates (every candidate)

- **Null path**: new version with its flag OFF is `np.array_equal` to the current producer on a test window — RECORD it.
- **Comb reduction** (screening, not realism): ≥ 30 % cut in the diagnosed comb/periodicity measure in each targeted
  area; ≥ 25 % cut in excess raster axis_lock above the matched reference, where excess exists. Reject a candidate that
  meets these by smoothing detail or harming a quiet control.
- **Preservation**: authored heights, passes, lones, plateaus, ruled sharp joins, intended quiet allocations, and the
  raw Stage-D gate statuses unchanged except by the intended local change (attribute every changed cell).
- **Reference/control**: equal-scale before/after/reference + a quiet control panel; the quiet control must not change.
- **Legitimacy**: do not flatten legitimate oblique tectonic grain (check the residual peak angle is geological, not 0°).

---

## 8. INDEPENDENT CHECK (the Sonnet CHECKER re-verifies with its OWN code — do not reuse Worker B's scripts)

1. **Metric independence**: re-implement axis_lock from the structure tensor of high-pass relief on ≥ 3 ETOPO windows
   (`appalachian_vr`, `norway_fjords`, `himalaya_front`) and confirm `appalachian_vr` axis_lock < 1.0 while its coherence
   > 0.6 (the discriminator holds). Re-implement `comb_spectral` and confirm `norway_fjords` orient_entropy > 0.8.
2. **Geometry**: confirm the per-axis native step of Maris and Polnaria from the production sheet geometry (`area_km2`
   consistency: dy·dx ≈ cell area) — reject any run that used the stale refit-transform geometry (Maris ≈ 0.49 km, NOT
   0.078 km).
3. **Cause ladder**: independently sample D_raw vs D_fit at the KT fjord and LP volcanic sites and confirm the KT comb
   appears at fit/glacial (raw dendritic) and the LP-volcanic comb is already in D_raw.
4. **Tier proofs**: re-run each proof and confirm, with your own measurement, tier-1 KT axis_lock ↓ (1.20→≈0.76),
   tier-3 Maris flow cardinal-lock ↓ (2.91×→≈1.38×), tier-4 reproducible across two runs (deterministic seed).
5. **Null bit-exactness** of every authored producer version with its flag off.
6. **Downstream gates** on any produced candidate (routing QA grid_alignment, integrity floors/cut-cap, sea-cliff,
   hill-cap) vs the b1 baseline table (`worker_A1/out/gate_table_baseline_v1.json`); attribute every delta.
Report numbers only; decide nothing.
