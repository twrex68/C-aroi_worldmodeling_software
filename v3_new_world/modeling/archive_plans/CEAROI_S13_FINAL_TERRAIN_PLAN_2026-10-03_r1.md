# Cëaroi S13 — THE PLAN FOR THE FINAL TERRAIN RUN (2026-10-03)

The integrator (Claude Fable 5.1, session ce718594), at the author's request: *"incorporate [the Codex audit], look at the full
project folder, and come up with a comprehensive plan to build what is needed for the final terrain run … Architect a plan in
which mechanical work and execution is done at the level and model most likely to succeed. Do not take shortcuts … Test what's
needed WITHOUT expensive operations."* **Status: PROPOSED, for the author's and Codex's review. Nothing in it is a ruling. No
compute beyond read-only probes was run for it; no generation was promoted; no package was installed.**

Companion document (the author's second request, disk space): `CEAROI_DISK_RETENTION_TRIAGE_2026-10-03.md`.

---

## 0. Read this first: the one-page version

**Where we are.** The eleven continent candidates (audit F80) and Farhold (F81) stand, unchanged since 1 Oct. The medium
update is fully built (chain v3) but its ET pilot has not passed: m1/m2 are failed records (F123), m3 was stopped by the author
before Stage D finished (no `m3` generation exists; its partial tiles are archived). The Codex audit of 3 Oct (A1–A12) is
right on the substance and is adopted here as the diagnosis, with the reconciliation in §1.

**Why the last month circled.** Four mechanisms, each individually "fixed" many times, fight each other in sequence:
1. the fjord-upland and range **regimes grow structure the terrain later has to hide** (a smooth coastal dome under uniform
   forcing produces parallel consequent valleys — the combs — by the physics, not by a bug);
2. the **transient overgrowth (raw maxima to 28 km) is crushed by a global height fit** that preserves summits and loses
   the middle of the distribution (−13% range mean, A1/F123);
3. **drainage is repaired by repeated one-cell notches** (interiors × 3, integrity × 3) and judged by a local flag, so basins
   over 1,000 km² survive to the final surface (A5/A6; §3.2 below has the independent count);
4. **acceptance was never tied to the final surface hash**, and a folder's existence counted as a finished stage (A10/A11).

**What this plan changes.** Design enters *before* carving (an editable valley/ridge scaffold with the author's choice of
character), the carve starts from a *bounded* allowance instead of a 5× overshoot, outlets are *designed valleys* with a
cumulative excavation budget, and nothing is called done until a **final-surface acceptance record** (one producer, run on
the exact final hash, with ArcGIS Spatial Analyst as the independent hydrology check) passes and the author has accepted
like-for-like plates. The expensive compute (one ET pilot, then ten sheets) comes **last**, after windows and holdouts.

**What it costs.** Window work: CPU minutes to an hour each; agent cost in Sonnet 5 builder/runner briefs. One ET pilot: 4–5 h
wall (measured m1). The ten sheets: ~84 tile-hours + ~1 h per sheet downstream, serial, 4–5 days wall if the districts are the
only re-grown tiles (the plan keeps the other tiles resumable). **No Opus workload is requested by this plan.** Installs are
requested, not made (§9).

**The order of work is unchanged (R120-2):** medium repair → fjords carved to the sea (R117-1 at R120-1) → terrain-derived
rivers (R121-5) → stitch b2 → bathymetry (B-0…B-7) → GIS conversion (the author's plan, Codex track) → one combined climate
pass → final layers and the tuning loop.

---

## 1. W0 — Current-state reconciliation

### 1.1 Candidates, records, and what is running

| item | state (verified on disk 2026-10-03) |
|---|---|
| Land candidates | F80: `rf1/drainage_integrity_<tag>_<slug>/<slug>_elev_integrity.npy`, tags `20261001_c2` (ET, LP, AU, Alturasia, KT), `20261001_r2` (KG, Kethara), `20261001_c1` (KU, Maris), `20260929_r1` (Sironia), `20260929_v1` (Polnaria); F81 Farhold `20261001_v2_farhold_group`. All twelve folders present. ET baseline sha256 `62ed9e8d…cd32f1` (161,022,080 B). |
| Base stitch | `world_master_20261001_b1_v1` (b1; record and frozen baseline; one red gate root-caused F96, lib v2 F97). b2 deferred until medium + fjords (R120). |
| Medium pilots | m1 / m2 (`*_20261003_m1/m2_ela_tarem`): COMPUTED, FAILED QA (F123/F124) → records. m3: STOPPED by the author (partial tiles `archive/…/session_4a6a0a52_20261001_03/_work_medium_m3/`, 75 MB; no rf1 generation). **Nothing is running** (the only live python is ArcGIS Pro's notebook kernel). |
| Chain | `scripts/c1_s12_medium_chain_v3.py`: v41 driver, no bands, FTP + guard, Stage C v23 warp/blend/taper, seam v6 guard/apron, interiors v11 ×3 + integrity v5 ×3, spike + collapse before the last integrity. Retains folder-exists skipping, return-code success, and the fit-to-width fjord renderer (A10/A8). |
| Authority | rulings through **R125**; order R120-2; model rules R118; installs R119-2; plates R117-2. No ruling newer than R125 exists. |
| Fjord extension | `l3_fjord_extension_v1.py` (F98; final F4 build 4512ca9b…) exists only in the archive (`agent_F4/`), smoke-tested, 16 gates, **not installed in `scripts/`**. Thresholds for the new districts: ET 1,500 km², small-cell sheets 500 km² (R120-1 impl, [PROPOSED]). |
| Renderer v3 | `cearoi_diag_render_v3.py` (F122, never upsamples past native) exists only in the archive (`builder_R3/`); the chain still calls `plates_fjord_review_v1` (independent fit-to-width). |
| Alturasia low-basin mask | `worker_ALTB/alturasia_low_basin_mask.npz` (array `raw`), **not yet tracked** as `rf1/alturasia_low_basin_20261003_v1` (the chain expects that path). |
| ETOPO | 16 windows at 30″ (14 MB). The R117-5 approved download (~430 MB) was **not** performed. |
| Reference images | 66 files in `Review/3rd party Reference images/topography and bathymetry/` (Scandinavia ×3, Alps, Himalaya poster, Greenland bed/ice, western US states, Indonesia, bathymetry posters). No cards. |
| Environment | Python 3.13.9 project env: numpy 2.5.3, scipy 1.18.1, numba 0.67.0, matplotlib 3.11.2, Pillow 12.3. **ArcGIS Pro 3.7 installed, Basic (ArcView); `CheckExtension` reports Spatial / 3D / Image Analyst / GeoStats / Network "Available" from its bundled Python** (`C:\Program Files\ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe`, which also carries **GDAL 3.12.2 + CLI tools, xarray, netCDF4, h5py, pandas, dask**). The GIS pilot's venv (`ChatGPT/gis_conversion_pilot_20261002_v1/.venv`) carries **rasterio 1.5.2 + pyproj 3.8**. Blender is installed. QGIS, GRASS, Whitebox, World Machine, Gaea, Houdini are not. Host: i9-14900F 24C/32T, 64 GB; C: 177 GB free of 1.97 TB; D: 3.3 TB free; F: 10.4 TB free. |

### 1.2 Reconciliation of the Codex audit with the rulings and the handoff

Authority order: the author's instructions and R117–R125 → the manifest and the 3 Oct handoff → older rulings → the audit's
proposals. Where the audit and the handoff differ, the resolution is:

| audit finding | handoff / rulings | resolution in this plan |
|---|---|---|
| A2 bands | F124 withdrew them; E1 is done | **Adopted as done.** No band re-test. Geological variation returns only as low-amplitude, mean-1-by-construction *start relief + K* on a window (E2b, §5), judged on renders. |
| A3/A4 scaffold | R125 fixes the district base and axis; the handoff defers the streaks to the author's plate | **The scaffold works *inside* R125**: base profile and extent untouched; only the valley organization within the district is designed (W2). |
| A5/A7 basins | handoff: "outlets complete; ET keeps 1 endorheic, LP 3" | **Not accepted as proof.** The independent final-surface inventory (§3.2) is the gate; LP's and AU's quota is per *continent* (R117-9), so a continent-ID map is a W1 deliverable. |
| A6 cuts | handoff: notch ≤ 1 km through the col; side cuts up to 3 km | **Replaced by designed outlet valleys with a cumulative budget** (W3-E4); integrity breach limited to small pits afterwards. |
| A8/A9/A12 references and plates | R117-2 furniture; R117-8 like-for-like; renderer v3 built but not installed | Renderer v3 **installed and tracked**; a stratified reference atlas v2 with cards (W1); Earth DEMs supply geometry, images supply composition. |
| A10/A11 chain | chain v3 | **Chain v4**: atomic completion records with input/code hashes; status states; a final acceptance stage after the last elevation edit (W1/W5). |
| A1 overshoot/fit | the driver's transient regime and fits | **E3**: bounded allowance (the author's "build above") with the fit's magnitude gated and reported (W3). |
| KG two super rivers | Stage F args request 1 | Fixed in the terrain-derived river stage (W7), counted on *completed connected* systems. |
| the 100 m shore transition | R117-1 impl: stored as a steep-walled flat-floored section at 0.4–2 km cells, the U in the ledger | Kept; the plan adds the **vector/sub-grid fjord ledger** as the deliverable that the gate inspects (W7). |

### 1.3 What is kept from the medium build (nothing is thrown away)

Stage C v23 (warp/blend, support taper), fjord regions v5 (districts; KT spine), driver v41 with `--fit-texture-preserve
--ftp-guard`, seam v6 (plateau guard, range apron), glacial v5, plains v9 (flags off), interiors v11 (its lake rule, pass
plains, `--lift-remap`, valley outlets), integrity v5, spike grade, 1,100 m collapse, routing QA v4, hill-cap v4, sea-cliff
check v2, erosion engine v7 (D8 path), the geometry adapter v3, the tile plan (v35), the stable seeds. Every F80 Stage D tile
archive stays resumable.

---

## 2. The target: what "final" means (the acceptance contract)

Three separate decisions, none compensating another (the audit's framing, adopted): **hard authored/integrity constraints**
(pass/fail, exceptions by ID), **morphology against matched references** (diagnostic ranges, PROPOSED until frozen), and the
**author's visual acceptance** on R117-2 plates. The record is written by one producer, `c1_final_acceptance_v1` (W1), on the
exact final elevation hash, and is the only thing that can set a generation to `ACCEPTED`.

States: `RUNNING → INCOMPLETE | COMPUTED_FAILED_QA | REVIEW_PENDING → ACCEPTED`. A promoted pointer names the acceptance
record's hash. A later edit of any input invalidates the record.

### 2.1 Hard constraints (per sheet, on the final surface)

| # | criterion | authority | exact test | threshold / exceptions | tool |
|---|---|---|---|---|---|
| H1 | identity | R73-1 | final `.npy` sha256, shape, dtype, finite, geometry id, partition id, every input and code hash in `COMPLETE.json` | all present | validator |
| H2 | protected cells | R7, R12, R16, R23-3, R80-2, R91, R107 | water, channels, lake seal rings, cliff arcs, craters, Riftlands walls, passes: bit-identical to the baseline except cells inside an **authorized edit mask by ID** (fjord corridors, outlet reaches, raised interiors, collapse) | 0 unauthorized changed cells | validator |
| H3 | complete depression inventory | author spec pt 8; R117-9; R105 (underground drainage) | priority-flood from sea/fjord/lake; 8-connected components; area by cell geometry; class share; continent ID; producer/ledger label | **no component ≥ 1,000 km² with mountain share ≥ 0.5 unless (a) its designed outlet is proven on this surface, or (b) it is the continent's ONE balanced endorheic basin (ID, inflow, evaporation, level), or (c) Riftlands / Sil / authored lake / Alturasia low basin by ID.** Lowland components ≥ 1,000 km²: listed with authority (ADQ-109 "as built" or a designed outlet). Tiny pits ≤ 3 m depth, < 100 km²: counted, allowed. | validator + **ArcGIS Spatial Analyst Fill/Sink/Watershed on the exported GeoTIFF** (independent) |
| H4 | cumulative cut / fill | A6 | final − F80 baseline on land, excluding authorized edit masks: p99, max, volume; the per-reach outlet ledger | **[PROPOSED]** outside authorized masks: |Δ| p99 ≤ 10 m; no single component > 150 m deep or > 20 km³ outside an outlet ledger entry | validator |
| H5 | heights by class and region | R19, R22, R94, R100–R103, R121-2, R123-1, R125 | per range/lone/region/upland-band: mean, p50, p90, p99, max against the ruled targets; hypsometry per region; the F80 values beside | **range/lone/region means within ±5% of F80 unless a ruling moved them** (interiors, districts); crests (p99) unchanged ±1%; district bands meet R94 ±3% (R23 variance) | validator |
| H6 | interiors and passes | R117-7, R121-2, R123-1, R124 | floor p5 per interior ≥ R123-1 band; pass plains at 65–85% of flanking crest mean; exit valleys descend continuously; Alturasia basin untouched; Farhold untouched | as ruled | validator |
| H7 | lones | R22, R102, R104, F45–F49 | prominence, one summit, no spike/crater/moat, on the FINAL surface | specks (< 5 px) exempt by ID; moats ≤ 3 m allowed | validator |
| H8 | sea cliffs | R107-7, R108 | coastal cells: height within 2 cells of water ≤ 1,100 m above the water surface, measured after the last edit; a profile-based cliff mask (drop over ≤ 1 km) for the report | 0 cells, or listed exceptions | validator |
| H9 | seams | R106-2, R121-3 | plateau/cliff joins: extreme share ≤ 15%; plateau core ≥ 60% of local width intact; **range fronts reported separately, not gated by the 15%** | as ruled | validator |
| H10 | fjord contract (after W7) | R117-1, R119-3, R120-1 | selection ledger (N, K = floor(0.4N+0.5), weights, seed); −100 m at every mouth; fork continuity; 5 m per 8–15 km on the thalweg; natural terminations; new shores obey H8; the U profile in the **vector ledger** | exact | validator + the extension's own 16 gates |
| H11 | rivers (after W7) | R97, R121-5 | connected terrain-derived network; ET ≥ 1, KG ≥ 2, LP ≥ 1 **completed** super rivers reaching the sea; mouths and branch paths saved | exact | validator |
| H12 | reproducibility | engineering | the same inputs reproduce the final hash; a tile-extent change does not renormalize an interior K field or reseed its noise | bit-exact (null paths); window-shift test ≤ 1 m on the core | runner |

### 2.2 Morphology diagnostics (ranges PROPOSED; frozen before W3 from the reference atlas)

Measured identically on the model window and on Earth windows of the **same physical footprint and effective resolution**
(ETOPO 30″ aggregated/resampled to the sheet's step; never upsampled): drainage density at 10 / 50 / 200 km² thresholds;
Strahler order counts and bifurcation ratios; valley spacing (distance between adjacent order-≥3 thalwegs along the coast or
range front: mean, CV); confluence angle distribution; orientation histogram of order-≥2 reaches relative to the raster axes
(the axis-lock score) **and** relative to the local structural strike; local relief at 5 and 25 km; hypsometric integral per
catchment; power-spectral anisotropy; the share of "quiet" area (slope < 3° and relief5 < 100 m). The reference cards (W1)
fix the band per family (fjord, alpine, himalayan, andean, trellis, dissected plateau, canyon, rift, volcanic, plains).

### 2.3 Author acceptance

One page per decision (R117-2): locator, scale bar, lat/lon, legend, before/after/reference at equal footprint, a profile,
and the question. The author judges hierarchy, rhythm, asymmetry, quiet areas and resemblance; never a scalar gate.

---

## 3. W1 — Honest review of the saved outputs (what is already measurable)

### 3.1 What the audit measured (adopted as evidence)

ET class-4 range mean: baseline D 2,380 m → m2 fitted D 2,061 (−13.4%) → m2 final 2,109 vs baseline final 2,364 (−10.8%);
raw D maximum 28,039 m; fit removals to 22,377 m at a land cell; integrity deep cuts (> 150 m) 2,450 → 13,996 cells, largest
component 25 → 168 km³; m2 final `worst` list: ≥ 16 unresolved components > 1,000 km² (top-40 truncated).

### 3.2 The independent final-surface depression inventory (this session; producer `c1_s13_basin_inventory_v1`)

A new read-only producer (`scripts/c1_s13_basin_inventory_v1.py`, tracked) runs the complete inventory on an exact surface:
seeds = sea + fjord + lake; priority-flood epsilon fill (the integrity stage's own kernel, so a checker with ArcGIS Fill is
the independent repeat); 8-connected components; per component area (cell geometry), max depth, volume, sink, class shares,
mountain share, and the producer's own basin label (sanctioned / unresolved / partial / unlabelled). Outputs
`rf1/basin_inventory_20261003_w1c2_ela_tarem` (F80 baseline) and `…_w1m2_ela_tarem` (the m2 record). **The numbers are in
§3.2a below (filled when the runs finished) and in each folder's `summary.json` / `basin_inventory.csv`.** This is the
prototype of H3; W1 generalizes it (continent IDs, exemption authority by ID, ArcGIS cross-check, all twelve sheets).

### 3.2a Results (tracked runs `basin_inventory_20261003_w1c2_ela_tarem` and `_w1m2_`, 22 s each)

| measure (ET, final surfaces; components with max depth > 0.5 m, 8-connected) | F80 baseline c2 (sha `62ed9e8d…`) | m2 final (sha `541485f0…`) |
|---|---:|---:|
| land in closed depressions | 1.67% (841,365 km²) | 1.50% (752,768 km²) |
| components ≥ 1,000 km² | 71 | 72 |
| … of which mountain (class share ≥ 0.5) | **11** (62,127 km², 21,865 km³) | **19** (32,101 km², 8,172 km³) |
| … mixed (0.2–0.5) | 9 | 7 |
| … lowland | 51 | 46 |
| components ≥ 1,000 km² labelled by the producer | 46 sanctioned, 23 unresolved, 2 partial | 42 sanctioned, 26 unresolved, 4 partial |
| components deeper than 100 m | 291 | **1,277** |
| … of those, smaller than 1,000 km² (≥ 10 km²) | 206 | **1,086** (863 in mountains) |
| largest mountain component | 32,373 km², 801 m deep (yx 3567,3988; the D41 basin), "unresolved" | 4,934 km², **1,598 m** deep (yx 2216,4239), "unresolved" |

Readings:
1. **The accepted baseline itself does not meet R117-9**: eleven mountain basins over 1,000 km² remain closed on the final
   ET surface (four of them "sanctioned" by the producer through partial overlap with old L8 terminals, A7). This is exactly
   what the medium update must repair, and it is what H3 will gate on every sheet.
2. **The m2 pilot made the mountain-basin problem worse, not better**: 19 closed mountain basins over 1,000 km² (volume
   down, count up), while interiors reported `outlets_complete = true` on its own surface. The local flag is not a proof (A5).
3. **m2 added about 900 new small depressions deeper than 100 m, 863 of them in mountains.** The source is to be located
   in W1 (candidates: the fill texture, the outlet valleys' side cuts, the texture-preserving fit's restored raw pits) —
   another case for "gate every producer on what it must not change".
4. The producer's `sanctioned` label covers 46 of 71 large components on the baseline; most are lowland basins (ADQ-109
   "as built"), legitimately. The split by mountain share is what the rule needs, and it is now machine-readable.

Full lists: `basin_inventory.csv` in each generation (every component ≥ 10 km², with sink y/x, lat/lon, area, depth,
volume, class shares, the producer label); `*_depression_labels.npz` holds the component raster and depths for plates.

### 3.3 Corrected review evidence to produce in W1 (cheap, Sonnet 5 runners from written briefs)

1. **Renderer v3 installed** (`scripts/cearoi_diag_render_v3.py`, copied from the archive with its sha, tracked) and a
   `plates_fjord_review_v2` that uses it: equal footprint, common final km/px, scale bar after resizing, declared tint and
   light, grey padding for missing reference coverage. The fit-to-width renderer is retired from every chain.
2. **The stage ladder plates for ET** (baseline → m2 D raw → D fitted → seam → E → F → collapse → interiors A/B/B2 → final)
   at the three audit sites, native cells, with profiles: the audit's figures redone from the tracked arrays by the project's
   own renderer (so the chain's plates and the audit's agree).
3. **Per-class height table for all twelve F80/F81 surfaces** (not only ET): mean/p50/p90/p99/max by class, by region
   binding, by fjord-district band; the ruled target beside each; a one-line verdict per row.
4. **The complete basin inventory on all twelve candidates**, with mountain membership and the sanction label. Expected: the
   recorded unresolved shares (ET 0.35%, Alturasia 1.7%, KU 1.2%, KT 1.1%, Maris 1.0%) become component lists.
5. **The continent-ID raster** (`rf1/continent_ids_20261003_v1`): sheet → continent(s); LP split into Lishan and Palantine,
   Arisca-Ulthwain into its two continents (the suture/landmass lines already in the L2 registry and the partition's rift and
   range bindings; where ambiguous, a plate for the author).
6. **The Karas Guran super-river record** re-read: which candidates were requested, built, and which reach the sea on the
   final surface (a count, not a claim).
7. **The ArcGIS independent repeat** of item 4 on ET: export the final surface as GeoTIFF with the custom sphere CRS (the GIS
   pilot's proven exporter), run Spatial Analyst Fill → Sink → Watershed and Flow Direction (D8 and MFD) → Flow Accumulation
   through `arcpy` from the bundled Python; compare component counts, areas and sinks with item 4 (expected agreement within
   the flat-cell handling). First a 5-minute licence test: `arcpy.CheckOutExtension("Spatial")` must return `CheckedOut`
   outside the application (it reported `Available` today; the GIS pilot earlier failed to initialize arcpy outside Pro, so
   the in-application Python window is the fallback).

### 3.4 Open defects carried (status unchanged by this plan unless noted)

D37 (QA year basis: fixed in QA v4), D38 (negative QA discharge over lakes: open; handled by the lake balance in W7), D39
(report only), D40 (fixed in Stage C v23; re-measure per sheet), D41 (accepted), D42 (judge on plates), D43/D44/D45 (fixed
v8/v10/v11; **re-verified by H3/H4 on the final surface**), D46 (judge on plates), the three ET lone moats (H7 exceptions by
ID), the seam range-front share (reported, not gated), LP's three endorheic basins (H3 by continent), ADQ-132/134/136/137/138
(folded into R117-7, R117-10, R121-2/3).

---

## 4. W2 — Design: the editable scaffold, the ET fjord district, and the outlet designer

### 4.1 Why a scaffold, and where it plugs in

Stage C already writes the per-cell start surface `z_start`, erodibility `k`, channel-initiation area `acc`, uplift `u` and
the upland targets (`upl_mean`, `upl_peak`). Stage D grows from those. Today, inside a fjord district, `z_start` is the
record surface plus 5 km noise, `u` is a smooth Norway-profile coastal ramp times the band profile, and `k` is uniform ±15%.
Uniform forcing on a smooth ramp yields evenly spaced consequent valleys: **the comb is the regime's correct answer to a
structureless question.** Norway's organization comes from inherited structure (Caledonian grain, a long pre-glacial fluvial
network, selective glacial deepening along it). So the design input belongs in `z_start`, `k`, `acc` and a new `valley_seed`
layer — **before** the carve — produced by a new, cheap producer `c1_structural_scaffold_v1` that reads a Stage C field and
writes a derived field (a new generation; Stage D consumes it unchanged). No driver change is needed for E2.

### 4.2 The control schema (versioned JSON; sheet pixel coordinates + physical km; derived rasters are products)

| object | attributes |
|---|---|
| `trunk` | id, polyline (≥ 6 vertices), mouth cell, order, width_left/right(s) at 3+ stations (km), floor_depth(s) below the local upland (m), long-profile knots, process (`fjord_glacial`, `fluvial`, `structural`) |
| `tributary` | id, parent id, junction station on the parent, junction angle, same geometry fields; `hanging: bool` |
| `divide` | id, polyline, crest band (min/max m above the local upland mean), `breaks` (stations where the ridge is cut) |
| `quiet_area` | polygon, detail weight 0–1 (scales `acc` up and start relief down), preserved broad form |
| `focal_form` | polygon, kind (massif, scarp, broad saddle, canyon bend, cirque field, caldera), silhouette notes, allowed deviation |
| `grain` | polygon, one or two strike angles, correlation lengths along/across (km), amplitude (fraction of K, ≤ 0.15; mean-1 by construction) |
| provenance | source ruling or reference card id, author choice id, confidence, seed |

Rasterization (the scaffold producer): trunks and tributaries lower `z_start` along a tapered corridor (depth × a smooth
cross-profile at the given widths; a `valley_seed` float layer records the design depth), raise `k` by ≤ 30% in the corridor
and lower it ≤ 20% on quiet interfluves, set `acc` low in corridors and high in quiet areas, and keep `u` (R125's base and
R94 bands) untouched. Divides raise `z_start` by a fraction of their crest band. Protected cells, water, lones and drawn
ranges are never written. Every raster is seeded in **world coordinates** (sha256 of slug + object id), so a tile extent change
cannot reseed it (H12).

### 4.3 The three layouts for the ET fjord district (ELA_TAREM-FD-1, 1.13 M km², south tip; axis and base per R125)

All three keep R125-1's base (700–2,500 m by the R94 profile along the one straight axis), R125's extent, the drawn
ranges/lones above it, and the coast. They differ only in valley organization. They are generated by a seeded constrained
network growth (mouth seeds on the coast → inland growth under the district polygon, the base profile and a layout-specific
spacing/branching law; Génevaux-style topology, in-house code of ~300 lines, Sonnet 5 build from this spec), then rasterized
and previewed at 2 km with a **5-minute diffusion + stream-power carve** (not the production driver) so the author sees
character, not texture.

| layout | composition (from the Scandinavia cards) | network law [PROPOSED] |
|---|---|---|
| **L1 — few dominant trunks, broad quiet interfluves** (Sognefjord-type) | 4–6 trunks over the district's ~700 km coast, 150–250 km long, 3–6 major tributaries each, hanging side valleys; 40–55% of the upland quiet | mouth spacing 90–160 km (CV 0.4); trunk widths 4–9 km; branching angle 35–70°; tributary spacing 25–60 km |
| **L2 — several unequal glacial systems** (Hardanger/Nordfjord-type) | 10–14 trunks of very unequal length (40–200 km), interrupted ridge continuity, cirque fields at heads, 25–35% quiet | mouth spacing 40–90 km (CV 0.6); length drawn from a heavy-tailed law; two systems share a divide breach |
| **L3 — structural valleys with local grain** | trunks follow two strikes (≈ 30° and 110° to the coast) with dog-leg bends at the intersections; a less organized secondary net; one long interior trough parallel to the coast | grain polygons with strike ±10°; 60% of reach length aligned to a strike; secondary net random |

Each gets: an outline plate (trunks, tributaries, divides, quiet areas, focal forms over the base profile), the 2 km preview
hillshade, the Norway and Scandinavia-card panel at the same footprint, and the measured spacing/branching numbers beside the
reference band. **Recommendation to put first:** L2 (it is what the three Scandinavia images show; L1 is the Sognefjord
corner of that picture; L3 is the alternative if the author wants a tectonic story). The author picks a character; the other
two are kept as the holdout alternatives for W4's "did the choice matter" check. One or two focal forms are proposed on the
plate (a deep trunk reaching 200 km inland; a blocky plateau remnant between two systems).

### 4.4 The build-above allowance (the author's idea, bounded)

Let `z*` be the ruled finished form (R94 bands, R19 variance, the drawn ranges), `B(x)` the net lowering the carve will do.
Today `B` is implicit and huge (`q0 = 0.95` of the way to the peak, transient T = 35–60 Myr, uplift during the run), and a
global fit removes the excess. E3 replaces this with a **measured allowance per process unit** (fjord upland band, range
group, lone cluster, canyon plateau): `z_initial = z* + B̂`, `B̂` estimated from one short same-resolution, same-forcing pilot
on the window (the net lowering field after the run, smoothed at 20 km, masked at coasts, lakes, summits, floors) and frozen.
Then the fit is **small by construction** and its magnitude is gated: **[PROPOSED]** the median |fit correction| on fitted
cells ≤ 15% of local relief and the group scale `r_g` within 0.8–1.25; where a crest/floor/outlet combination is infeasible
the producer reports it instead of clamping. Where deposition dominates (basin floors, fans), `B̂ ≤ 0` and no allowance is
added. Implementation: a driver flag `--upland-allowance <npz>` that replaces the per-type `q0` pre-raise with `z* + B̂`
(null path = v41 bit-exact), a Sonnet 5 patch of the kind the project has made forty times.

### 4.5 The outlet designer (replaces repeated notching; W3-E4)

`l3_outlet_design_v1`, a standalone stage after interiors pass A and before the final integrity:
1. reads the complete inventory of the current surface (H3's producer);
2. for every mountain component ≥ 1,000 km² not exempt by ID: candidate outlet = the lowest col on the component's rim,
   ranked by (col height − floor) + a cost that prefers existing valleys (low `acc`-weighted path cost from the sink to the
   receiving lowland/sea through the existing drainage, Dijkstra on the final surface);
3. the reach is a **graded valley**, not a slot: a concave long profile from the floor band (R123-1) through the col to the
   receiving ground (pace 2–6 m/km, continuous curvature), a cross-section with floor half-width from the drainage area (0.5–3
   km) and walls ≤ 30°, blended into the flanks over 2× the half-width; the fill below the floor band gets the R19 hill
   texture (interiors v11's `--fill-texture`);
4. a **cumulative excavation ledger** per reach (length, max cut, volume) with budgets **[PROPOSED]**: max cut through the
   col ≤ 1,000 m, reach volume ≤ 50 km³, total per sheet ≤ 1% of the sheet's mountain volume; a reach over budget is reported
   with the alternative (the continent's endorheic slot, if free, with its water balance from the pass-2 runoff: P − E over
   the lake area versus inflow; level set so inflow = evaporation);
5. re-runs the inventory; two rounds at most; the remaining list is the report.
The integrity breach stays only for pits ≤ 3 m / < 100 km² (its cap lowered to 30 m), so "cuts > 150 m" become impossible
outside the ledger (H4). Interiors v11's own outlet pass is switched off when this stage runs (its lake, pass and floor
logic stays).

### 4.6 Rivers, planform and cross-section (for W7, designed now so W3 builds toward it)

A directed river graph (nodes: heads, confluences, lake inlets/outlets, mouths; reaches: planform, contributing area, discharge
from the provisional runoff, bed profile, valley width, process class). Beds are solved along the graph from fixed base levels
with smoothly varying grade; the planform meanders inside the valley corridor with curvature and wavelength from local width
and slope (irregular bend sequences, no sine template); widths below the cell are kept as vector attributes. This replaces
Stage F's old-mouth seeding and snapping (the medium package's requirement). Deltas are built from the graph's final mouth
and discharge. The L8 router (`l8_routing_20260924_v16_p2d`) supplies the provisional runoff; the climate loop (R121-5 note)
runs once after the bathymetry.

---

## 5. W3 — Bounded prototypes (windows only; stop rules; no sheet runs)

Each experiment changes one factor against the frozen baseline, on named windows with full contributing context (halo = the
window's catchments, scored core reported separately), with hashes, seeds, parameters, elapsed time and peak memory recorded.
At most three alternatives per mechanism; a mechanism that fails twice with the same visible defect is stopped and re-diagnosed,
not swept.

| id | question | windows | change | decides it |
|---|---|---|---|---|
| E2 | does the designed scaffold remove the district comb at equal forcing? | ET district window (yx 7386,3891; 480 km) + the m1 field | Stage C v23 field → scaffold field (the chosen layout), driver v41 unchanged | spacing CV, branching, orientation histogram, the equal-footprint plate beside Norway; the author's look |
| E2b | does low-amplitude start-relief + grain help the range comb without the band failure? | LP Himalayan window (the F124 site, yx 4142,4059) + the KT fjord comb site (y1873–2044, x561–847) | `grain` objects at ≤ 15% K, mean-1, plus start relief; 2 variants | range mean within ±3% of no-grain; comb score; render |
| E3 | does the bounded allowance keep heights with a small fit? | ET district window + LP Himalayan window | `--upland-allowance` from a 1-pilot B̂, vs. the transient default | fit magnitude gate, class means, crest p99, hypsometry, no new basins |
| E4 | which outlet treatment satisfies H3 with least collateral change? | ET basin (yx 2201,4241; 480 km with its catchment) + one Alturasia basin | outlet designer vs. interiors v11 valley mode | complete inventory after; ledger volumes; long/cross profiles; render |
| E5 | transfer | Kethara district window (holdout, same family); Kal Torith fjord strip (small cell, 0.71 km) | the E2/E3/E4 settings unchanged | the same gates; no retuning |

Cost: each window run is minutes (the fjord window at full T is the long one: the m1 district tile took ~4.5 h for 8.5 M
cells; a 480 km window at 2 km is ~60 k cells → minutes). Builders: Sonnet 5 from this document's specs (scaffold producer,
driver allowance flag, outlet designer, metrics module); runners: Sonnet 5; the integrator reviews every plate and number.
Expected calendar: 3–5 days including the author's layout choice.

---

## 6. W4 — Independent check and holdouts

A fresh Sonnet 5 checker (not the builder) recomputes H1–H9 on the prototype windows with its own code, runs the ArcGIS
Spatial Analyst repeat of the inventory, tests a shifted (+37 px) and a larger-halo (+50%) rerun of the core (core delta ≤ 1
m outside the designed reaches), compares native and 2 km coarse renders, and returns PASS / FAIL / INSUFFICIENT per criterion
with coordinates. It inspects (not scores) hierarchy, confluence continuity, asymmetry, quiet interfluves and repeated patterns
on the plates and lists counterexamples. The integrator saves the report and prepares the author's decision plate.

---

## 7. W5 — The ET pilot (m4) on chain v4, promotion, and W6 — the ten sheets

**Chain v4** (`c1_s12_medium_chain_v4.py`) = v3 plus: the scaffold stage after Stage C on the fjord sheets (and the grain
objects where W3 adopted them); `--upland-allowance` if E3 passed; the outlet designer between interiors A and the final
integrity (interiors B/B2 outlet passes off); the integrity cap 30 m; renderer v3 plates; `COMPLETE.json` per stage
(`schema, generation_id, status, input_hashes, code_hashes, parameters, seeds, output_hashes, shape/dtype/units,
completed_stages, final_surface_hash, acceptance_state`) written to a temp name and renamed atomically; a stage is reused
only if its record validates against the current inputs; infrastructure retries ≤ 2 for exceptions that left no output,
never for a red gate; **the final acceptance stage last**. Tiles whose dependency hash is unchanged resume from the archived
F80 tiles (driver v35 tile plan) — the district tiles and any tile the scaffold or grain touched re-grow.

Pilot m4: launched detached (PowerShell `Start-Process`, logs to `logs/`), ~4–5 h, from a fresh work root. Review: the
acceptance record, the stage ladder, the like-for-like plates, the author's one-page decision. Promotion only on a green
acceptance record **and** the author's recorded yes; the pointer in the manifest names the record hash.

W6: Kal Ushar, Polnaria, Karas Guran, Arisca-Ulthwain, Alturasia (after the ALTB mask is tracked), Kethara, LP, Sironia, Kal
Torith, Maris — one at a time, archived and registered per sheet, the acceptance record per sheet, stop at the first new hard
failure or repeated artificial pattern with a bounded remedy (no retuning in flight). The fjord-district tiles are the long
poles (pre-flight hours corrected from m4: LP ~18, KT ~16, Maris ~13, Sironia ~13 tile-hours).

---

## 8. W7 — The remaining ruled sequence

1. **Fjords carved to the sea** (R117-1 at R120-1): install `l3_fjord_extension_v1` from the archive (sha 4512ca9b…, tracked),
   run per fjord sheet on the accepted medium surface; the new districts take 1,500 km² (ET) / 500 km² (KT, Maris, Sironia)
   **[PROPOSED, R120-1 impl]**; the vector ledger carries the U profile and the 100 m shore transition; H10 gates; plates per
   R117-2 beside Norway at equal footprint. Expect "dozens to low hundreds" (F98: 252 at the old districts).
2. **Rivers re-derived from the terrain** (R121-5; §4.6): `l3_rivers_terrain_v1` with the provisional pass-2 runoff; KG ≥ 2;
   complete mouth/branch records; the `coastal_dependency_ledger.json` the bathymetry package expects.
3. **Stitch b2** (lib v2, `cearoi_world_stitch_lib_v2.py`): fjords connected, mouths final, the canon land figure re-measured.
4. **Bathymetry** B-0…B-7 (`ChatGPT/bathymetry_creation_instructions_20260925/`, the 1 Oct handoff): unchanged plan; B-0 binds b2.
5. **GIS conversion** (the author's plan, Codex's track; `CEAROI_GIS_CODEX_HANDOFF_2026-10-03.md`): consumes the accepted
   stitch + bathymetry. Nothing here changes it; the GeoTIFF exporter is reused earlier (§3.3 item 7) as a checker input only.
6. **One combined climate pass** (R121-5 note): aggregate to the 65 km grid; L4 → L7 with the pending wind/pass-3 items; L8 on
   the eleven sheets; river adjustments only at thresholds; endorheic balances (R117-9) re-checked.
7. Final layers, the 32k/8k renders, the tuning loop.

---

## 9. Tools, data and installs (nothing installed by this plan; R119-2)

**Use as-is (installed):** the project Python stack; **ArcGIS Pro 3.7** (Spatial Analyst for Fill / Sink / Watershed / Flow
Direction D8–MFD–DINF / Flow Accumulation / Focal Statistics as the *independent* hydrology and morphometry check; its bundled
GDAL 3.12 for GeoTIFF/VRT/`gdaldem`/`gdal_contour`; the Pro map view for the author's inspection of any sheet at native
resolution); the GIS pilot venv's rasterio/pyproj for exports; Blender for optional 3D previews of a layout.

**Requested installs (ask first; all free):**
| what | why | size / source |
|---|---|---|
| `scikit-image` and `shapely` into the project Python (pip wheels) | scaffold rasterization (polyline buffering, distance fields, skeletonize), marching-squares contours for the vector ledger; also needed by the GIS handoff's Phase 4 | ~60 MB, PyPI |
| **WhiteboxTools open-core** (MIT; `whitebox` pip package downloads the binary, or the standalone exe) | a second independent hydrology/geomorphometry engine: least-cost breaching vs. our notch, `FillDepressions`, stream order, hypsometry, geomorphons; scriptable from Python; no licence dependency | ~30 MB, whiteboxgeo.com / PyPI |
| QGIS LTR (optional) | free desktop viewer for the author and Codex if ArcGIS is not at hand; the GIS handoff already names a QGIS acceptance step | ~1.2 GB, qgis.org |
| ETOPO 2022 15″ **bedrock and surface** windows (R117-5 already approved ~430 MB; re-stated because it was not done) | the missing families (Rockies, PNW, Serengeti, Kilimanjaro, Kenya rift, Great Lakes land, Greenland *bedrock* — the bedrock product gives sub-ice topography without a BedMachine account) | ~0.5 GB via the existing OPeNDAP producer `c1_etopo_windows_v1` with a new window list |
| USGS 3DEP 1/3″ crops (Grand Canyon reach, one Rockies subrange) and Copernicus GLO-30 crops (Kilimanjaro, Serengeti) | fine-structure cards (cross-sections, inner gorge, cirque scale) where 30″ cannot resolve them; aggregated to the production step for fair tests | 0.1–0.3 GB each, TNM API / AWS open data, no account |
| **Not requested:** World Machine, Gaea, Houdini, Landlab, Fastscape, eSCAPE | the in-house engine is calibrated and fast; an external editor is a one-tile round-trip trial only if the author wants to draw valleys in a GUI after seeing L1–L3 (then Gaea Community or World Machine Basic, one trial, not a migration) | — |

**Standards applied:** CF-style metadata in every `COMPLETE.json` (units, datum, cell convention, bed vs. water surface);
ISO 19157 quality elements as the headings of the acceptance record (completeness, logical consistency, positional/thematic
accuracy, lineage); conservative aggregation for every Earth comparison; the custom sphere CRS (10,512,070 m), never WGS84;
Polnaria on its azeq frame.

---

## 10. Who does what (R118), and the process contract

| role | model | does | never |
|---|---|---|---|
| integrator | this session (Fable 5.1) | designs, writes specs and ≤ 60-line patches, reviews every plate and number, edits root files, promotes | runs > 1.5 h in the foreground; adopts a lever on one metric |
| builder | `cearoi-runner-sonnet5` (Sonnet 5, pinned) | one producer per brief from a written spec (≤ 400 lines each): scaffold producer, network growth, metrics module, outlet designer, acceptance producer, chain v4, renderer install, driver allowance flag, continent IDs | edits existing scripts; installs; decides calibration |
| runner / checker | `cearoi-runner-sonnet5` (fresh agent per task) | runbooks; independent checks with own code; the ArcGIS repeat | ratifies; relaxes a gate |
| bookkeeping | `cearoi-runner-haiku` | provenance extraction, registry refresh, hash manifests for the archive moves | run-and-compare claims without the integrator verifying the outputs |
| Opus 4.8 | — | **not requested by this plan** | — |

Process rules carried from the handoff §7 (now part of every brief): look at the real output at sheet scale before adopting a
fix; gate every producer on what it must not change; whole-chain on one sheet before trusting windows; two missed builder
rounds → the integrator diagnoses; verify runner claims against files; launch long runs detached; one heavy tracked run at a
time; at most two concurrent agents; fresh scoped agents with tight briefs; plates self-checked against R117-2 before the
author sees them; no plate that mostly shows known defects; preserve everything (the move policy is in the triage document).

---

## 11. Schedule and cost (estimates; the measured anchors are in parentheses)

| package | wall time | compute | agent cost driver |
|---|---|---|---|
| W0 | done in this session | read-only | — |
| W1 | 2–3 days | minutes per sheet (ET inventory ~2–5 min); ETOPO fetch ~1 h; ArcGIS repeat ~30 min | 4 Sonnet builds (acceptance producer, renderer v2 plates, metrics, continent IDs), 3 runner tasks |
| W2 | 1–2 days + the author's choice | minutes per layout preview | 1 Sonnet build (network growth + scaffold producer); the integrator's specs and plates |
| W3 | 3–5 days | window runs: minutes to ≤ 1 h each (district window at full T ≤ 1 h) | 2 Sonnet builds (allowance flag, outlet designer), 4–6 runner tasks |
| W4 | 1–2 days | the same windows + ArcGIS | 1 Sonnet checker |
| W5 | 1 day | ET m4: 4–5 h (m1 Stage D 9,119 s; the district tile ~4.5 h) | 1 runner, the integrator's review, the author's decision |
| W6 | 4–5 days serial | ~84 tile-hours + ~1 h/sheet downstream (pre-flight table, corrected by m4) | 1 runner per sheet, 1 checker per sheet |
| W7.1–3 | 2–3 days | fjord extension minutes per sheet; rivers ~15 min per sheet; stitch b2 ~2 h (b1: 67 min + replay) | 2 Sonnet builds (rivers stage, ledger), runners |
| W7.4 bathymetry | its own package (B-0…B-7) | per that handoff | per that handoff |
| W7.6 climate | 1–2 days | L4–L7 at 65 km: hours; L8 ×11: ~hours | runners |

Nothing in W1–W4 costs more than an hour of CPU at a time. The first expensive step is W5, and it runs only after W4's
report and the author's layout choice.

---

## 12. Decisions needed from the author (concrete, each answerable in a word)

1. **The ET district character:** L1 / L2 / L3 (after the W2 plates; recommendation L2). The same choice, or a per-district
   choice, for the other eight districts before W6.
2. **Installs (§9):** scikit-image + shapely; WhiteboxTools; QGIS (optional); the ETOPO 15″ bedrock/surface windows (re-confirm
   R117-5); the 3DEP/Copernicus crops.
3. **The endorheic slots per continent** once the continent-ID map and the inventory name the candidates (W1 plate).
4. **The fjord thresholds for the new districts** (ET 1,500 km²; KT/Maris/Sironia 500 km²) — a confirmation of the R120-1
   implementation note.
5. **Whether an external terrain editor trial is wanted** after seeing L1–L3 (default: no).

---

## 13. Self-review of this plan (what I checked before presenting it)

- Every ruling the plan touches is cited and none is overridden: R94/R125 (base and axis untouched), R117-1/R120-1 (fjord
  rule and scale), R117-7/9 (passes, outlets, one endorheic per continent), R121-2/R123-1/R124 (interiors), R118 (models),
  R119-2 (installs), R120-2 (order), R122 (comb oddities excluded from every repair), R123-3 (Farhold exempt).
- The audit's A1–A12 each map to a package (§1.2) and to a gate in §2.
- No step asks the author to approve an unfinished design: W2 brings three finished layouts; W5 brings a runbook.
- No expensive compute precedes a window proof; the first sheet run is the ET pilot after W4.
- The two known duplicate-work traps are closed: the fjord extension and renderer v3 are installed from the archive, not
  rebuilt; E1 (bands) is not repeated.
- Risks I cannot remove by planning: (a) the scaffold may improve organization and still look designed at 2 km — the
  Norway-side comparison and the author's eye decide, and L1–L3 give a real alternative if one fails; (b) the allowance B̂
  may vary by site more than one pilot captures — the fit gate catches it and E3 has a stop rule; (c) arcpy may not check
  out Spatial Analyst outside the application — the in-app Python window is the proven fallback; (d) host crashes — every
  chain stage is atomic and resumable.
