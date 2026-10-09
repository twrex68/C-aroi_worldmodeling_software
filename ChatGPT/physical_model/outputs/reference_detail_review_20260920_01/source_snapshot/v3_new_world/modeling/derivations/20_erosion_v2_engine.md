# Derivation 20 — integrated erosion engine v2 (S7-01)

**Script:** `cearoi_erosion_v2.py`; fixtures `test_cearoi_erosion_v2.py`; benchmark
`erosion_benchmark_v1.py` → `heights_v13_20260920_v3/erosion_benchmark_2048_v2.json`.
**Authority:** R24 (moderate; illiriac K×0.75, S_c 45°), R25-1 (S7-01 adopted).
Written 2026-09-20 with the build.

## Physical target

R24 moderate: crest lowering ~8–12%, dendritic valleys at stamp scale, deposition
plains at range feet; protected classes (lakes, realized channels, rift floor/rim,
cliff arcs, authored passes/corridors, margins — the v13 `protect` bitmask) never
change elevation.

## Governing equations and units

- Routing: priority-flood epsilon fill (Barnes 2014) + D8 steepest receivers in one
  pass, on a float64 ROUTING surface separate from terrain. Epsilon 1e-4 m scaled by
  step-length factor per direction. float64 mandatory: float32 spacing at 8,424 m is
  9.77e-4 m > epsilon (audit counterexample t02).
- Accumulation: A [km²] = per-cell areas summed downstream in fill-topological order.
  Cells are latitude-true unequal areas (cearoi_native_geom_v1).
- Incision: stream power ∂z/∂t = −K_eff·A^m·S, n=1, m=0.5, implicit per cell in topo
  order (Braun & Willett 2013): z' = (z + a·z'_recv)/(1+a), a = K_eff·A^m·dt/dist[m].
  Unconditionally stable (fixture t07). S dimensionless (m/m); dist = true step
  length. K_eff = K · 0.75 (illiriac, R24) · R23 jitter (stable seed, caller-supplied).
- Sediment: flux routed downstream; capacity Qc = Kc·A^m·S; excess·dep_frac deposits
  on the CELL (dz = vol/cell_area, capped at half the drop to the receiver so routing
  stays monotone); deposition DENIED on protected cells — the mass stays in transit
  (blocked budget is diagnostic, not a sink). Balance: eroded = deposited + exported,
  closes to 0.0 in fixtures.
- Diffusion: nonlinear hillslope flux q = D·S/(1−(S/S_c)²), S_c = 1.0 (45°, R24),
  S clamped at 0.985·S_c, 4-neighbor, sub-stepped; protected cells give and receive
  nothing; internally conservative.

## Constants (implementation values, R20/R24 precedent — calibrated at the pilot)

K = 2e-6, m = 0.5, dt = 2e4 yr/step, Kc = 8e-5, dep_frac = 0.6, D = 8e-3, eps = 1e-4 m.
These are placeholders shaped to produce moderate-class behavior; the PILOT run
calibrates (K, n_steps) against the R24 8–12% crest-lowering diagnostic defined
before the run, and the realized values ship in the pilot report. Sensitivity:
crest change scales ~linearly in K·dt·n_steps at these magnitudes; deposition-plain
extent scales inversely with Kc.

## Alternatives rejected

- Hydraulic droplets as the primary mechanism: R24 proposal makes the droplet pass
  optional and benchmark-gated; the S7-10 lesson qualifies the old "droplets are
  correct" note as one successful attempt, not a requirement.
- Explicit stream-power: conditionally stable, needs tiny dt.
- Point-sampled or float32 routing: audit counterexamples.

## Verification and cost (measured, this host)

15 fixture checks in 8 groups green, including: audit all-land 7×7 (0 unrouted
vs v1's 33), 8,424 m rim monotone fill, kernels REALLY compiled
(`require_compiled()`), protected untouched (exact, modulo float32 cast), mass
balance 0.0, rotation ≤4 cm on 500 m relief (heap tie-breaking bound), restart
3+3 ≡ 6, doubled-dt stability. Benchmark (2048², 4.19M cells, 6 steps): warm step
1.0 s, first step incl. compile 1.1 s, peak working set 1,012 MB. Full LP sheet
(62M cells, 14.8×): naive lower bound ~15 s/step; per-cell array math gives
~6 GB peak — the pilot pre-flight states this before the full run; fallbacks are
int32 heap indices and tiled runs with edge context.

## Calibration record (2026-09-20, sweeps v1–v7 + pilot architecture)

The R24 8–12% crest target was calibrated on the benchmark tile
(`erosion_calibration_v1..v7.json`, all sweep points preserved). What the record
shows, including the three defects the process itself caught:

1. Sweeps v1–v3 measured crest "rises" of ~9%, identical across magnitudes — a
   DIAGNOSTIC artifact: 'before' was read at the site pixel while 'after' took a
   5×5 window max, so any already-higher neighbor scored as a rise. Fixed by
   measuring both sides identically (a no-op run scores exactly 0). Two real
   engine hardenings came out of chasing it: deposition is gated to gentle
   slopes (S < S_dep = 0.15; steep-flank deposition had saturated at the
   geometric cap) and incision skips donors below their receivers (filled-pit
   cells must never be PULLED UP toward their spill).
2. Sweep v4 (dt): simulated stream power reaches only ~0.2% median crest
   lowering even at dt×300 — incision attacks flanks (p90 ~1–9%), not peaks.
3. Sweep v5 (D): explicit nonlinear diffusion is stable to D_mult≈300
   (1.5% median) and EXPLODES at D_mult≥1000 with diff_sub=2 (CFL; recorded).
4. Sweep v6 (n_steps): sublinear (√t-like); the target needs ~380 steps
   (hours per sheet at world scale).
5. Sweep v7 (closed-form Gaussian denudation, σ=√(2DT)): scales as κσ²/2;
   the target needs σ≈14 px, which dissolves stamp identity.

**Conclusion, implemented in the pilot:** the 8–12% crest magnitude is an
AUTHORED number (R24's words), and physics can only reach it by destroying the
author's drawn character or by hours of stepping. The pilot therefore runs the
physical pass for what it is good at (dendritic valleys, deposition plains,
texture; stable band: n=20, dt×30, D×300, diff_sub=8, σ_denude=2) and applies
the crest magnitude directly as authored relief-fraction denudation: each
mountain-treatment component draws its target uniformly in [0.08, 0.12] from
stable seeds (non-uniform across peaks, per the audit) and loses exactly that
fraction of its crest height as a relief fraction (z' = z − f·(z−base_t)⁺),
tapering to zero at the aprons; protected cells untouched. This is the
project's standing pattern for authored magnitudes (R23), judged at the R24
visual sign-off.

## Limitations

Kc/dep_frac produce strong redeposition at fixture scale (by design for plains);
diffusion mass is conservative but not included in the per-step fluvial balance
line; no droplet detail pass (optional per R24, benchmark-gated).
