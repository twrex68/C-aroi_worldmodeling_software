# Finite spherical cell areas

Recorded 10 October 2026. The reusable [cell-area operator](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/cell_area.py>) integrates complete registered raster footprints on the explicitly supplied world's sphere. It supports rotated, sheared and reflected degree-affine cells and the fitted south-polar grid. It reports an area and numerical enclosure, and refuses an unmet error tolerance. The [current handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_FINITE_CELL_AREAS.md>) records delivery evidence and the next integration work.

This removes a prerequisite for independently counted basin and lake budgets. It does not compute a catchment mask, infer coastline fractions, choose terrain, or prove a real water budget. The original `GeographicGrid.cell_area_m2` remains the narrower axis-aligned method; callers must explicitly select the new operator. `FittedSouthPolarGrid.local_metric` remains infinitesimal and must not substitute for a finite footprint.

## Geometry and equations

The area is horizontal spherical area in m². It excludes terrain-slope surface area, ellipsoids and variable-radius surfaces. A cell's edges follow its declared coordinate transform. A degree-affine rectangle maps to coordinate-linear edges; joining just its four corners with great-circle arcs describes a different boundary.

For latitude φ and longitude λ in radians, use `dA = R² cos(φ) dλ dφ`. Let `J` be the affine derivative from unit column/row to λ/φ, and let `a` and `b` be its latitude column/row increments. Integrating over the centered unit square gives:

```text
A = R² |det J| cos(φ_center) sinc(a/2) sinc(b/2)
sinc(x) = sin(x)/x, with sinc(0)=1
```

This is our derivation from the spherical area element. Coefficient ordering and half-pixel conventions follow the [GDAL geotransform documentation](https://gdal.org/en/stable/tutorials/geotransforms_tut.html). Near a pole, the implementation evaluates `cos(φ_center)` as `θ sinc(θ)`, where `θ = π/2 − |φ_center|`, avoiding cancellation in a library cosine of nearly π/2. Input affine latitude, determinant and scale expressions first use exact rational representations of the supplied binary floats.

For the south-polar fit, let `α=π/(180·pixels_per_degree_colatitude)` and let x,y be pixel offsets from the supplied pole. The inverse projection's area density is:

```text
dA/dpixel = (Rα)² sinc(α sqrt(x²+y²))
A_cell = (Rα)² ∫cell sinc(α sqrt(x²+y²)) dx dy
```

The fit is spherical AEQD geometry with explicit radius and orientation. [PROJ documents distinct spherical and ellipsoidal forms and an explicit sphere-radius option](https://proj.org/en/stable/operations/projections/aeqd.html). The maintained implementation uses the project's recorded convention; no PROJ package or source code was incorporated.

The operator integrates each term of the sinc power series using exact polynomial moment formulas, evaluated through intervals. For n included terms indexed 0 through n−1, the integrated omitted tail is bounded by `q_max^n/(2n+1)!`, where `q_max` bounds squared angular distance everywhere in the cell. This follows the sine Taylor remainder divided by its argument, with the continuous limit at zero. The same argument bounds the three geographic sinc factors. The [NIST trigonometric series reference](https://dlmf.nist.gov/4.19) supplies the standard series; the footprint and moment derivations here are our own.

## Arithmetic, tolerances and refusals

Basic interval operations expand their floating results outward by one representable value using [Python's `math.nextafter`](https://docs.python.org/3.13/library/math.html#math.nextafter). Adjacent binary64 values bracket mathematical π; an independent 80-digit constant checks that bracket. The result encloses both arithmetic rounding and analytic truncation error, under ordinary IEEE binary64 arithmetic with gradual underflow. The API checks radix 2 and 53 mantissa bits. That check and these bounds cannot detect defective hardware, changed floating-point modes or input measurement/registration uncertainty.

The supplied `AreaLimits(max_series_terms, absolute_tolerance_m2, relative_tolerance, max_cells)` must have a positive tolerance, a relative tolerance below one, at most 64 terms and at most 16,384 selected cells. Those are hard work caps, not measured approval for a 16,384-cell run. The current fixtures use 32 terms, absolute 1e−5 m², relative 1e−12 and 256 cells. Each accepted interval must be positive and have exported error no greater than `max(absolute_tolerance, relative_tolerance × lower_area_bound)`.

Selected areas sum binary endpoint values as exact rational numbers and round outward once. Their aggregate gate uses the larger of count-scaled absolute tolerance and relative tolerance times the aggregate lower bound. It may refuse despite each individual cell passing, because the aggregate also carries final rounding error. Duplicate cells cannot be counted twice. A caller must use the enclosure in subsequent quantity propagation; merely exporting an area does not bound a downstream rainfall/runoff calculation.

Whole-cell pole crossings, overlapping longitude turns within one degree cell, unsupported units, mismatched world/radius, invalid indices, overflowing arithmetic and unconverged/too-tight tolerances are refused. Polar support checks the farthest full cell corner. It never clips a cell silently. `AreaIntegrationError` retains a failed diagnostic and never returns a successful area.

## API and native padding

```python
from world_model.cell_area import AreaLimits, finite_cell_area, selected_cell_areas

limits = AreaLimits(max_series_terms=32, absolute_tolerance_m2=1e-5,
                    relative_tolerance=1e-12, max_cells=256)
one = finite_cell_area(geometry, row, column, world=world, limits=limits)
many = selected_cell_areas(geometry, ((row, column), (row + 1, column)),
                           world=world, limits=limits)
```

`geometry` is a typed `GeographicGrid`, a degree `AffineRegistration`, or a `FittedSouthPolarGrid`; `world` is a typed `WorldSpec`. Calls accept explicit inputs and perform no file search or array reads. Results retain world/grid IDs, radius, cell indices, units, method, term count, bounds and tolerance. The aggregate additionally retains the input limits, unique cells and its coverage meaning. A persisted model product must separately bind the geometry/profile identities and validity mask in its stage contract.

`degree_cell_frame_from_world_pixels(frame, world_shape=..., north_deg=..., south_deg=..., west_deg=..., east_deg=...)` converts a supplied world-pixel affine into degrees for selected-cell integration. It retains grid/world/registration identity and the original center/corner convention. It uses the explicit placed world shape and geographic bounds, including half-pixel center offsets. It changes no fit parameters. Its floating affine conversion becomes the declared input geometry; the reported integration enclosure does not include that conversion's difference from an ideal exact source composition.

This separate adapter is necessary because some historical native canvases include off-sphere coordinates. The full-grid `GeographicGrid` domain check remains in force. A degree frame allows individually valid footprints to be evaluated while still refusing off-sphere cells. A pinned Kethara sample at row 0, column 8,155 crosses a pole and is refused. **Its land-mask status has not been checked.** The selected sample evidence establishes neither that this corner is unused padding nor that every valid land cell has supported geometry. Resolve that boundary before whole-sheet or catchment totals; clipping, mask exclusion and coordinate correction require explicit evidence and separate tests.

## Independent verification and measured cost

[147 bounded ordinary test methods](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/portable_fixtures_v21.json>) pass with zero failures/errors/skips. The 17 area methods include whole-sphere/cap sums, rotated/sheared/reflected/dateline cells, near-pole precision, subdivision closure, radius scaling, polar pole and broad cells, two world profiles, input refusals and failed numerical convergence.

The separate [Decimal oracles](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/tests/area_oracles.py>) import no production area implementation. Geographic reference values use a high-precision boundary integral. Polar reference values use Green's theorem with 24-point Gauss–Legendre edge quadrature, rather than volume moments. Node roots and weight sums have independent convergence checks; [NIST documents Gaussian quadrature](https://dlmf.nist.gov/3.5#v). These references are numerical checks, not symbolic proofs or a certified quadrature-error enclosure of their own. Their 80-digit arithmetic has ample margin over the tested binary64 tolerances, including the broad-cell cases.

The [delivery checker](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/model_update_review_20261009/tools/verify_cell_area_delivery_v1.py>) independently reconstructs 12 rotated, five polar and 24 pinned native samples across all eleven sheets, verifies 72-cell sphere closure, checks aggregate endpoint sums and current/saved identities, and verifies the bounded-job policy. Its [passing receipt](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/cell_area_delivery_v2.json>) has no errors. It is fixture-specific and does not verify an arbitrary world product.

| Measured case | Cells | Time | Aggregate error bound |
|---|---:|---:|---:|
| Geographic sample | 15 | 0.00497 s | 0.392334 m² over 1.71169×10¹² m² |
| Polar sample near 20° colatitude | 256 | 0.16392 s | 0.000262678 m² over 3.80317×10⁸ m² |

The complete suite took 1.88 s with sampled private commitment of 39,407,616 bytes (37.6 MiB), within the existing one-CPU/256 MiB/120 s/8 MiB/no-automatic-retry policy. No whole-grid timing is inferred. For production-scale areas, first measure a supervised selection and then design streaming aggregation/caching with explicit input identities and independent chunk recovery. This small API retains all selected results in memory and supplies no checkpoint worker itself.

## Use in the planned atlas

Both an authored atlas approximation and a physically routed terrain model require defensible areas. The new operator does not decide their terrain/lake tradeoff. Keep the alternatives and costs in [the lake guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/LAKE_ACCOUNTING.md>) and the agreed update plan: supplied illustrative bed/ratings are cheaper but must be labelled; physical bed/shoreline/rating derivation needs finer geometry, independent outlet checks, more storage states and a measured pilot before adoption. No evidence here supplies those missing data or chooses the approach for the author.

The author's [source index](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md>) remains a reference through the [current application crosswalk](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/SOURCE_INDEX_APPLICATION.md>). Terrain and water comparisons still need observed reference topology, explicit dataset versions/datum and held-out examples. R139 supersedes the index's old pending-R138 sentence. This milestone uses no downloaded dataset, paid tool or new dependency.
