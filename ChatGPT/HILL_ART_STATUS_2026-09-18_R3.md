# All ten continents now extracted from hill art

R4 UPDATE: all marked contact ambiguities below are resolved by the author as
inner foothills. See `AUTHOR_RULINGS_2026-09-18_R4.md` and the new R4 output set
`physical_model/outputs/inner_foothills_v4_20260918_01/`. This R3 record is retained
for provenance; use R4 resolved fields for the current hill/mountain boundary.

This is the current extraction set. Previous R2/base-art results are preserved,
superseded and not approved. Binding interpretation is in
[author ruling R3](AUTHOR_RULINGS_2026-09-18_R3.md).

## Results

- [All-continent source / extraction gallery](physical_model/outputs/hill_art_v3_20260918_01/review/index.html)
- [Provisional world extraction composite](physical_model/outputs/hill_art_v3_20260918_01/review/WORLD_EXTRACTION_REVIEW.png)
- [Validation, hashes and counts](physical_model/outputs/hill_art_v3_20260918_01/review/validation.json)
- [Method and limitations](physical_model/derivations/06_all_hill_art_v3.md)

All ten sheets were read directly in their hill-art native frames. No old base
sheet was subtracted to recover terrain. Each has source hashes, mountain/hill
separation, coast/water masks, mountain-density data, connected ink-group geometry,
automatic passes and re-rasterized author passes where applicable. Kal Ushar uses
its full hill-art frame rather than transforming hill ink back to the old base.

All ten passed structural mask checks and finite density [0,1] checks. The
proposed review-grid composite has zero overlaps between continent land masks.
The overview gallery and Kal Ushar source/field pair were inspected; native
Kethara and LP separation examples were also inspected during the run. These
checks do not establish author acceptance or perfect segmentation.

## Terrain interpretation now recorded

Dense continuous mountains form full ranges, with drawn stamp size/density
informing height and thickness. Small groups indicate small ranges or lone/
scattered mountains. Brown rounded stamps mark the surrounding rough-country
extent, including connecting elevated land between small mountain groups.

Hill-marked approaches are rougher and elevated; unmarked approaches stay smoother
and rise more abruptly into the mountains. Terrain type and height depend on
geography: mainly foothills, more elevated badlands-type terrain, or gentler
hill/rough country for smaller ranges and eroded orogenies. The old automatic
foothill belt / fixed hill-lift recipe has not been applied.

## Review caveats and remaining work

- Orange is **ink locating rough-country extent**, not literal individual hill
  footprints. Physical belt extents and elevations remain to be built.
- Pink `foot` is only mountain-ink fringe evidence. It must not be converted
  automatically into elevated physical foothills.
- Small brown marks excluded by the former200px cutoff are retained. Grey marks
  flag broad brown contacts inside mountain ink. They can include mountain shading
  or touching hill symbols; they are unclassified, and must not be treated as
  evidence that hill stamps are absent. Native imagery remains available for review.
- Density and connected ink geometry are saved. Connected groups are not individual
  mountain stamps; reliable within-range stamp sizing is still needed before
  applying the size-dependent height/thickness rule.
- Placements are proposals. LP still reaches its scale-search bound. The earlier
  world-mask cleanup/sampling discrepancy remains unresolved, so the composite
  does not authorize the final stitch.
- No elevations or new habitability conclusions have been generated. Visual
  review precedes physical terrain; latitude/scale, polar taper and erosion
  corrections remain part of that implementation.

## Data organization

`physical_model/outputs/hill_art_v3_20260918_01/<slug>/` contains:

- `glyphs/`: direct source segmentation, native crops, source hashes and ink groups.
- `intermediates/rf1/`: freshly computed native feature masks and mountain density.
- `completed_layers/rough_country_ink.npz`: current hill ink plus contact-review mask.
- `completed_layers/passes.npz`: fresh automatic / re-rasterized author passes.
- `placement/` or `placement_attempt2/`: completed candidate placement and diagnostics.

The filtered hill field in `glyphs/glyph_classes.npz` is an initial segmentation
intermediate; use `completed_layers/rough_country_ink.npz` for the retained small
hill evidence. Failed/incomplete placement attempts remain preserved alongside
the completed process-isolated attempts. Scripts are versioned under
`physical_model/scripts/`; logs and commands are stored with each sheet.
