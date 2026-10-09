# Derivation 21 — erosion/transport engine v3 (R29 step-2 repairs + R30 marine modes)

**Script:** `cearoi_erosion_v3.py`; fixtures `test_cearoi_erosion_v3.py` (15 groups).
**Authority:** R29 (detail-review findings adopted; F1/F2 integrator-verified on v2),
R30 (marine annex). Supersedes v2 for all new work; v2 + derivation 20 preserved as
the declined pilot's evidence. Written 2026-09-20 with the build.

## Repairs

- **F1 — routing.** v2's "receivers" were priority-flood parents (a spill tree).
  v3 conditions with priority-flood (epsilon, Barnes 2014) and then computes TRUE
  steepest-descent D8 receivers on the conditioned surface with physical
  per-direction lengths; topological order = ascending fill surface (valid: a
  steepest receiver is strictly lower). Fixtures: the review's 3×3 counterexample
  (t09) and a network-orientation check on a tilted plane with all-edge outlets
  (t15: flood-parent routing sends the west half uphill; steepest scores 100%
  downslope). Side benefit measured: restart determinism improved from 0.61 m to
  1.2e-4 m (geometry, not heap order, decides receivers).
- **F2 — deposition connectivity.** A running min-donor ledger caps every deposit:
  a cell can never rise above any already-processed donor (margin 1e-3 m), on top
  of the gentle-slope gate (S < S_dep) and the 0.4·drop receiver cap. Fixture t10:
  the review's [30, 29, 0] chain now ends [30.4, 30.399, 0] — monotone — where v2
  produced [30.4, 40.6, 0] with a balanced budget. Bed connectivity is a gate.
- **F3 — local geometry.** Per-row NS/EW step lengths and per-row cell areas flow
  through routing distances, accumulation (km²), sediment budgets and diffusion.
  Diffusion exchanges VOLUME across faces (q·face_width·dtq, each side divided by
  its OWN area): conserves volume exactly on unequal areas (t11, dV ≈ 7e-15),
  which v2's symmetric height update did not. Remaining approximation, stated:
  per-row (not per-cell-direction) lengths on rotated sheets — the affine
  cross-term within a row is small; world grids are exact per row.
- **F4 — stability policy.** The slope clamp moved to 0.9·S_c and diffusion
  substeps are DERIVED: D_eff = D·(1+s²)/(1−s²)² at the clamp (≈50×D),
  dtq ≤ 0.2·L²/(4·D_eff). The review's 250 m case (v2: −70,295..+47,637 m) now
  yields a bounded, fully-relaxed field (t12). Consequence for calibration: the
  declined pilot's (D×300, dt×30) pairing implies ~450 substeps/step at native
  spacing — the A/B/C candidates must rebalance (D, dt) rather than rely on
  under-integrated diffusion.

## R30 marine modes

- `fill_mode="preserve"`: interior local minima become sinks; basins are never
  spilled over their rims; flux entering a sink is TRAPPED (reported separately;
  balance eroded = deposited + exported + trapped). Fixture t13: closed basin
  traps sediment in preserve mode, drain mode traps zero. This implements the
  annex's "marine depressions are real" contract at kernel level.
- `wrap_x`: longitude wrap in fill, minima, and receivers (t14) for world-grid
  bathymetry use.

## Cost (measured, LP 2048² tile, per-row geometry)

Warm step 1.05 s (v2: 1.0 s — the extra receiver pass and argsort are within
noise), first step incl. compile 1.18 s, balance 0.0, protected bit-exact.

## Limitations

Per-row geometry approximates rotated-sheet cross-terms (documented above);
capacity/deposition coefficients remain uncalibrated pending the A/B/C
comparison; marine transport physics (sources, capacity laws) is NOT claimed —
preserve mode provides the routing/trapping substrate the annex's separate
marine recipes will drive.
