# Derivation 25 — LP re-pilot: heights v14 (pilot generation)

**2026-09-20 (S8). Script: `l3_lp_repilot_v1.py` (+ plate re-render
`c1_lp_v14_plate_v2.py`). Authority: R37 (round 2 accepted; pilot GO) on
R36 (recipe A carries). Districts consumed through the DT-01 loader gate,
purpose="terrain" — opened by RESOLUTION (districts v9 filled the LP
instance contracts from the carried recipe + OP-STRUCT + contracts v4;
loader fixtures 8/8 green; freeze v5, 178 files).**

## Pipeline (the carried A2 recipe, full LP sheet, 7572×8192)

S1 fabric seed (0.6× R36 class amplitudes, rms 21.7 m, protected cells
untouched) → engine v4 incision (R36 class-K field, 10 steps, dt 2e4,
D 2e-3, drain mode, exact affine per-cell frame) → authored-ceiling clamp:
range components at their V1 envelopes (from the v13 report), lone stamps
take NO lift (peak identity is authored) — 429,866 px trimmed (0.7%,
fabric peaks at crests). Runtime 392 s total, 21.5 s/warm step.

## Gates (all hard gates green; full numbers in `lp_elev_v14.json`)

- Protection: BIT-EXACT (margins, lakes, drawn channels, fjords, ocean).
- Authored courses: all 13 graph edges re-verified DOWNHILL-CONNECTED on
  the final bed (course-following monotonicity, 0.5 m grading tolerance,
  v13 baseline asserted to pass first). **Gate lesson (attempt 1,
  preserved as `pilot_attempt1_REFUSED_walkgate.json`): the engine's
  strict steepest-descent pixel walk is the wrong instrument at a flat
  lake-level course start — all 13 "broke" at their first pixel on an
  UNCHANGED protected bed. The course itself is the declared connection;
  walk gates suit consumer-declared walkable pairs, not authored courses.
  The refusal behaved exactly as designed: no publish on a red gate.**
- Texture (R28 demand): mountain band gains 2.32× (3–6 km), 1.24×
  (6–15 km), 1.00× (15–40 km — broad form untouched); quiet plains 1.05×.
- Valley cut along the result's own channels: mean 6.8 m / p90 24.1 m.
- Drainage: outlet-connected fraction 1.0; 443k junctions; new pits
  989,704 (1.6% of cells — fabric micro-dimples, diagnostic per F5).
- Envelope: zero exceedance post-clamp.

## Output

`rf1/heights_v14_20260920_v1/lp_elev_v14.{npy,json}` — **candidate,
pending the author's R25-2-style sign-off** at
`lp_v14_pilot_plate_v2.png` (base|v14 overviews, three 1:1 crops with
trunk drainage, low-frequency differences, gate summary). The remaining
ten sheets run only after that sign-off (R37-2).

## R38 rollout addendum: ALL ELEVEN SHEETS GREEN

`l3_detail_sheets_v1.py` (--all) ran the carried recipe on the ten
remaining sheets (districts v10 resolution; freeze v6; Polnaria on a true
azeq per-cell frame via `geom_from_azeq`); plates re-issued in the R38-2
tinted standard (`cearoi_render_v1.py`; the LP plate re-rendered too).
Gate table (mountain 3–6 km gain / quiet gain / p90 valley cut m):
LP 2.32/1.05/24.1; Alturasia 1.93/1.07/7.9; AU 2.42/1.08/15.4; ET
1.85/1.06/4.7; KT 1.21/1.04/6.4; KU 1.67/1.05/20.4; KG 2.82/1.11/18.5;
Kethara 2.30/1.02/11.0; Maris 1.06/1.00/13.0; Polnaria 1.78/1.03/12.3;
Sironia 1.18/1.01/2.4. All: protection bit-exact, drainage 100%
outlet-connected, envelopes enforced.

**Course-gate evolution (all three states preserved as evidence):** the
engine pixel walk failed on flat lake-level starts (pilot attempt 1,
refused); polyline window-min sampling failed on ET-61 because the
REALIZED meanders stray 20+ px from the stored course line — the gorge
polyline reads the pass WALLS (rollout attempt, refused). Final, correct
form: every realized watercourse cell (aux `chan_mask`) is verified
PROTECTED and bit-exact, so the v13 build's V8/V10/V11 connectivity
proofs carry over verbatim; a modified channel bed is a hard failure.
LP's earlier record used the polyline method and passed legitimately
(its courses lie on-bed); the recorded result stands.
