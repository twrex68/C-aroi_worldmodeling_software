# Derivation 19 — heights v13: realized channels, roughness continuum, skirt feather

**Script:** `l3_heights_v13_v1.py` (+ `cearoi_channels_v1.py`, `cearoi_seeds_v1.py`,
`cearoi_native_geom_v1.py`). **Generation:** `heights_v13_20260919_v2`. **Authority:**
R25-1 (S7 audit adopted), R25-4 + author amplitude addendum, R25-3, R21/R23 appearance
intent, R20 calibration. Written 2026-09-19 with the build (master prompt derivation
rule). Describes v13; does not describe v12.x.

## 1. Channel courses (R25-4)

Target: drawn channel ink is a *general direction*; the realized course is a natural
river path pinned to the drawn attachment points.

Method: per drawn component, ordered centerline by BFS inside the ink between its two
water attachments (measured LP: 4 channels, all simple 2-body paths). The course is
resampled at h = 6 px, Gaussian-smoothed (sigma = 2·width/h), then offset along local
normals by a seeded mixture of `n_waves = 6` sinusoids:

  o(s) = Σ_k a_k sin(2π s / λ_k + φ_k),  a_k ~ U(0.45, 1)/√(k+1),
  λ_k ~ logU(λ_min, λ_max), λ_min = max(5·width, 1.5·corridor, 4h), λ_max = max(L/3, 2λ_min)

normalized to peak 0.95·corridor, with corridor = min(max(5·width, 70 px), L/8) —
the L/8 cap keeps short outlets nearly straight. Endpoint taper: cosine ramp over 10%
of length each side. Terrain response: 3 relaxation passes toward the lowest ground
among 9 probes across the corridor (gain 0.35). Validity: the course shrinks toward
the drawn path where it would leave land or enter water/margins.

Constants basis: widths measured from ink (area/length); corridor floor 70 px and the
raised amplitude implement the author's R25-4 addendum ("twist more"; the first
preview's sinuosity 1.08–1.18 was judged too gentle; realized 1.15–1.24 on the two
long LP channels). All values are implementation constants under the R20 precedent,
judged at the R25-2 diff plates. Sensitivity: sinuosity responds ~linearly to the
corridor floor; λ_min ≥ 1.5·corridor keeps bends broader than their amplitude so they
read as meanders, not jitter (rejected: unfloored short wavelengths — scribble look).

Multi-stroke drainage marks (24 LP fragments in collinear clusters, from the author's
drainage overlay via extraction; ADQ-15) chain by greedy endpoint linking (< 80 px)
into 9 watercourses, then extend from their low end by steepest-descent walk
(momentum 0.75, seeded wander sd 0.35 rad, step 2 px) until standing water; a walk
with no new elevation minimum for 200 steps terminates at its lowest point (endorheic
sink, recorded). Rejected: independent per-stroke extension (crisscross spaghetti,
seen in preview v4).

## 2. Profiles (S7-02 contract)

Water surface along the course: running minimum of min(graded ramp, terrain − 30 m),
where the ramp is linear from the source body's surface to the receiving surface;
floored at the receiving level with a strictly-decreasing relief of 0.02 m/sample so
no exact-flat run survives (V9); end pinned to the receiving surface exactly (V8).
The graded ramp is what lets the river INCISE through high ground (ADQ-4's recorded
cuts: mean 134 m, max 476 m) instead of flat-lining at the source level — the failure
the first v13 run's V9 caught (11,939 px at exactly 287.4 m). Rejected: pure
terrain-following running minimum (source-level dam-flat then cliff); global
falls-seeded cumulative minimum (the v12 defect, S7-02).

Lakes level FIRST (R21 shore constraint unchanged: level = ring mean − 35·jitter,
bounded by ring min − 2); channels adapt to lake surfaces, never the reverse.

## 3. Roughness continuum (R19/R7, R25-3 debt)

One continuum: variance amplitude on the local base A(px) = 100 + 100·clip(ρ/ρ90, 0, 1) m,
where ρ = Gaussian-filtered (sigma = stamp width) rough-country ink density (R3 layer)
and ρ90 its 90th percentile over ink. Reads the drawing: denser brown = rougher
country, spanning R19's stated ±100 (hills) to ±200 (badlands). Applied on cls==hill.
Rejected: separate categorical hill/rough/badlands classes (R7: one continuum);
uniform ±150 (ignores the drawn density signal). Invariant V4 bounds |dev| ≤ 200 m.

## 4. Skirt feather (R25-3 debt)

v12's crest profile had lift fraction 0.30 + 0.70·(dt/dtmax)^0.55 — a 30% step at the
stamp edge. v13 multiplies the whole lift by smoothstep(dt / (0.30·stamp width)), so
stamps meet their aprons continuously. Crest maxima are interior (dt large) and
unchanged — verified by V1 achieved-vs-envelope on the build. Rejected: post-hoc
boundary Gaussian blur (would soften crests and violate the envelope anchors).

## 5. Seeds and geometry

All stochastic elements draw from `cearoi_seeds_v1` (SHA-256 feature digests of
(project seed 20260918, schema, feature keys)) — identical output in every process
(S7-04). Latitude is the exact affine per-pixel field from the placement transform;
tapers apply in 512-row chunks; distances use Jacobian-true mean step lengths;
coarse EDT preserves target occupancy (S7-03). Polnaria (not yet rebuilt) will use
its azimuthal metric. Residual approximation, stated: EDT sampling uses one step
pair per sheet (latitude linearized over the sheet); per-pixel latitude tapers are
exact and do not pass through the EDT.

## 6. Reproducibility

`python l3_heights_v13_v1.py --slug lp --out <new dir>`; refuses existing outputs
(S7-06). Report carries realized seed examples, geometry note, reach table with
courses/profiles, and the 10-invariant suite; publish refused on any failure (first
run's V9 refusal preserved as `heights_v13_20260919_v1/../lp_elev_v13_FAILED.json`
evidence — superseded by the graded-ramp fix, kept as the defect record).

## 7. Limitations / open

ET-61 authored drainage not yet built (ET sheet run); rift extent is pre-ADQ-9
(full-basin re-extraction will produce partition v3 and an LP rebuild); falls site
recorded in the reach table but no authored drop magnitude exists (none invented,
§5); channel bank shaping (levees/floodplain) is left to erosion (R24).
