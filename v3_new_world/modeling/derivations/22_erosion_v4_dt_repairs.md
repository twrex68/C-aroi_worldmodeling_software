# Derivation 22 — erosion engine v4: the DT-audit kernel repairs

**2026-09-20 (S8). Script: `cearoi_erosion_v4.py`; fixtures:
`test_cearoi_erosion_v4.py` (4 groups, compiled JIT). Authority: R32-1
(district-transition audit adopted; DT-03/04/05 verified at source), S8 plan
Phase 2. Supersedes nothing — v3 (derivation 21) is preserved; v4 carries all
its repaired semantics and adds the three DT fixes.**

## Physical target

Run the same stream-power + transport + nonlinear-diffusion system as v3, but
correctly on ROTATED native sheets (nonorthogonal axes in physical space),
with drainage that is verified on the actual bed after the last
height-changing operation, and with spatially varying coefficients for the
district recipes — in one shared solve, never per-district catchments.

## Governing changes

1. **Per-cell local frame (DT-03).** Geometry is a 2×2 frame per cell:
   `col_y = (gyy, gxy)`, `col_x = (gyx, gxx)` — the km world-vectors of unit
   native steps. Any D8 step (dy, dx) has length `|dy·col_y + dx·col_x|`;
   the two diagonal FAMILIES (dy·dx = +1 vs −1) therefore differ exactly as
   they must on a skew grid, and cell area is `|det G|` (never dx·dy).
   Builders: `geom_from_rows` (orthogonal — reproduces v3's geometry
   exactly), `geom_from_affine(J, ns_km, ew_eq, lat_field)` for rotated
   equirectangular sheets (`ew = ew_eq·cos(lat)` per cell); the Polnaria
   azeq frame is built by the caller from `PolnariaAzeq.step_km`
   decomposition the same way. Diffusion center distances and face widths
   average the two cells' own step vectors; volume conservation is by
   construction (equal-and-opposite volume, each side divided by its OWN
   area).
2. **End-of-step bed gate (DT-04).** After the final height-changing
   operation: per-step `new_interior_pits` (actual-bed local minima not
   present in the initial bed and not seeds) in every step record, and
   caller-declared `required_connections=[(src, dst), …]` walked by STRICT
   steepest descent on the raw bed (no conditioning, no epsilon; reaching
   any outlet/sink also satisfies). A failed connection raises
   `BedConnectivityError` (`on_broken="report"` records instead). No
   clipping back to a desired profile — rejection or explicit
   reconciliation only.
3. **Spatial coefficients (DT-05).** K, Kc, D each scalar-or-field with
   explicit validation (`_as_field`); incision and transport read the local
   value inside the one shared routing solve; diffusion uses the HARMONIC
   mean of the two cells' D at each face (zero on either side → no flux —
   standard finite-volume interface coefficient, preserves the zero-D
   region exactly). Substeps derive from max(D) and the min cell length
   over the frame.

## Constants

No new physical constants. All process constants (K, Kc, D, S_c, m, dt,
dep_frac, S_dep, ε, illiriac ×0.75) carry over from derivation 20/21 and
R24; the 0.9·S_c clamp, 0.4 receiver-drop cap, min-donor EPSD 1 mm, and CFL
0.2 safety factor are unchanged v3 values.

## Achieved results (fixtures, this host, numba JIT)

- t16: Sironia's real transform at native block (10,65), 78.3°N — true
  short-family diagonal **0.21772 km** vs the v3 equal-diagonal assumption
  **0.73233 km** (+236%), both verified against independent great-circle
  lengths (<1%); the 3×3 probe that routes wrong under the v3 metric routes
  to the physically steepest neighbour under v4. These are the adopted
  audit's exact numbers, now reproduced compiled.
- t17: the audit's diffusion bed-inversion toy (protected 30 m donor,
  29.9999 m receiver, high banks, default D) — receiver rises above the
  donor; the gate raises, the report names the stranded cell, the new pit
  is counted; the D=0 control is clean.
- t18: zero-K province bit-identical while its neighbour incises in the
  same solve; scalar control monotone; spatial-D closed domain conserves
  volume to fp and keeps the zero-D region static.
- t19: orthogonal scalar geometry reproduces v3 **bit-exactly** (max |dz|
  0.0 both at 32×48 and at the 2048² benchmark tile) — full continuity of
  the derivation-21 semantics.
- Benchmark 2048², 4 steps, same run conditions: v3 3.64 s/warm step, v4
  3.97 s (+9% for the per-neighbour metric).

## Limitations / open

- The 15 v3 fixture groups still run against v3; t19's bit-exact
  equivalence transfers their guarantees to v4 on orthogonal geometry, but
  porting them natively to v4 is tracked debt before the LP re-pilot.
- `new_interior_pits` is a diagnostic (random-terrain tiles legitimately
  pond); it becomes a gate only through recipe-level thresholds plus
  `required_connections` from the drainage graph (S8 plan Phase 4).
- Rotated-sheet END-TO-END validation (full sheet through geom_from_affine
  vs great-circle checks along transects, and the Polnaria azeq frame) is
  part of the A/B/C case gates — LP alone cannot validate it (its
  registration is unrotated; audit note).

## Reproducibility

`python test_cearoi_erosion_v4.py` (compiles all kernels, asserts real JIT
signatures). Inputs: `c1/refit_drymatched_20260918/sironia/
candidate_transform.json` for t16; everything else synthetic and seeded.
