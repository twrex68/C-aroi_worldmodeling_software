# 12 — Authored hill / badland / foothill extent (R-B1-9)

`scripts/hill_extract_rf1.py` v1.0 · 2026-09-18 · consumed by `scripts/l3_continent_rf1.py` stage a §2d

## Physical target

The elevation base needs a field for *upland country*: ground that is neither plain nor mountain — broken,
dissected, several hundred metres above the local plain, the sort of country a scatter of lone peaks rises
out of. Until 2026-09-18 this was **inferred** (R-B1-8) from the spacing of the drawn mountain glyphs. The
author then drew it explicitly: a second, brown stamp type on ten new sheets (`Review/*hill extent.png`),
marking hill / badland / foothill extent and location. R-B1-9 replaces the inference with the drawing.

This doc exists because the step from *a scatter of 22-km stamps 108 km apart* to *a continuous extent on
the ground* is not unique, and because the height assigned to that extent is parametric.

## Inputs

| symbol | meaning | source |
|---|---|---|
| `M` | brown stamp ink, native resolution | `brown(hill_sheet) & ~dilate(brown(base_sheet),5)` |
| `sg` | smoothing length | 90 km / kmpx, per sheet |
| `d` | local stamp-ink coverage fraction | `GaussianBlur(M, sg)` |
| `a` | median stamp area | connected components ≥ 200 px |
| `sp` | median nearest-neighbour stamp spacing | cKDTree on component centroids |
| `dref` | cluster-interior density | p75 of `d` over stamp pixels |

## Governing relations

    s      = clip(d / dref, 0, 1)                                    [-]
    d_mid  = 2 · a / (2π sg²) · exp(−(sp/2)² / (2 sg²))              [-]   density midway between two stamps
    s_mid  = clip(d_mid / dref, 0.03, 0.95)                          [-]
    W      = smoothstep(s; 0.15·s_mid → s_mid)                       [-]   membership in hill country
    lift   = W · (300 + 600·s)                                       [m]   above the local plain
    U      = W · (0.6 + 0.4·s)                                       [-]   roughness driver for §5 dissection

`seed = max(seed, plain + lift)`; the derived foothill class FOOT is untouched and the two combine by
maximum (R-B1-9c).

## Why these constants

- **90 km smoothing.** One grid square on the source maps is 200 miles ≈ 322 km; the stamps sit 38–140 km
  apart per sheet. 90 km is the scale at which a scatter reads as country rather than as individual hills,
  and is below the smallest inter-stamp spacing on any sheet, so no sheet is smoothed into a single blob.
- **`s_mid` as the point where W reaches 1, not 0.5.** The ground midway between two adjacent stamps is by
  construction inside the belt — the author drew the two stamps to describe one piece of country. Making
  that density *full* membership fills the cluster interiors; making it *half* (the first attempt) left the
  seams between stamps sagging to half height. Not tuned: `d_mid` is computed per sheet from that sheet's
  own measured `a` and `sp`.
- **feather to zero at 0.15·s_mid.** Puts the half-strength contour roughly one smoothing length outside the
  outermost stamp of a cluster, so a belt fades into plain over ~100 km instead of ending at a step. A hard
  edge was the rejected alternative — it renders as a low scarp, which is not what hill country does.
- **300–900 m by density (R-B1-9b, author ruling).** Author choice from four offered: 500–900 flat,
  250–500 flat, 800–1400 flat, or *by density*. Sparse belt → ~300 m; densest cluster → 900 m. Lone peaks
  then stand a further 1–3 km above their own upland rather than off a plain, which was the defect that
  prompted the whole change.
- **`U = W·(0.6+0.4·s)`.** Dissection roughness in §5 scales with this: all hill country is broken, the
  densest is broken hardest. It is *not* applied inside the drawn ranges — see below.

## Alternatives considered and rejected

1. **Stamp footprint dilated ~25 km** (9.8% of LP land). Reads the stamps as location only; leaves open plain
   between them. Rejected by the author — it reproduces the defect being fixed.
2. **Dilation to half the stamp spacing** (18.6%). Same extent as the chosen field, but with a hard margin.
3. **Density field plus a range-proximity term** — upland within 150 km of any drawn chain, stamped or not.
   Rejected by the author: the absence of hill stamps along a range front is meaningful, and the piedmont
   apron in §3 already sheds a skirt from every massif.
4. **Colour rule on the hill sheet alone** (no differencing). ~20% contamination from mountain-glyph shading
   (LP: 231 k pre-existing brown-ish px against 880 k new). Differencing gives a clean mask.

## Achieved results (per sheet, % of that continent's land)

| sheet | stamps | spacing km | s_mid | belt W>0.5 | touched | registration |
|---|---|---|---|---|---|---|
| alturasia | 304 | 121 | 0.625 | 15.1 | 21.7 | — |
| arisca_ulthwain | 509 | 83 | 0.333 | 16.0 | 19.2 | — |
| ela_tarem | 326 | 99 | 0.450 | 14.4 | 18.4 | scale 0.9535, +(296,293), IoU 0.983 |
| kal_torith | 176 | 106 | 0.509 | 14.9 | 19.0 | — |
| kal_ushar | 136 | 83 | 0.373 | 39.9 | 48.6 | scale 0.5864, +(1811,1206), IoU 0.979 |
| karas_guran | 362 | 58 | 0.261 | 14.7 | 17.6 | — |
| kethara | 405 | 66 | 0.347 | 23.4 | 27.4 | — |
| lp | 920 | 108 | 0.284 | 15.8 | 23.6 | — |
| maris | 214 | 75 | 0.336 | 25.7 | 30.4 | — |
| sironia | 517 | 38 | 0.118 | 37.3 | 41.8 | — |

Land-mask IoU between each hill sheet and its extraction sheet is ≥ 0.994 for the eight that needed no
registration (1.0000 for karas_guran and sironia).

## R-B1-9d — registration

Two sheets were exported at a different framing. Ela Tarëm's is 4914×8192 against a 5248×8192 base; Kal
Ushar's "zoom" sheet has the same pixel dimensions but is a 1.7× zoom (land-mask IoU 0.31 before fitting).
Both show the same continent on open ocean, so scale comes from the land-mask area ratio and offset from the
centroids in closed form, refined by a local IoU search (scale ±10% in 0.5% steps, offset ±12 px at 1/1600
scale). A template search over a narrow scale band — the first implementation — cannot find a 1.7× zoom and
returned a bogus 0.62-correlation fit for Kal Ushar; this is why the closed-form estimate replaced it.

## Known limitations

- The stamps say *where* hill country is, not *how* it is grained. Whether a belt is rolling downland or
  dissected badland is set here only through density, and badlands proper are a climate product (L6/L7).
- `dref` is a p75 over stamp pixels, so a sheet with one very dense cluster and many sparse ones normalises
  against the dense one and the sparse belts come out lower. Visible on kal_ushar and sironia, whose belts
  are both broad and internally uniform; acceptable.
- Registered sheets carry a nearest-neighbour warp of the stamp ink. At 22 km per stamp and ≥0.979 land IoU
  the placement error is well under one stamp, but it is not sub-pixel.
- The field is *static*: L6 precipitation will later argue for more relief on windward hill belts and less
  on lee ones. Tracked as debt with the erosion-regime score (same revisit, after L6/L8).

## Sensitivity

| constant | ±change | effect |
|---|---|---|
| smoothing 90 km | ±30 km | belt area moves ≈ ∓3 pp on LP; the ramp is re-derived from `d_mid`, so the belt tracks the stamps either way |
| `s_mid` multiplier (1.0) | →0.5 | cluster seams drop to half height — the first attempt, rejected on inspection |
| feather 0.15·s_mid | →0.35 | belt margin sharpens; LP belt 15.8% → ~11% |
| lift 300/900 m | ±200 m | LP land mean moves ≈ ±35 m; hypsometry `<500 m` moves ≈ ∓3 pp |

## Reproducibility

    python3 scripts/hill_extract_rf1.py SLUG "../../Review/<base>.png" "../../Review/<hill>.png"
    python3 scripts/hill_preview_rf1.py SLUG "../../Review/<base>.png"     # review overlay
    → intermediates/rf1/<slug>_rf1_hills.npz {hill, W, s, lift_m, _meta, reg}

## Improvement priority

1. Re-weight `lift` by L6 windward/lee once precipitation exists (with the erosion-regime revisit).
2. Per-belt grain classes (downland / badland / plateau) once L7 Köppen is available.
3. Ask the author to re-export Kal Ushar's hill sheet at the base framing, retiring that registration.
