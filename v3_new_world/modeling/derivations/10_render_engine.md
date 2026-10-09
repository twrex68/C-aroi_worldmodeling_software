# 10 — Cëaroi high-detail relief rendering engine (v2.1.0, 2026-09-16)

> **Author decisions 2026-09-16:** house style = **C, Survey Atlas (Swiss relief)** (A, B kept as alternates).
> Coast wiggle ruling = **somewhere between** → `coast_smooth_px` 3.5 map px (~15 mi), `coast_noise_amp` 30.
> v1 (single-file `engine.py`) is archived in `modeling/render/_archive_v1/`; its sample renders are in
> `layers/renders/hires/` and `_pre-rerun/`.

Scripts (`v3_new_world/modeling/render/`): `core.py` (config, window, sampling, noise, filters, cache),
`terrain.py` (terrain stage), `hydrology.py` (drainage + L8 contract), `styles.py` (style stage),
`render.py` (CLI), `validate.py` (self-tests). Dependencies: numpy, opencv-python, Pillow only.

```
python render.py --selftest                                   # 7 unit-test groups, no project data
python render.py                                              # house style C, lp_heart, 3200 px
python render.py --region lp --width 8192 --time-budget 150   # 8K sheet; exit code 3 = checkpointed, re-run to continue
python render.py --region 120,190,20,62 --width 4096 --styles AC --png
python render.py --export-drainage                            # provisional drainage for later L8 comparison
python render.py --write-l8-template                          # example L8 contract (labelled TEMPLATE)
```
Outputs: `layers/renders/hires/<region>_style<X>_<W>_v<engine>.jpg` (+`.png` with `--png`) + `.json`
sidecar (`_meta`, pass report, stats, terrain key). An existing file of the same name is moved to
`_pre-rerun/` first (backup-before-overwrite).

## 1. Physical target

A render, not a model layer. The L3 DEM (1024×481, ~64 km cells) becomes a 1–4 km/px shaded-relief
picture **without changing the model at the scale the model resolves**. Sub-grid detail is licence
(master prompt §3); position and existence of features are not. Nothing that interacts with terrain is
invented here (bug-list #9): coast = drawn map; ranges/foothills/lakes/Riftlands/passes = L2/L3 masks;
heights = L3; rivers = L8 when it exists.

## 2. What v2 changed and why

| Request | Change | Evidence |
|---|---|---|
| Preserve narrow passes | (1) within 2 DEM cells of each L2/L3 pass the macro relief blends back to the **unblurred** L3 field, so the gap and its flanks keep their drawn shape; (2) cone ceiling `E ≤ col + 55 m/km·max(0, r − 22 km)` out to 90 km; (3) core floor `col − 150 m` (model col height honoured); (4) core excluded from valley incision (no river cut through a col). Per-pass report: `preserved` (core ≤ col+50 m after all stages) and `flanked` (ground ≥ col+200 m within 2.5 cells). | lp_heart 3200: **8/8 preserved, 8/8 flanked** (v1 had no protection; pass 58 core had been smoothed 440 m below its col and read as a knob) |
| Feedback from a future hydrology layer | `hydrology.py` L8 **render contract** (below). Auto-detected; rivers, lake levels, endorheic sinks and runoff come from L8 when present. Pysheds D8 grids are vectorised by the renderer. Provisional mode now weights routing by L6 precipitation. `--export-drainage` writes the provisional network (flagged NOT CANON) for comparison once L8 exists. | self-tests: vector contract + D8 grid vectorisation; synthetic contract render |
| Run efficiently | Strip tiling of every full-resolution stage, memory-mapped arrays, multiresolution depression fill, O(N log N) accumulation, pooled large-sigma blurs, resumable checkpoints with `--time-budget`, cache keyed on config + input mtimes + engine source hash | lp_heart 3200 locally: **peak 0.96 GB** (v1: 3.46 GB, could not run locally); terrain ≈ 2.5 min, style C ≈ 20 s |

## 3. Method

| Stage | What it does |
|---|---|
| G1 coast (strips) | drawn flat no-grid world map, B−R>15 = water, blur 3.5 map px, threshold perturbed by sphere fBm (fractal coast) |
| G2 water | connected components: water mostly inside the dilated L3 lake mask (∪ L8 lake_mask) → lake; specks < (160 km)² outside it → land (mountain-stamp shadows). 360° windows join components across the seam. Half-res distance-to-sea/land. Passes located. |
| S1 land (strips, 64 px margin) | macro = L3 blurred 1.25 cells; envelope = dilated L3 blurred 1 cell; ridged multifractal **mean-preserving** against a coarse band-pass reference; **fixed ridged normalisation from 200k random sphere points** (v1 normalised per window — two crops of one range got different heights: fixed); rolling/fine fBm; 5 octaves slope-aligned gullies (absolute pixel lattice → strip-invariant); ceiling = DEM max; Riftlands at model value |
| P passes | notch, floor, carve-protection (above) |
| H1 fill | half res; Planchon–Darboux, noise-modulated ε, **multiresolution upper-bound start** (max-pooled coarse fill + 2 coarse-ε margin — proven equal to single-level in tests), checkpointable |
| H2 routing | D8 (wraps on 360°), Kahn-peel accumulation weighted by L6 precip (or L8 runoff_mm), river segments with meander jitter and 4-pass Chaikin smoothing; two-scale incision field |
| H3 incision (strips) | `E = E_s1 − max(carve,0)` (idempotent; cubic undershoot clipped) |
| H4 rivers + lakes | anti-aliased polylines at full res; lake surfaces = L8 level or 8th percentile of shoreline |
| S2 ocean (strips) | shelf from true coast distance with noise-varied width, blended into L3 bathymetry beyond 60–220 km; shelf cap skipped where L3 is deeper than −1500 m (**keeps arc trenches beside coasts** — v1 erased them); abyssal hills; slope canyons |
| Style (strips) | per-style margin from its largest filter reach / cast-shadow length; 360° windows wrap-padded; resumable RGB buffer keyed by style source + options |

## 4. L8 render contract

`v3_new_world/modeling/hydrology/l8_render_contract.npz` (or `--l8 path`). Global equirectangular grids in
the v3 frame. Required: `frame="v3eq:LAT_TOP=84.375:LAT_SPAN=168.75"`, `_meta`. Optional:

| key | type | use |
|---|---|---|
| `rivers_lonlat` + `rivers_q` (+`rivers_q_units` m3s/km2) | polylines upstream→downstream | drawn directly, width from discharge; valley incision along them |
| `flowdir_d8` + `discharge_m3s` or `acc_km2` | pysheds D8 grid (N=64 NE=128 E=1 SE=2 S=4 SW=8 W=16 NW=32) | vectorised by the renderer (matches the planned pysheds + Budyko–Fu L8 build) |
| `strahler` | int grid | ordering (reserved) |
| `lake_mask`, `lake_level_m` | grids | added to drawn lakes (drawn lakes are canon and always kept); levels used |
| `endorheic_mask`, `playa_mask`, `wetland_mask` | grids | interior sinks allowed; styles may tint |
| `runoff_mm` | grid | routing weights if no rivers supplied |

Priority: vectors > D8 grid > runoff weights > provisional (L6 precip). Changing the contract file
changes the cache key, so renders re-derive (no inherited fields).

## 5. Constants (all in `core.CONFIG`; the cache key hashes them)

| Constant | Value | Basis | Sensitivity |
|---|---|---|---|
| coast_smooth_px / coast_noise_amp | 3.5 px / 30 | author ruling | lower → scalloped coasts; higher → headlands soften |
| speck_km | 160 | stamp-shadow blobs measured on lp | lower → false tarns in ranges |
| macro_sigma_cells / env_sigma_cells | 1.25 / 1.0 | removes single-stamp stipple | higher → ranges merge (passes now protected regardless) |
| ridged base/oct/gain/exp | 420 km / 9 / 0.52 / 1.35 | range-scale ridge spacing | |
| mtn_amp / mtn_bias / foothill_floor | 1.25 / 0.12 / 0.45 | crests reach envelope; isolated foothills stay low | higher → "bubble" hills |
| gully base / octaves / amp | 26 km / 5 / 2.8 % | 1–3 km/px DEM hillshade look | higher → "spiky fuzz" |
| pass_core / influence / flank slope / floor | 22 km / 90 km / 55 m/km / 150 m | sub-grid licence; col height from L3 | see §7 |
| pass_sharpen_cells / pass_flank_check_cells | 2.0 / 2.5 | L3 flank crests sit 1–3 cells from the col | |
| river_thr | max(2500 km², 450 px²) runoff-weighted | legibility | |
| carve_small / carve_big | (2.0, 10 m, 0.05) / (3.3, 30 m, 0.16) on log10 area and relief | | deeper → canyon look |
| shelf km / depth / blend / cap-above | 160 / 170 m / 60–220 km / −1500 m | Madeline James shelf variation | |
| abyss / canyon amp | 140+70 m / 60 m | Roll for Fantasy abyssal plains | |
| strip_rows / margin | 768 / 64 (aligned to 64) | memory knob | smaller → less RAM, same result (tested bit-identical) |
| lapse (style A only) | 6.5 K/km | **unverified for Cëaroi air (flag)** | ±600 m snowline per ±1 K/km |

## 6. Verification performed

- `validate.py` 7/7: multires fill == single-level fill (max diff 0) and no interior pits; accumulation == naive
  topological sum; pooled blur strips == full; fBm strips == full; up_rows partial == full; L8 vector contract;
  L8 D8-grid vectorisation; pass notch on a synthetic ridge.
- Resumed build (checkpointed twice by a 6 s budget) **bit-identical** to an uninterrupted build (E and final JPEG).
- strip_rows 128 vs 768: **bit-identical** terrain and image (no seams).
- World 1600 px render: seam handling on; 41/50 passes preserved at 41 km/px before the ≥1.5 px core fix
  (cores < 1 px were unmeasurable) — fixed.
- Independent code review (subagent): found 360° seam drainage, export-drainage skipped on cache hit,
  unbounded per-pass work at extreme zoom — all three fixed. Also found in-session: cubic undershoot raising
  ground above the ceiling (8424.3 m) — fixed; stale caches after code edits — cache key now hashes source.
- Visual check of the local lp_heart 3200 render found a style-C defect carried over from v1: the Riftlands (−250 m land)
  filled solid brown because a "0 m contour" was drawn on every pixel near sea level — contours now start above 200–300 m.
  (The v1 sample's brown "mushroom" blob was the same bug, not terrain.)

## 7. Open items (need the author)

1. **L3 seam at lon 0/360:** the L3 bathymetry does not wrap — median 525 m jump between DEM columns 0 and 1023
   in open ocean (adjacent columns differ by ~4–10 m). World renders show a faint N–S line there. Fix belongs in
   L3 (wrap-consistent noise), not the renderer.
2. **Riftlands:** DEM −250 m with Sil pits to −2,120 m vs `CEAROI_L3_TOPOGRAPHY.md` "flat 450 m" (unchanged). Consequence in the render: provisional drainage fills the basin and drains it through its rim; if −250 m is right it should be endorheic (L8 `endorheic_mask` would make it a sink).
3. **Work-directory disk use:** each cached region keeps `_work/` intermediates (fill surface, receivers, runoff
   accumulation, carve field) — 268 MB total for a 3200 px region, ~1.7 GB estimated at 8K. Kept per the data
   preservation rule; pruning is the author's call.
4. 9 of 59 passes sit on water in the drawn world map (skipped and reported).

## 8. Known limitations

- Rivers are provisional until L8 (every caption says so); lakes don't trace outflows.
- Style A's land cover samples 256×120 Köppen: boundaries are warped but coarse.
- Gully lattice is continuous across the 360° seam only because cell sizes are snapped to divide the width.
- L8 polyline drawing loops in Python (~1 µs/segment; ~1 s per million segments).

## 9. Cost at 8K (estimate, not yet run)

8192 px wide continent sheet ≈ 6.6× the 3200 px pixels: terrain ≈ 15–20 min on the author's machine
(checkpointed in ≤150 s calls), style C ≈ 2 min, peak memory ≈ 1.5 GB estimated (use `--strip-rows 512`
if needed). World sheet 8192×3848 ≈ 3× the 3200 px region.

## 10. Reproducibility

Deterministic (seed 7, fixed hashes, fixed ridged statistics). Cache key = engine version + source hash +
CONFIG + bounds/width + input size/mtime (L3, masks, climate, drawn map, L8 contract).
