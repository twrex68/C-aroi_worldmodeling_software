# 15 — Registration area match and world-mask disagreement

Covers `scripts/c1_scale_match_v1.py`, `c1_refit_drymatched_v1.py`, `c1_translation_probe_v1.py`
and `c1_world_mask_decompose_v1.py`. Authority: `AUTHOR_RULINGS_2026-09-18_R5.md` §R5-2, §R5-3.
Written 2026-09-18 alongside the scripts.

## Physical target

Place each continent's native hand-drawn sheet on the 481×1024 world grid so that the drawn
coastline lands where the world map says that continent is. No physics yet; this is the
geometric precondition for the Phase C stitch.

## The defect

`c1_registration_review_v1.baseline_transform` derives the initial scale by area matching:

    scale = sqrt(target.sum() / a.sum())

`a` is the continent's land mask, in which **lakes are land**. `target` is the world component
union, in which the world sheet paints interior water the same blue as ocean, so lakes are
**not** land. The two sides measure different quantities. For a sheet whose lakes are a
fraction `L` of its land, the source area is inflated by `1/(1-L)` and the initial scale is too
small by `sqrt(1-L)`.

The bounded search then explores `nominal_scale * factor` for `factor` in [0.94, 1.06]. That
budget exists to refine the initial guess against shapes that are not exactly similar. When the
initial guess is itself wrong by a systematic factor, the budget is spent correcting it first.

## What the correction is, and is not

Predicted correction `1/sqrt(1-L)`, measured against the ten sheets:

    sheet             lakes %   predicted   measured   prior best factor
    lp                   5.48      1.0286     1.0286               1.060
    karas_guran          2.53      1.0128     1.0129               1.045
    ela_tarem            2.26      1.0114     1.0115               1.040
    kal_ushar            1.88      1.0095     1.0095               1.020
    alturasia            1.58      1.0080     1.0080               1.025
    kethara              1.11      1.0056     1.0056               1.035
    arisca_ulthwain      0.75      1.0038     1.0038               1.035
    kal_torith           0.01      1.0000     1.0000               1.030
    maris                0.01      1.0000     1.0000               1.010
    sironia              0.00      1.0000     1.0000               1.010

Prediction and measurement agree to 1e-4 everywhere, so the mechanism is established.

**The correction does not explain the general 1–4.5% growth.** Kal Torith needs 1.030 with no
lakes at all; Maris and Sironia need 1.010 with none. An earlier reading in this project treated
"all ten want to grow" as one systematic bias and over-attributed it to lakes on the strength of
an r = 0.82 correlation. The correlation is real, the magnitudes are not: lakes account for
2.9 points of LP's 6.0 and none of Kal Torith's 3.0.

The residual is **not a defect**. Area matching and IoU maximisation are different objectives;
where two drawings of the same coast are not similar shapes, the IoU-optimal scale sits near but
not at the area-matched one, and the bounded search exists precisely to find it. A best factor of
1.01–1.03 is the search working. Only a factor pinned **at** a bound is a failure, and only when
the score is still improving there.

## The fix

`drymatched_baseline` derives scale and centroid from `land & ~lakes` against the lake-free
world target. Frame geometry — reduction, reflect, rotation, crop box — still comes from the
full continental footprint, because the full footprint is what gets placed; only the area and
centroid statistics become like-for-like. `search()` is reused unmodified, as R5-2 requires, so
the two runs stay comparable.

An alternative like-for-like definition was measured and rejected: matching `target | holes`
against full land, which is the pairing the scoring function actually uses. It yields corrections
of 1.0000–1.0155 and relieves LP by only 0.4%, because the world target's enclosed holes are not
the same set as the drawn freshwater. Values are in
`intermediates/rf1/c1/scale_match_20260918/scale_match.json`.

### Result

All ten converge inside the search box. LP moves from a pinned 1.060 to an interior 1.035 and its
candidate IoU rises 0.910 → 0.919. Its absolute scale, 1.0286 × 1.035 = 1.0646, is beyond where
the prior run was pinned, confirming that fit was truncated rather than converged.

## A flag defect found in passing

`search_boundary_hit` tests `max(|translation|) == 4` and reports a boundary hit. It does not
test whether the score is still improving there. Karas Guran trips it at dy = −4; a widened probe
(`c1_translation_probe_v1.py`, radius 12) shows dy = −4 is a genuine interior maximum, with IoU
0.9203 at −3 and 0.9125 at −5. The flag is a false positive.

**A bound is only truncating if the optimum sits on it AND the score is still rising.** Probe
before escalating. No continent needs to move further than the box allows; the largest continent
is not being repositioned.

## World-mask disagreement (R5-3)

8,518 of 492,544 review cells differ between a direct colour threshold of the flat world art and
the inherited registration mask. Each connected group is classified by what it touches in the
cached mask: enclosed by land = `interior_hole`; touching open ocean but no land = `detached`;
touching both = `fringe`.

    direction      signature        components    cells    share of all differing
    source_only    fringe                 1842     5538                     65.0%
    source_only    detached                171      484                      5.7%
    source_only    interior_hole           115      285                      3.3%
    cached_only    fringe                 1191     1615                     19.0%
    cached_only    interior_hole           529      596                      7.0%
    cached_only    detached                  0        0                      0.0%

Mapping to the author's three causes: **resolution / threshold 84%** (fringe both directions),
**ink read as non-land 10.3%** (interior holes), **added islands 5.7%** (detached).

The decisive evidence for the third is the **asymmetry**: 171 detached components appear in the
fresh threshold and **zero** in the cached mask. Islands added to the world art after the cached
mask was built predict exactly that one-directional signature. All are small, at most 10 cells.

### Limitations

- Areas in the output JSON use an **equatorial** cell, 4,149.5 km². Across the full ±84.375°
  extent this overstates total mapped area by roughly 47% against the true sphere. Cell and
  component counts are exact; km² figures are indicative only, pending debt 2 (transformed
  latitude and physical scale). Do not quote them as canon.
- The classification is a connectivity rule, not a semantic one. A `detached` group is a landmass
  the cached mask lacks entirely; it is not proof the author drew an island there. It is evidence
  to be confirmed against the art, which R5-4 handling will surface.
- This compares two readings of the **world** sheet. It is a different measurement from the
  world-versus-detail-sheet disagreement that R5-4 governs, which is measured after placement.
  Do not conflate the two sets of detached counts.

## Reproducibility

    python v3_new_world/modeling/scripts/c1_scale_match_v1.py OUT.json
    python v3_new_world/modeling/scripts/c1_refit_drymatched_v1.py --slug SLUG \
        --masks   ChatGPT/.../hill_art_v3_20260918_01/SLUG/intermediates/rf1/SLUG_rf1_masks.npz \
        --targets ChatGPT/.../reextract_v2_sources_20260918_01/registration_targets_v2.json \
        --output  v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/SLUG
    python v3_new_world/modeling/scripts/c1_translation_probe_v1.py --slug SLUG ... --radius 12
    python v3_new_world/modeling/scripts/c1_world_mask_decompose_v1.py

Every script records input SHA-256s in its report. About 3 s per sheet; all ten under a minute.
Environment: this host's Python 3.13 with numpy 2.5.3, scipy 1.18.1 and pillow 12.3.0 installed
`--user` on 2026-09-18 with the author's approval. The `ChatGPT/.python-packages` tree is cp312
and unusable here; no 3.12 interpreter is present on this machine.

## World-only land inventory (R5-4)

`scripts/c1_world_only_land_v1.py` and `c1_placement_review_v1.py`.

R5-4 preserves world land that no detail sheet draws, but only where the detail sheet shows
blank ocean — not where the two disagree about the coast of a landmass both draw. Those must be
separated or coastline slop gets promoted into phantom islands. Classification of every world
cell no placed continent covers:

    population    components    cells   treatment
    polar                  2    12062   Polnaria; no hill-art sheet, never a stitch candidate
    fringe               686     1137   within 3 cells of placed land; detail-sheet precedence
    standalone             4      332   R5-4 preserves these

So of 13,531 uncovered world cells, **89% is the south polar continent** and 8% is coastline
slop. The land R5-4 actually rescues is **332 cells in 4 components**.

All four sit in one place: an equatorial archipelago at 1-9 S, 8-13 E, between LP's southern
island fringe (116 placed cells in that window) and Arisca-Ulthwain's northern one (111 cells).
Neither sheet draws it. The largest is 237 cells; at that latitude the equatorial cell is
accurate to 0.4%, so roughly 980,000 km^2 - a major island, not a speck.

**Consequence not yet resolved:** preserved world-only land enters the stitch with a land mask
and no elevation, because elevation comes from the detail sheets. What height these islands take
is an open author decision, recorded here so the stitch does not silently assign one.

Composite renders for visual review: `_C1_WORLD_DRYMATCHED.png` (all ten, zero continent
overlap), `_C1_LP_BEFORE_AFTER.png`, `_C1_WORLD_ONLY_EQUATORIAL.png`.

## Not established by this work

No placement is adopted. No elevation, bathymetry or climate field is produced or implied. The
candidate transforms remain proposals pending the visual review the master prompt requires before
anything is built on them.
