# Cëaroi GIS export handoff — 2026-10-02

**Read this file alone; it is self-contained for a cold session.** It does not touch, block, or
depend on the S12 terrain build (bathymetry/medium update track in `AGENTS.md`). This is a
parallel tooling project: turn Cëaroi's modeling arrays into standard GIS formats (GeoTIFF +
vector feature classes) that ArcGIS Pro, QGIS, rasterio/xarray-based climate code, and (if
wanted later) external 3D tools can all read natively, without going through this project's
bespoke Python transform classes. The in-project 3-D globe artifact (S11-0 §5, ADQ-58/59) is one
possible downstream consumer but not the only one — build generically.

**A stitched world (land) array and bathymetry will exist by the time this runs**, alongside the
current per-sheet (per-continent) data — built by the S12 track, independently of this handoff.
Do not wait on a specific generation tag; resolve "current" at execution time (Phase 0).

---

## Phase 0 — Resolve current inputs (do this first, every time this handoff is picked up)

Do NOT hardcode generation tags from this document (e.g. `20261001_b1`) as "the" source — by
design, newer ones will exist. Resolve freshly each run:

1. Read the latest `v3_new_world/modeling/registry/GENERATION_REGISTRY_*.json` (highest date/version
   suffix) and its `current_freezes[]` list.
2. Identify the current **world stitch + bathymetry** generation (land+sea elevation on the
   `master` or `map32k` grid — see Phase 1) and the current **per-sheet elevation** generation for
   each of the 11 sheets (`drainage_integrity_*_<slug>/<slug>_elev_integrity.npy`).
3. Pull each one's `grid_and_datum.json` (stitch) or `candidate_transform.json` (per-sheet) —
   confirm schema `cearoi_grid_and_datum_v1` / `NativeTransform` hasn't changed shape. If it has,
   stop and reconcile against Phase 1 below before continuing.
4. Record every path + sha256 actually used in a `PROVENANCE.json` for this handoff's own output,
   per this project's standing preservation convention — this tooling output must be traceable
   like any other generation.

**Install precondition:** `rasterio`, `pyproj`, `shapely`, `scikit-image`, and `geopandas`/`fiona`
are **not installed** in the project Python environment as of this writing (verified by import
check). Installing them goes through this project's standing compute/install policy
(`AUTHOR_RULINGS_2026-09-19_R15.md`) — confirm before installing, same as any other new
dependency (cf. numba 0.67.0 in the S10 record).

---

## Phase 1 — Adopt the existing CRS and grids (do not re-derive)

**Key finding: this is already built.** The world-stitch pipeline already defines the exact CRS
and three ready-made global grids with computed geotransforms, in
`v3_new_world/modeling/intermediates/rf1/world_master_<tag>/grid_and_datum.json`
(schema `cearoi_grid_and_datum_v1`):

- **CRS**: custom planetary geographic, sphere radius **10,512.07 km** (`radius_km`), **not**
  EPSG:4326. `km_per_deg = 183.47023...`.
- **Convention**: north-up, pixel-as-area, half-pixel-centered, row 0 at +84.375°, column 0 at
  0°E, longitude wraps with no duplicate column.
- **Three grids**, each with a ready GDAL-style `corner_geotransform`:
  - `physics65` — 481×1024, ~64 km/px (the coarse climate/EBM grid).
  - `map32k` — 15,360×32,768, ~2.02 km/px (the planned world-mosaic resolution, S11 ADQ-57).
  - `master` — 43,766×93,368, ~0.71 km/px, 1,012 tiles (the stitch's own working resolution).
- **Pole handling (already correct — do not re-truncate)**: ±84.375° is a *grid boundary*, not a
  data limit (`caps` field). North of it: no real terrain exists (an off-grid stat record only —
  genuine gap, not ocean-by-default). South of it: Polnaria's real elevation exists **natively**,
  outside this grid entirely, at full native resolution with its own per-pixel lat/lon —
  `polnaria_elev_native.npy` + sidecar (R6-2). See `cearoi-polar-truncation` memory for why this
  matters and must not regress.

**Action:** build a tiny adapter module that reads `grid_and_datum.json` and exposes, for a chosen
grid (`master` or `map32k`), a `pyproj`/WKT-compatible custom CRS string and the GDAL geotransform
directly — no new projection math. Validate by round-tripping a handful of known points through
both the adapter and the project's own `cearoi_metric_v1.py` functions; they must agree exactly
(these are the same numbers, just re-expressed).

**Polnaria's native field** needs its own CRS separately: an azimuthal-equidistant definition on
the same sphere, fitted the way `PolnariaAzeq` (`cearoi_native_geom_v1.py`) already does. Validate
the same way — round-trip known points against the existing class.

**Acceptance for Phase 1:** adapter's CRS+geotransform reproduces at least 20 sampled points
(spread across sheets) within 1 meter of `cearoi_metric_v1.py`'s own lat/lon for the same pixel.
Record the check script and its output as this phase's deliverable.

---

## Phase 2 — Per-sheet placement: consume, don't re-derive

**Also already built**, for the *base land stitch*:
`v3_new_world/modeling/intermediates/rf1/world_master_<tag>/stitch_input_manifest.json` records,
per sheet: the exact elevation array path+hash, partition array path+hash, and the
`NativeTransform` affine registration (`candidate_transform.json`) already used to place it on the
`master` grid, plus `native_step_km` (the sheet's real native resolution — several sheets are
finer than master's uniform 0.71 km/px, e.g. Maris 0.40 km/px, Sironia 0.55 km/px).

`world_master_<tag>/source_ownership.json` gives the per-pixel owner (which sheet, or ocean/no-
source) at master-grid resolution, with overlap/tie-break rules already resolved — useful for
seam handling in Phase 4 (vectorization) without recomputing it.

**Action:** for each sheet, read its entry from the current stitch's `stitch_input_manifest.json`
directly. Only fall back to re-deriving from `candidate_transform.json` + `NativeTransform`
yourself if a sheet is *not* covered by the current stitch manifest (e.g. it was updated since the
last stitch run) — in that case, re-run the same transform class, don't invent a new method.

**Decision carried into Phase 3:** the stitched `master`/`map32k` mosaic (uniform, seamless, will
carry bathymetry) is the **authoritative base layer**. Per-sheet native arrays are **optional
higher-detail insets**, used only where a sheet's native resolution is finer than the mosaic's
(check each sheet's `native_step_km` against the target grid's km/px).

**Acceptance for Phase 2:** every one of the 11 sheets + Polnaria has a resolved source (manifest
entry or freshly-derived transform) with a recorded path+hash before Phase 3 starts.

---

## Phase 3 — Convert to GeoTIFF

1. **Primary deliverable — the stitched world mosaic.** Take the current world stitch + bathymetry
   array (resolved in Phase 0) on the `master` or `map32k` grid, write one GeoTIFF using that
   grid's CRS + geotransform from Phase 1. float32, explicit nodata, band description stating units
   (meters, positive up, sea-level datum) and whether bathymetry is merged into the same band or a
   separate one — confirm which from the current stitch's own documentation before assuming.
2. **Secondary — per-sheet native insets**, only for sheets where native resolution beats the
   mosaic's (Phase 2 decision). One GeoTIFF per such sheet, CRS/geotransform from its
   `NativeTransform` entry re-expressed per Phase 1's adapter pattern, at native resolution, in the
   *same* CRS family as the mosaic so they overlay correctly.
3. **Polnaria** gets its own GeoTIFF in its own aeqd CRS (Phase 1) — do not force it onto the
   equirectangular grid; that is exactly the resolution loss R6-2 exists to avoid.
4. No physical stitch of insets into the mosaic — build a GDAL VRT so tools see one logical layer
   without duplicating data or resampling the mosaic's own resolution.

**Acceptance for Phase 3:** each GeoTIFF opens in `rasterio`/QGIS with correct extent and CRS;
spot-check 5 known-coordinate points per file against source array values; VRT renders all layers
in one view with correct relative placement (no visible seam offset at sheet boundaries).

---

## Phase 4 — Vectorize classified/linear layers

**Depends on Phase 1 (CRS) at minimum; easiest once Phase 3's rasters exist.**

Inputs: per-sheet partition arrays (`cls`, `valley_id`, `corridor_id`, `lake_id`, `land_final` —
see `stitch_input_manifest.json`'s `partition` block for the field list and class codes) and
`source_ownership.json` for sheet seams.

1. **Trace boundaries with sub-pixel contours**, not naive `gdal_polygonize`/`rasterio.features.
   shapes` — those give pixel-staircase edges. Use `skimage.measure.find_contours` on a smoothed
   class boundary (or equivalent marching-squares approach) so coastlines/range outlines come out
   as natural curves.
2. **Simplify with a tolerance tied to the sheet's actual cell size** (Douglas-Peucker or similar),
   not an eyeballed constant.
3. **Trace linear features (passes, drainage) separately** via skeletonization/centerline
   extraction — they are 1-cell-wide paths, not area boundaries, and boundary-tracing will not
   produce usable lines for them.
4. **Merge per-sheet vectors into one feature class per theme** (coastline, range outlines, lakes,
   passes, drainage) in the Phase 1 CRS, resolving seams using `source_ownership.json`'s
   already-settled tie-breaks rather than re-deciding them.
5. **Scale handling:** keep one high-fidelity vector source per theme; rely on the consuming tool's
   own generalization (ArcGIS representations / minimum display scale) for scale-dependent
   rendering rather than maintaining multiple fixed-tolerance copies.

**Start with coastline + range outlines** (the two themes that matter most for "the map scales
cleanly"); lakes/passes/drainage are follow-on themes once that's proven.

**Acceptance for Phase 4:** coastline vector, viewed at both whole-world and single-sheet zoom,
shows no pixel-staircasing and no visible simplification artifacts at either scale; seam check
against `source_ownership.json` shows no gaps/overlaps at sheet boundaries.

---

## Phase 5 — Hook up consumers

- **ArcGIS Pro:** load the Phase 3 GeoTIFFs/VRT and Phase 4 feature classes directly; import the
  custom CRS via WKT if ArcGIS's PROJ-string import is finicky.
- **In-project 3-D globe artifact:** sample Phase 3 rasters via `rasterio`/GDAL instead of the
  hand-rolled transform math, once this exists — simplifies that artifact's own data path.
- **External 3D tools** (Blender/Unity/World Machine, etc., if later wanted): standard
  georeferenced heightmaps from Phase 3 are directly importable by most terrain plugins.
- **Climate/weather-style reuse:** this is the actual motivating payoff — once elevation+bathymetry
  is a real CRS+array, `rioxarray`/`MetPy`-style tooling applies unmodified at Cëaroi's scale.

---

## Explicitly deferred / not in scope here

- Rebuilding or second-guessing the S12 bathymetry/medium-update recipe itself — this handoff only
  *consumes* whatever that track produces as current.
- A from-scratch global mosaic beyond what the stitch pipeline already builds.
- Full-detail Polnaria reconciliation with the main grid beyond keeping it as a separate correctly-
  placed inset (Phase 3).

## Open items for the author (do not resolve unilaterally)

- North-pole terrain: no authored data exists there at all. This handoff carries it as explicit
  nodata; whether to ever author it is the author's call, not a side effect of this tooling work.
- Whether bathymetry will be merged into the same elevation band as land in the current stitch, or
  kept as a separate band — confirm against whatever the current stitch generation's own docs say
  (Phase 0) rather than assuming either way.

## Model/agent note

This is general GIS tooling work (format conversion, CRS plumbing), separate from the S12 terrain-
generation pipeline's own Opus/Sonnet division of labor (`AGENTS.md` R115-4/R117/R118; see
`cearoi-work-division` memory). That division governs terrain *design* decisions inside the S12
track; it does not automatically extend to this handoff. Use ordinary engineering judgment on
tooling/model choice here unless the author says otherwise.
