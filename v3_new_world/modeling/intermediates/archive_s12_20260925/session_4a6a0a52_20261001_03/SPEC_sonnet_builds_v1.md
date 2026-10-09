# Queued Sonnet 5 builds (the integrator's specs, 2026-10-02) — launch one fresh `cearoi-runner-sonnet5` per item, ≤ 2 agents total

Common header for every prompt (paste verbatim):
- You are a Sonnet 5 BUILDER for the Cëaroi model (R123-4: the simpler build pieces go to Sonnet 5). Workspace
  `<SCR>\<name>\` (create). `<PROJ>` = `C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding`; `<SC>` =
  `<PROJ>\v3_new_world\modeling\scripts`; `<RF>` = `<PROJ>\v3_new_world\modeling\intermediates\rf1`; `<SCR>` = the
  session scratchpad `C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad`.
- NO installs. ≤ 8 GB RAM, one heavy process; free RAM ≥ 20 GB before heavy runs. Never write into `<SC>`, `<RF>`, the
  archive or any root file; never edit an installed script; never `--work`/`--out` into the archive or rf1.
- The new version is made ONLY by a patcher written with the Write tool (never bash heredocs), exact-string replacement
  with `count == 1` asserts, a `--src/--out` interface and a `--check` mode, modelled on
  `<SC>\_s12_patchers\make_mountain_lem_v38.py`. Every new flag defaults OFF; prove the null path BIT-EXACT
  (`np.array_equal`) against the installed source on a real window.
- Report numbers only; state what you could not do. If the design needs a judgment the spec does not give, STOP and
  report the options — do not invent. Report ≤ 40 lines.

## S1 — driver v39: a LOCAL band strike for `--erod-bands` (from `<SC>\l3_mountain_lem_v38.py`, b96eabb6…)
Why (audit F104): v38's `erod_band_field` orients the bands to ONE domain strike (the mean structure tensor over the
whole growth domain). On multi-range sheets it averages several grains; a 120 km Maris window got worse.
Spec:
1. Extend the `--erod-bands` SET with `strike=domain|local` (default `domain` = v38 bit-exact), `sscale=<km>` (default 60),
   `bins=<n>` (default 12), `cmin=<0..1>` (default 0.2).
2. `strike=local`: the per-pixel strike = the orientation of the structure tensor of the same low-pass start relief,
   with the tensor smoothed at `sscale` km (not averaged over the domain). Coherence c = (λ1−λ2)/(λ1+λ2) of that tensor.
3. Build the oriented band for each of `bins` strike angles (0, 180/bins, …) from the SAME base noise and the same
   along/across sigmas (v38's rotate → anisotropic gaussian → rotate back), and blend per pixel by linear interpolation
   between the two nearest bins of the local strike (angles mod 180). Where c < cmin, blend toward an ISOTROPIC band
   (gaussian with sigma = sqrt(along·across)) with weight (1 − c/cmin). Normalise to zero mean / unit std over the mask
   as v38 does; mult = exp(kvar·clip(band, −2.5, 2.5)); mult = 1 off the mask.
4. Physical units: compute gradients, sigmas and angles with the sheet's per-axis cell size (dy_km, dx_km) where they
   differ (find how v38 obtains `step` and the sheet geometry; if only a scalar is available, report that and use it).
5. Memory: if the sheet exceeds ~40 M cells, compute the band field on a grid coarsened to ≤ 1.5 km (never coarser than
   across/3) and upsample bilinearly; report peak RAM and seconds for the full LP and Maris sheets (field only, no growth).
6. Report: strike histogram (degrees from raster, p10/p50/p90), coherence p10/p50/p90, share of mask with c < cmin.
   The tile signature must include the new settings (as v38 does with `|eb38:`).
Proofs:
- (a) v39 flags off == v38 (LP window `--window 5450 7800 320 320 --workers 1 --max-steps 200`, field
  `<RF>\uplift_field_20260927_v2_lp`); (b) v39 `--erod-bands` (domain) == v38 `--erod-bands` bit-exact;
- (c) LP window with `--erod-bands "strike=local"`: all six window gates green; axis lock with Builder B's
  `<SCR>\builder_B\analyze_window_v1.py` (controls in `<SCR>\builder_B\null_v38_lp`); the v38 domain-strike
  reference is −18% on D8 (`<SCR>\builder_B\lp_d8bands_int`).
- (d) Field-only check on FULL sheets (no growth) for ET, LP and Maris: the angle between the local band strike and
  the ridge strike of the CURRENT final heights (structure tensor of `<RF>\drainage_integrity_*` final arrays for that
  sheet — use the newest generation listed in audit F80) at 60 km, coherence-weighted median, for `domain` vs `local`.

## S2 — Stage C v23 `--support-taper` (from `<SC>\l3_uplift_field_v22.py`)
Spec = Worker B's `<SCR>\worker_B\RUNBOOK_comb_repair_v1.md` §3b + §7, with the integrator's bounds:
- the bounded SDF taper (default 8 km) applies to the canyon-outline / caprock support and the plateau / rough support
  edges ONLY where the edge is axis-locked (Worker B's `boundary_normal_lock`; reuse `<SCR>\worker_B\cearoi_comb_metrics_v1.py`
  and `repair_proofs_v1.py` as the reference implementation);
- the R121-3 plateau-core guard: the taper takes at most 40% of a plateau's local width (distance-transform of the
  plateau mask); ruled sharp joins keep within R106-2 (≤ 15% of the interior join extreme);
- proofs: null bit-exact; the ET canyon-edge site from `<SCR>\worker_B\out\cause_ladder_v1.json` (boundary lock cut
  ≥ 30%); a small-plateau control unchanged in its core.
- **ADDED (audit F107 / D40): `--family-warp AMP_KM[,WAVELENGTH_KM]` and `--family-blend-km S`.** The `family` label
  field has straight axis-aligned edges on every sheet (30–48% of its boundary pixels on straight runs ≥ 30 px), and
  the per-family parameters (`z_start` offsets, `k_mult`, `d_mult`, `acc_crit_km2`, …) jump across them (ET col 3988:
  z_start −74 m, k_mult 1.13 → 1.56). (1) WARP the family label map before the per-family parameters are assigned:
  displace each cell's lookup by a smooth random vector field (stable seed `sha256('famwarp:'+slug)`, amplitude AMP_KM,
  default 25 km, correlation WAVELENGTH_KM, default 120 km; physical units), so straight edges become organic;
  (2) BLEND every per-family parameter across the warped boundaries with a Gaussian of S km (default 12 km) applied
  to the per-cell parameter field (never across authored protections — the drawn stamps, passes, lones, lakes, the
  coast — which keep their exact values). Find where the producer builds `family` and derives the parameters from it.
  Proofs: null bit-exact; on ET the col-3988 edge: the z_start / k_mult jump spread over ≥ 2·S km and the boundary no
  longer straight (straight-run share of family boundary pixels before/after, all ten continent sheets — field only,
  no Stage D); a protected-cell check (bit-exact on protections).
- **ADDED (D41):** report whether `z_start` carries a raster/block ("waffle") texture in un-uplifted basins (ET yx
  3577,4035 window: axis lock of the 2–20 km high-pass of z_start, Worker B's metric); if it does, locate its generator
  and add `--start-noise-iso` (an isotropic replacement, same amplitude spectrum), default off.

## S3 — Stage F plains v9 `--plain-destripe` / `--plain-erod-bands` (from `<SC>\l3_plains_stage_v8.py`)
Spec = Worker B's runbook §3d (ONLY these two flags; the river-path item is NOT in scope) + §7:
- locate where plains v8's carve makes the raster-locked channel combs on the Sironia plain site (cause ladder: Stage F);
  `--plain-erod-bands` folds oriented erodibility bands (the S1 principle, local strike) into the plains carve;
  `--plain-destripe` removes residual raster-axis periodicity only where axis lock exceeds the matched ETOPO plain
  reference (Worker B's atlas), never on the two kept oddities EXC-COMB-1 (Kal Torith plains, cy1536 cx1216) and
  EXC-COMB-2 (Maris plains A, cy6720 cx2960; R122-2);
- proofs: null bit-exact; Sironia plain site comb cut ≥ 30%; a quiet plain control unchanged; the two oddities unchanged.

## S4 — renderer v3 (from `<SCR>\worker_A1\cearoi_diag_render_v1.py` + Worker B's `cearoi_diag_render_v2.py` locator clamp)
- Never upsample past the model's coarser native step: the default render km/px = max(requested, coarser native axis);
  an explicit opt-in `interp='bicubic'` is allowed only with a caption note "smooth interpolant above native step".
- Proof: the LP high-range "lattice" (Worker B F101) disappears at native step; the plate furniture intact.

## S6 — fjord regions v5 `--axis spine` (R125-2; from the INSTALLED `<SC>\c1_fjord_regions_v4.py`, sha 087f098a…)
Why: R125-2 — Kal Torith's L-shaped fjord district takes its R94 centre-to-ends profile ALONG ITS COAST (one straight
N-S axis put the whole north arm near an end). The other districts keep `--axis snap`.
Spec:
1. New choice `--axis spine` (v4's existing choices unchanged; null = v4 bit-exact).
2. Per district: smooth the district's LAND mask (gaussian, `--spine-smooth-km`, default 150 km, threshold 0.5), skeletonize
   it (scipy/skimage if present — check; no installs; if skimage is absent, use a distance-transform ridge + scipy only),
   keep the LONGEST geodesic path of the skeleton (two-pass BFS on the skeleton graph), and parametrize it by physical arc
   length (per-axis cell km from the sheet geometry, as v4 computes distances).
3. t for every district cell = the arc-length position of its nearest spine point, rescaled so the spine's midpoint
   (half the total length) is t = 0 and its two ends are t = ±1. w (the inland taper) and everything else stay as v4.
4. Report: spine length km, end points (native y,x and lat/lon), the t histogram, and the share of district land per |t|
   third.
Proofs: v5 without `--axis spine` == v4 bit-exact on Kal Torith and Kethara (`--districts` and the zone path); Kal Torith
with `--districts <RF>\fjord_districts_20261002_v1\fjord_districts.npz --taper-km 150 --axis spine`: the north arm's t
is no longer pinned near an end (report t p10/p50/p90 on the north arm, cells north of the district's bend, against
v4 snap); one diagnostic PNG of t (snap vs spine) for the integrator, no author plate.

## S7 — the D41 experiment: deposition streaks in a closed basin (a RUNNER task; no producer change unless asked)
Site: ET basin yx 3577,4035 (32,080 km²; `u_shape` 0; Stage D fills it with sediment along D8 paths → straight radial
streaks > 100 km). Use driver v38 (installed) windows exactly as `<SCR>\builder_B\RUNBOOK_builder_B_v1.md` §2b/§3 do,
field `<RF>\uplift_field_20260927_v2_ela_tarem`, a window of 320×320 centred on the basin (if the window cannot drain,
report it and try 400×400 or 480×480), `--max-steps 600` (tile 6's production steps). Regimes: (1) d8 control,
(2) d8 + `--erod-bands`, (3) dinf, (4) dinf + bands. Measure in the deposition zone (cells with lem − lem_start > 50 m
and u_shape == 0): the structure-tensor coherence of the 2–10 km high-pass, the longest straight streak (Hough or
run-length on the high-pass ridges), the axis lock, mean and p95 deposit thickness, and grow seconds. Reference: an
ETOPO bajada / intermontane-basin window of the same km footprint from `<RF>\etopo2022_windows_20260924_v1` (list
the available windows; pick a Basin-and-Range or Tibetan basin one; no downloads). Deliver numbers + one diagnostic PNG
(hillshade of the four regimes + the reference, equal km/px). Recommend nothing; report.

## S5 — independent CHECK of Builder B (runbook `<SCR>\builder_B\RUNBOOK_builder_B_v1.md` §6, own code), plus S1's v39 nulls.
