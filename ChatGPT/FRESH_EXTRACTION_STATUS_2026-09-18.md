# Fresh extraction completed — visual review pending

SUPERSEDED source selection by `AUTHOR_RULINGS_2026-09-18_R3.md`: all ten must
now use hill art. This page preserves the R2 run, not the current production set.

All ten continents have been re-extracted at native source resolution. No Claude
v6 elevation field was loaded or reused. All outputs remain unapproved proposals.

## Review

- [Per-continent source/field gallery](physical_model/outputs/fresh_review_20260918_01/index.html)
- [World extraction composite](physical_model/outputs/fresh_review_20260918_01/WORLD_EXTRACTION_REVIEW.png)
- [Ela Tarëm source/fields](physical_model/outputs/fresh_review_20260918_01/ela_tarem_review.jpg)
- [Kethara source/fields](physical_model/outputs/fresh_review_20260918_01/kethara_review.jpg)
- [Validation and full input hashes](physical_model/outputs/fresh_review_20260918_01/validation.json)
- [Method, corrections and limitations](physical_model/derivations/05_fresh_extraction_v2.md)

## What changed

Ela Tarëm uses its hill-art sheet directly, including its western-island mountains
and additional eastern mountains. Mountain ink and brown hills are separated
before the mountain-density classifier. Kal Ushar hill art is explicitly
registered even though its pixel dimensions match its base: scale0.58638 and
native offset(1811,1206), land overlap97.89%. Its first unregistered hill extraction
is preserved but superseded. All other masks are freshly computed using the
recorded interpretation rules. Author pass polygons are explicitly retained as
source instructions and rasterized anew.

Kethara's corrected target includes the 23 previously omitted world components.
Its fresh bounded fit reaches91.86% freshwater-excluded IoU without hitting a
search bound. This is a placement proposal, not confirmation of every small island.

All ten extraction sets passed shape/type checks, lake-in-land, disjoint ocean/land,
complete land/ocean partition, and disjoint range/lone tests. Overview source/field
pairs and the world composite were inspected. Ela northeast/west island and lake
crops were additionally inspected at native or near-native display resolution.
Eighty labeling comparisons passed after replacing a repeatedly failing runtime
path in the registration helper. Failed fit attempts are preserved.

## Remaining work, not questions already answered

1. Visual sign-off on fresh extracted coast, mountains/lone peaks/foothills, hill
   ink, freshwater and pass fields. These feature masks precede density/height
   fields; the latter have not been built.
2. LP's proposed fit still hits the scale bound. The composite uses that provisional
   fit and is not ready for a canonical stitch.
3. Direct thresholding of the flat world art differs from the inherited registration
   mask at8,518 of492,544 review cells (raw mask IoU94.05%;6,307 source-only,
   2,211 cached-only). Differences appear along edges/islands and at tiny internal
   glyph holes. This comparison does not apply native glyph cleanup, so the cause
   cannot yet be assigned wholly to an error. Resolve cleanup/sampling provenance
   and confirm target masks before adopting placements. Saved fresh world color
   mask and [difference map](physical_model/outputs/world_source_check_20260918_01/difference.png)
   make this reproducible. The current placement review explicitly uses the hashed
   inherited world mask; it is not presented as independently rebuilt world geometry.
4. Finish island/coast residual review after alignment. No renewed question about
   whether Kethara's islands exist, or which Ela source to use, is needed.
5. Before terrain generation, correct polar-cap handling, transformed latitude and
   physical scale, and directional erosion. No old v6 terrain is approved by this
   extraction review. No climate/habitability conclusion is yet warranted.

## Data locations

- Nine sheets: `physical_model/outputs/fresh_extraction_20260918_01/intermediates/rf1/`
- Ela: `physical_model/outputs/fresh_ela_20260918_01/intermediates/rf1/`
- Correct Kal Ushar hill ink: `physical_model/outputs/kal_ushar_hill_registration_20260918_02/intermediates/rf1/`
- Ela ink separation: `physical_model/outputs/ela_glyphs_20260918_01/`
- Fits: Kethara `fresh_refit_kethara_20260918_01`; LP `fresh_refits_20260918_01/lp`;
  other eight `fresh_refits_20260918_03/<slug>` under physical_model/outputs.

Files named `rf1_masks` describe the native mask schema, not inherited RF1 data.
Embedded source and producer metadata distinguish these fresh results.
