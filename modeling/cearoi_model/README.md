# Cëaroi Physical Model

**Baseline: v19** · last built 2026-09-14 · `modeling/cearoi_model/`

Version history, with the diff and the reason for each change, is in `VERSION_LOG.md`.

Everything the physical model needs, in one tree. Layers L1–L5 are built and current; **L6–L9 have not been re-run since v12 and are stale** — read `REBUILD_RISKS_v19.md` before starting them.

```
cearoi_model/
  README.md               this file
  REBUILD_RISKS_v19.md    READ FIRST before any L6-L9 rerun
  VERSION_LOG.md          what changed at each version, and why
  MANIFEST.json           SHA-256 of every file
  data/                   fields the next run consumes
  data/_superseded/       earlier versions, kept for provenance
  scripts/                every script, filenames unchanged
  derivations/            why each constant is what it is
  reports/                per-run JSON metrics
  figures/                audit renders
  _to_delete/             redundant chunk copies — safe to delete
```

---

## 1. The world's fixed numbers

| quantity | value | note |
|---|---|---|
| radius | 6,530 mi | circumference 41,030 mi; 113.972 mi/degree |
| gravity | 1.215 g | enters g′, mountain ceilings, mixed-layer depth |
| day | 28 h | Ω = 6.233e-5 s⁻¹ |
| **year** | **1.697 Earth yr = 620 Earth days = 531 Cëaroi days** | Kepler from a = 1.52 AU, M★ = 1.220 M☉ |
| obliquity / ecc | 21.0° / 0.0167 | |
| star | F5.6V, L = 2.215 L☉ | S₀ = 1305 W/m² |
| surface pressure | 1.15 atm, ρ_air 1.42 kg/m³ | |
| global mean T | 14.20 °C | EBM tuned to this via `A` |
| grid | 2625 × 5250 (~7.81 mi/cell) | solve grid for L4: 656 × 1312 (~40 km) |
| map scale | 1 grid square = 1.714286° = 195.4 mi | the printed "200 miles" is 2.4% optimistic |
| mapped belt | ±51.43° | polar sheets are azimuthal-equidistant beyond it |

## 2. Current data — what the next run consumes

| file | contents | built by |
|---|---|---|
| `g9_land_v11b.npy` | **the land mask**, bool 2625×5250, 162.23 M sq mi, 331 components | `build_v11.py` → `move_sironia_v11.py` → `build_v11a_lakes.py` → `move_kal_ushar_v11b.py` |
| `g9_water_class_v11b.npz` | 0 land, 1 ocean, 2 freshwater, 3 falls reach | `build_v11a_lakes.py` |
| `labels_v11b.npz`, `v11b_component_registry.json` | component IDs, names, extents | `build_v11.py` |
| `v11_registration.json` | per-sheet art→globe registration incl. polar projections | `fit_sheets_v11.py`, `fit_refine_v11.py` |
| **`g9_bathy_v15.npz`** | **the sea floor** — shelves, slope, trenches, the Austral arc, the Northern Sea Walls | `l3_bathymetry_v13.py` → `build_bathy_v14_full.py` → `build_bathy_v15.py` |
| `g9_elev_v13.npz` / `_i16` | land elevation (m) | `l3_elevation_v13.py` |
| `g9_d2land_v13.npz` / `_f16` | spherical distance to nearest land | `l3_bathymetry_v13.py` |
| `l3_glyphs_v13.npz` | RANGE / PASS / ROUGH terrain classes, density, band width | `l3_glyphs_v13.py` |
| `l5_winds_v17.npz` | u, v, τx, τy, **curl**, P, T (annual EBM) | `l5_winds_v17.py` |
| **`ebm_v17.npz`** | annual + seasonal EBM **with interactive ice-albedo and the ocean heat term** | `ebm_v17.py` |
| **`q_ocean_v17.npz`** | **zero-sum ocean heat-flux convergence** Q(φ,λ), the EBM's ocean term | `q_ocean_v17.py` |
| `ebm_seasonal_v13.npz` | seasonal cycle; winter ocean field and density | `ebm_seasonal_v13.py` |
| `thermo_constants_v17.npz` | h₀ = 310 m, g′(φ) | `thermo_constants_v17.py` |
| **`l4_ocean_v17.npz`** | barotropic ψ **with the island rule** | `l4_ocean_v17_islands.py` |
| `l4_thermocline_v17.npz` | warm-layer thickness h, outcrop mask, layer-mean and drift velocities | `l4_thermocline_v17.py` |
| **`ebm_v19.npz`** | the **derived** 2-D annual, winter and summer fields | `ebm_2d_v19.py` |
| `ebm_zonal_v19.npz` | the 1-D EBM solution the 2-D field is built from | `ebm_v19.py` |
| **`l4_advect_relax_v19.npz`** | the **solved** advective SST anomaly (advection-relaxation, bounded, zero-sum) | `l4_advect_relax_v19.py` |
| **`sst_overturning_v19.npz`** | **the SST field** = EBM base + both ocean terms, each as a zonal *anomaly* | `sst_overturning_v19.py` |
| `north_basins_v13.npz` | spill-depth field and trapped-basin labels | `find_north_basins_v13.py` |

Store `curl` as `curl_x1e6` if you ever write it as float16 — f16's smallest normal is 6.1e-5 and curl is ~1e-7, so 24% of nonzero values flush to zero.

## 3. Pipeline order

Each stage consumes the one above. Scripts are archival: they `sys.path.insert` a container path and read inputs from the working directory, so **run them from a directory holding the data files**, or edit the two path lines at the top.

```
L1–L2  art → mask
   fit_sheets_v11.py → fit_refine_v11.py        register each sheet to the globe
   build_v11.py                                  rasterise; v11 mask
   move_sironia_v11.py                           100 mi clearance from L/P
   build_v11a_lakes.py                           freshwater, Carrand, falls reach
   move_kal_ushar_v11b.py                        300 mi north  → g9_land_v11b

L3     terrain and sea floor
   l3_glyphs_v13.py                              mountain glyphs → RANGE/PASS/ROUGH
   l3_elevation_v13.py                           land elevation, illiriac ceiling
   l3_bathymetry_v13.py                          shelves, slope, trenches, Sill, arc
   build_bathy_v14_full.py                       + Northern Sea Walls (ring 56N, 3 seas)
   build_bathy_v15.py                            + polar ring 75N        → g9_bathy_v15

L-EBM  climate baseline           (OUTER LOOP: EBM → winds → ocean → Q → EBM)
   ebm_v17.py                                    annual + seasonal EBM, interactive
                                                 ice-albedo, ocean heat term on the RHS
   q_ocean_v17.py                                zero-sum ocean convergence from the
                                                 previous iterate's ψ and thermocline

L5     winds
   l5_winds_v17.py                               Hadley + geostrophic, τ and curl

L4     ocean
   thermo_constants_v17.py                       h₀ derived, g′(φ)
   l4_ocean_v17_islands.py                       Stommel + ISLAND RULE → ψ
   l4_thermocline_v17.py                         1.5-layer h, outcrop, velocities
   find_north_basins_v13.py                      spill depths, trapped basins
   l4_advect_relax_v19.py                        solve u.grad(th) + lam th = lam T_env
   sst_overturning_v19.py                        both anomalies → SST
   make_figures_v19.py                           audit renders -- LOOK at them

   The loop is run to convergence, not once. Three passes moved the coasts 0.63 then
   0.09 C: contraction 0.14. Report the movement; do not assume one pass is enough.

   The loop is run once through in this order. q_ocean consumes the ocean solution and
   the EBM consumes q_ocean, so a rerun means going round again, not editing in place.

L6–L9  NOT YET RE-RUN — v12 scripts exist but predate everything above
```

## 4. Author rulings baked in

- **h₀ = 310 m, derived** from Cëaroi's own Ekman pumping / basin width / β / stratification. Not v12's inherited Earth 350. The same scaling gives 357 m for Earth against an observed 300–500.
- **g′ is latitude-varying**, from EBM SST with a temperature-dependent seawater expansion coefficient, floored at the Arctic-halocline value. The floor engages poleward of |lat| 40.7 — across every northern test coast g′ is in practice a constant, and that constant is haline, not thermal.
- **The island rule is applied.** 86 landmasses carry their own constant of integration (Godfrey torque balance); the south-polar cap is the gauge. Constants run to ±98 Sv — circulation the earlier ψ=0 run forbade outright.
- **R_CHAN = 0.** The ACC reproduces at 210 Sv (canon 232) with no form-drag brake; canon's calibrated 1.47e-6 is unnecessary on this geography.
- **Report, don't tune.** Shortfalls are reported and diagnosed; only known correctness bugs get fixed.
- **The Northern Sea Walls are sea floor only.** Shallowest crest 427 m down — the drawn map is untouched.
- **Retired:** "+10 to +15 °C above the zonal mean" for northern coasts (metric doesn't transfer); the shields as boreal D-dominant.
- **Ocean heat transport lives inside the EBM.** The drift is a *redistribution* of the
  transport `D` already carries, not an addition to it: the three seas' gain is charged
  against the 0–56°N ocean that feeds them, and the field integrates to zero (3.9e-17 PW).
- **Ice-albedo is interactive and lives in the EBM**, keyed to the fraction of the year
  under ice. Global albedo 0.31648 is emergent against canon's 0.31506.
- **B_eff = 3.1 W/m²/K** for zonal anomalies, Earth-calibrated on the North Atlantic drift.
  Replaces the old 0.67 derate, which was the same number arrived at by fitting. **Both**
  ocean heat terms are damped by it — the advective one through `lambda = B_eff/(rho cp h)`.
- **No inherited fields.** A field is derived from the version being built, or it is not
  used. v17/v18 took the 2-D longitudinal pattern from v16 while pinning it to v17's zonal
  profile, so every layer above ran on two different calibrations at once. If a rerun is
  authorised, everything it touches is re-derived — a field that is merely present is not
  evidence that it is current.
- **Both ocean heat terms are zonal ANOMALIES here.** The EBM owns every zonal mean.
- **The advective anomaly is solved, not evaluated.** Steady advection-relaxation, upwind, so
  the operator is an M-matrix and a maximum principle bounds the answer: water arriving at a
  coast can never be colder than the coldest water it passed through. No clamp.
- **Outcrop poleward of the subpolar front is a result, not a failure.** Where h² ≤ 0 the
  column is used for velocity (right for barotropic flow); the heat depth is the inflow
  layer, 71–76 m from residence time and sill-capped at 427 m — within 3% of the 75 m mixed
  layer already in use.
- **The ocean transport ceiling is 2.77 PW**, from the EBM's own diffusive transport rather
  than a scaling of Earth's 0.5 PW. v17 uses 1.44 PW / 34 Sv.
- **Köppen uses 30-Earth-day months.** A Cëaroi calendar and a translation get built in the
  culture layer.
- **The habitability bias is kept, and every application is logged** in `VERSION_LOG.md`.
- **Available, not applied:** a second overflow mouth per sea (+4.6 °C).

## 5. Invariants — violate these and the run is wrong

1. **Distance on a sphere uses a KD-tree on 3-D unit vectors.** Never `distance_transform_edt` on a lat/lon raster — it is wrong by 1/cos(lat), a factor of two at 60°.
2. **Cell area is `R²·Δlon·(sin φ_top − sin φ_bot)`.** A flat approximation over-counts by ~60%.
3. **Row index runs southward** (row 0 = +90°). `np.gradient(..., axis=0)` returns −d/dy. Write every latitude derivative with an explicit `-dy`.
4. **Key colour segmentation on the uniform thing.** Water is uniformly blue; land is not uniformly green. Use `(B − R) > 15`. The green test read the Riftlands' grey disc as ocean and punched a 1,000-mile hole in Palantine.
5. **Polar sheets warp, never clip.** Trim from open ocean rather than distorting continent shape.
6. **Exclude |lat| > 62 from rock statistics** or the ice dome inflates the land-elevation mean (2,788 ft against canon's 852).
7. **Never overlay in lat/lon boxes.** A depth step is a potential-vorticity step and steers currents artificially. Smooth the overlay, then place sharp features.
8. **Benchmark against Earth before trusting a scaling.** The EBM (14.90 °C), h₀ (357 m), B_eff (3.1, from the North Atlantic drift), and the transport method (3.63 PW against an observed 5.5, hence a stated ×1.52 bias) were all checked this way — and the ceiling check caught a 44 Sv overturning that would otherwise have shipped.
9. **Solve transported quantities; do not evaluate them pointwise.** A local balance has no
   memory of where the water came from, so nothing bounds it and a clamp ends up standing in
   for the physics. An upwind advection-relaxation solve is an M-matrix and carries its own
   bound. If a field needs a clamp to be presentable, the clamp is the result.
10. **Any heat you add to the ocean must come from somewhere.** The EBM's `D` already carries
   the planet's whole poleward transport. A basin warming is a redistribution within it; the
   source region must be charged, and the field must integrate to zero. Three versions added
   heat from nowhere before this was caught.

## 6. Where the numbers came from

`derivations/` holds the reasoning, not just the values:

| file | covers |
|---|---|
| `08_v11_registration_and_warp.md` | sheet registration, polar projection constants |
| `L3_BRIEF_2026-09-14.md` | L3 design intent, shelf/reef targets |
| `COAST_AUDIT.md` | every reference sheet audited against the mask (969 lines) |
| `09_thermocline_and_sst_v13.md` | h₀, g′(φ), outcrop, the two Ekman velocities, the island rule |
| `10_north_geometry_proposals_v13.md` | the art check, why the polar ocean is open, three costed proposals |
| `11_v14_northern_seas_result.md` | the three-sea build and its result |
| `CEAROI_STAR_AND_CLIMATE_v13.md` | star block, greenhouse, EBM calibration |
| `REBUILD_RISKS_v15.md` | the v15 risk register, superseded by `REBUILD_RISKS_v17.md` |
| `CEAROI_L_P_HYDROLOGY_canon.md` | Carrand Sea, lakes, the falls staircase |

## 7. Open items

Full list with severity in `REBUILD_RISKS_v17.md`. Two of v15's four blockers are closed
(sector edges 9.58 → 0.95 °C; ice-albedo now interactive inside the EBM). The three that
block L6:

1. **Köppen months** — settled as 30 Earth days, so L7 bins the year into ~20.7 bins, not 12.
   Nothing downstream has been rewritten to that yet.
2. **15% of walled-sea cells are warmer than their own inflow water** (8.45 °C), peaking at
   19.8 °C at 58.9°N — found by the v19 figures, not by any scalar test. The shorter decay
   length lands the mouth heat in too small an area.
3. ~~Maris and Kal Torith advective cooling~~ — **closed in v18**: it was an artifact of a
   local balance with the wrong damping, no budget, no bound, and a clamp binding on 17–19%
   of those cells. All four coasts are now above freezing (+7.06 / +1.35 / +4.11 / +1.75).

Also unresolved: N subpolar gyre 137 Sv against canon 190 (partly explained — the walls
partition the region); Austral momentum cross-check 1.5× rather than 3×; no salinity *field*;
the meridional walls need a tectonic origin story.
