# Derivation 47 — Shoreline feathering (Stage G; R84-3, R84-4, R85-3)

(Numbers 45 and 46 are reserved by the architecture for the DEM anchors and the uplift-field builder.)

## Physical target
The drawn shorelines (sea coasts and lake shores) are soft-brush lobes. At the drawn scale they are canon
(R15-1 "accurate as drawn"). Below the drawn pen width the master prompt §3 licenses fractal elaboration.
R84-3 asks for organic shape and deformation "to remove the lobeness", with "no massive changes". R84-4 keeps
every drawn lake island and invents none. This is landform geometry, not a coastal-process model: no wave,
sediment or sea-level physics is claimed.

## Method (code: `scripts/cearoi_shore_feather_v1.py`; producer `l3_shoreline_feather_v1.py`)
- The method is a level-set perturbation of the drawn water mask.
- **phi**: the signed distance (km, metric-true with the sheet's (dy, dx) steps) to the shore, water positive.
  A half-pixel offset means phi is never 0, so a zero field is the identity (the null regression).
- **Field.** f = w · A_peak · tanh(A_rms · n / A_peak), where n is seeded unit-std noise summed over octaves
  λ = 40 km, 20 km, … down to 2 px. Each octave is band-limited (Gaussian σ = λ/4 per axis) and weighted
  (λ/40 km)^0.55. That is the coastline-like spectrum adopted for the R78 rim.
- **New water** = phi + f + w·c[key] > 0.
- **key** = (nearest water body, nearest land component). Each key region first has its own along-shore mean of
  f removed. The scalar c[key] (|c| ≤ 0.25 A_peak) is then found by bisection so that the key region keeps its
  water pixel count. Every water body and every land component (continent, coastal island, drawn lake island)
  therefore keeps its area to the pixel quantum. Measured on LP: a residual of 0 px on every key.
- **Holds**: w = 0 inside, with a smoothstep over T = max(3 A_peak, 3 px) outside.
  - The caller's protected features.
  - Thin land and thin water, meaning strips narrower than 2 R_thin, where R_thin = 1.25 A_peak + 1 px (the
    largest one-sided shift plus a pixel).
  - The land between two different water bodies where the gap is under 2 R_thin + the 3-px R12 seal.
- **Topology gate**, run under 8- AND 4-connectivity: no pond, islet, split, merge or erased feature. A
  violation holds only the pixels that caused it (dilated by 2 R_thin), and the round repeats, up to 6 rounds.
- **Applied to the sheet**:
  - New water copies the nearest original water pixel's class, lake id and surface height (sea 0, lake level).
  - New land copies the nearest original land pixel's class, height, valley id and corridor id.
  - Every other pixel is bit-identical.

## Constants
| constant | value | basis | sensitivity |
|---|---|---|---|
| A_rms | mult × 0.25 world cell = mult × 2.015 km | architecture §G ("0.25 world cell, ≤ 4 km peak"); the world cell is 360/8192 × 183.416 km | **the author's pick** (pilot plates: mult 0.5 / 1 / 2 planned, 4 shown as beyond the bound) |
| A_peak | 2 A_rms | architecture §G | bounds every shift |
| λ_max | 40 km | architecture §G ("octaves from ~40 km") | sets the largest bay/promontory; held fixed across the candidates so that only the amplitude varies |
| spectrum exponent | 0.55 | R78 rim (v6: the author-approved organic rim) | lower = spikier |
| C_FRAC | 0.25 | bound on the area offset | enters R_thin |
| R_thin | 1.25 A_peak + 1 px | the largest one-sided shift + 1 px: a strip wider than 2 R_thin cannot be cut | more holds at higher amplitude |
| seal | 3 px | R12 (drainage graph `port_contract`) | the gap between bodies |
| Minith disc | 200 km about the throat | R42-1 throat section (100 km) + the approach | held bit-exact |

Seeds: `cearoi_seeds_v1`, keys (slug, "shore_feather_v1", λ in m). The realized seeds are in each report.

## Alternatives rejected
- **A per-arc normal displacement (the R78 radial remap generalised).** It is exact for one star-shaped outline.
  On a sheet with hundreds of arcs, islands and inlets it folds, and it needs arc parameterisation.
- **Blur and threshold** of the mask. It smooths the drawn shapes; it does not add organic detail.
- **Seeded lake islands.** Superseded by R84-4: the drawing decides.

## Achieved (LP pilot; see the decision plate)
- mult 1:
  - 104,588 px changed out of 7572 × 8192.
  - The area of every body and every land component is exact.
  - 19/19 enclosed islands are kept in the Carrand system.
  - Carrand compactness fell from 0.0351 to 0.0300.
  - Small-lake compactness fell by about 0.04–0.05.
  - The sea perimeter grew by 7.8%.
  - Protected sets are bit-exact, and all gates are green.
- The tracked run reproduces the scratch trial bit for bit.
- mults 0.5 / 2 / 4: see `shore_feather_20260924_lp_a*/report.json`.

## v1 → v2 (the v1 plates, 2026-09-24)
- **The v1 plates were read before they went to the author.** They showed two defects.
  1. **Sawtooth.** With octaves down to 2 px, the pixel-scale octaves dominate at 2× and read as a sawtooth,
     not as organic bays. The approved R78 rim stopped its spectrum at 24 px.
  2. **Patchy feathering.** Each topology violation (mostly 4-connectivity diagonal pinches of a single pixel)
     was held with a 2 R_thin disc. The extra holds grew with amplitude:

| v1 candidate | extra held px | changed px |
|---|---|---|
| 1× | 10.6k | 105k |
| 2× | 502k | 134k |
| 4× | 1.91M | only 51k |

  So v1 feathers less at 4× than at 1×.
- **v2** (`cearoi_shore_feather_v2`, `l3_shoreline_feather_v2`, patcher `_s12_patchers/make_shore_feather_v2.py`):
  - The octave floor is 4 px.
  - The repair hold is R_thin.
  - The candidates are self-similar: λ_max = 40 km × mult. Every amplitude has the same shape, and only the
    size of its bays and promontories changes, so the author's pick is about one thing (how far from the drawing).
- v1 generations `shore_feather_20260924_lp_a{050,100,200,400}` are kept as the record of the finding.
  The v2 candidates are `shore_feather_20260924_lp_v2_a*`.

## v2 → v3
- **The v2 decision plate was read before it went to the author.** 2× and 4× barely differed, and 4× changed
  fewer pixels than 2× (150k against 182k).
- **Cause:** the hold taper T = max(3 A_peak, 3 px) grows with the amplitude, to 48 km at 4×. The R23-3 cliff
  arcs (3–5% of the coast) and every river-mouth hold therefore damp about T of coast on both sides.
- **v3:**
  - T = max(A_peak, 3 px).
  - The report gains `shore_attenuation`: the share of shoreline pixels with w < 0.5.
  - The LP ladder becomes monotone:

| mult | changed px | Carrand compactness | shore attenuated | extra repair holds |
|---|---|---|---|---|
| 0.5 | 43.7k | 0.0320 | 11.7% | 0 |
| 1 | 109k | 0.0310 | 12.8% | 273 |
| 2 | 208k | 0.0290 | 18.7% | 18.2k |
| 4 | 274k | 0.0274 | 47.7% | 114k |

- All four are all-green, and all 19 Carrand islands are kept.
- Decision plate: `Review/overlays and ai output/S12_shore_feather/DECISION_lp_shore_feather_amplitude_v3.png`.
  The v2 plate is kept beside it as `..._v1.png`.

## Limitations
- At 1× on LP (2.04 km/px) the change is a 1–2 px fringe: A_rms is about 1 px. It organises the edge but does
  not reshape the 50–150 km lobes. Doing that needs λ_max and amplitude at the lobe scale, which is beyond the
  "no massive changes" bound as architected. That is the author's call on the plate.
- The feathered sea coast carries its approved heights. The bathymetry (stitch/marine) is re-derived at Stage I.
- The margin class (11) ring around lakes is not re-derived. Ring seals are gated instead: min ring height >
  level wherever it was before.

## Reproducibility
```
python c1_tracked_run_v2.py --authority "R85-3 (R84-3/R84-4)" --why "..." -- l3_shoreline_feather_v1.py --slug lp --mult 1.0 --out <rf1>/shore_feather_20260924_lp_a100
python test_cearoi_shore_feather_v1.py          # F1 null, F2 areas/islands/holds/gaps/compactness at 1x and 2x, F3 determinism
python plates_shore_feather_decision_v1.py --slug lp --gens <the candidate dirs>
```
