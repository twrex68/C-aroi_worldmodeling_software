# Derivation 24 — Phase 5 round 1: operators, F5 suite, six A/B/C cases

**2026-09-20 (S8). Scripts: `cearoi_operators_v1.py` (+6 fixtures),
`cearoi_f5_metrics_v1.py`, `l3_detail_cases_v1.py` (case freeze),
`l3_detail_candidates_v1.py` (runner). Authority: rev-2 steps 4–6 under
R29-2/R32-2; author's "proceed with the next step in the erosion chain".**

## The frozen cases (pre-flight record: count fixed at six)

Four real-geography patches (bboxes from frozen district instances so the
audit's required joins sit in-crop): mountain_spurs (LP E008 subduction
range + E052 + D06 pocket + piedmont), plateau_edge (AU front→hinterland),
quiet_plain (longest same-class D09|D09 boundary, ela_tarem), lake_coastal
(LP fjordland vs Carrand). Two synthetic (recorded R35-4 consequence: no
D04 district exists; Titha is world-map-only): trellis, volcanic_cone —
per the plan's own "another sheet where not" rule, extended to honest
synthetic patches exactly as the marine proofs use.

## Operators (all seeded, protection-safe, fixtures green)

OP-FABRIC (anisotropic S1/S6 fabric; theta from local downslope or an
explicit structure field; slope-gated in S1 mode), OP-CARVE (dendritic
dissection whose network comes from the ENGINE V4 kernels on the per-cell
frame; depth grows with accumulation — feathered heads; lowers only; bed-
order guard capped at the original bed), OP-FLOOR (local sediment flats,
lift ≤ 8 m), OP-RIDGE (crest residual boost, hard-capped at the 5×5 pre-op
window max — no new summits, envelopes stay authoritative), OP-CONE
(fluted cone + apron + 12–20 mild irregular radial channels, F6).

## Candidates

A = 0.6× fabric seed → engine v4 (spatial K by district class, 8 steps).
B = 1.0× fabric → OP-CARVE (class-scaled depth) → OP-FLOOR → OP-RIDGE.
C = 0.8× fabric+carve → 3-step engine polish → OP-FLOOR. All class
parameter tables are CANDIDATE values recorded in each report — not canon.

## Round-1 results (headline; full numbers in each case report.json)

- Texture creation (the R28 demand), 3–6 km band, target provinces:
  A ≈ 2.4–2.7×, **B ≈ 3.6–4.0×**, C ≈ 2.9–3.2×; multi-band gains
  positive; quiet controls ≈ 1.0–1.3 (D09's own low-amplitude veining is
  designed S8 texture). Networks 100% outlet-connected in every candidate.
  Protection bit-exact everywhere.
- quiet_plain seam: no positive seam anomaly (strip band-RMS ≤ ambient;
  the <1 ratios are a sampling artifact of unmatched "away" terrain —
  metric refinement noted below).
- trellis: directional bias ~7× along the fold axis; fold-band (15–40 km)
  relief gains 2.5–4.5× (longitudinal valley deepening); the east-only
  outlet rule forces along-strike accumulation (water gaps are earned,
  not drawn).

## Known round-1 limits (for the author round, stated up front)

1. The synthetic TRELLIS reads as fabric, not yet bold PA-style ridge-and-
   valley at plate contrast (fold amplitude/wavelength and plate
   exaggeration need the author's steer).
2. volcanic_cone: the cone base (OP-CONE) carries the case; A/B/C differ
   little there (gains ~1.0) — the operator is the demonstrand.
3. new_interior_pits counts (1–3% of cells) are the fabric's micro-
   dimples; a DIAGNOSTIC, not a gate (F5); conditioned networks drain
   fully. The G9/OP-CARVE production pass will bound them per recipe.
4. seam_metric's "away" strip is not terrain-matched; replace with a
   parallel offset control strip in round 2.
5. 1:1 hillshade uses a fixed-light Lambertian at 2× exaggeration; the
   R25-2-style upscaled crops land with the author plates as usual.

## Reproducibility

`rf1/detail_cases_20260920_v1/`: cases_manifest.json (frozen bboxes +
input hashes), per-case inputs.npz, candidate_{A,B,C}.npy, report.json,
{case}_abc_plate.png (published as `*_abc_plate_v1.png`). Deterministic
end-to-end (identical reruns produce identical metrics).

## Round 2 (R36: A carries, per-case corrections)

`l3_detail_round2_v1.py` → `rf1/detail_round2_20260920_v1/` — ONE carried
recipe A2 per case (fabric seed → engine v4, R36-revised class K/amp
tables recorded in each report):
- deeper valleys (R36-2.3): K ×~1.5 + 2 extra steps on mountain/plateau
  families → channel cuts mean ~13 m / p90 ~60 m on mountain_spurs and
  plateau_edge;
- quieter plains (R36-2.2): K 5e-7, amp 8 m, 6 steps → quiet_plain cuts
  ~0.1 m (essentially veining only);
- extreme trellis (R36-2.1): fold amplitude 550 m, ridge sharpness 0.4,
  and — the round-2 iterate — fold WAVELENGTH 22 → 70 km (22 km put ~90
  ridges across the 2,000-km patch and read as texture; 70 km gives ~15
  bold PA-style ridges), K ×1.6, 14 steps → longitudinal drainage with
  visible cross-cutting water gaps (p90 cut 67 m).
Comparative plates base | round-1 A | round-2 A2 published as
`*_round2_plate_v1.png`. Protection bit-exact and networks fully
outlet-connected in every A2 run. (Note: the r1-A row on the trellis
plate diffs against the NEW base, so its low-frequency panel saturates —
cosmetic, the r1 output predates the fold change.)
