# Fresh native extraction v2 — method and review gate

Authority: author correction R2 and subsequent instruction to proceed. Previous
v6 reliefs remain unapproved. No elevation arrays are read by this extraction.

## Inputs and rule preservation

Nine continents use root Review base sheets; Ela Tarëm uses its 4914 x 8192 hill
sheet for all geography. Source hashes are embedded in fresh masks. The copied,
versioned `continent_extract_v2.py` retains the documented RF1 native contrast
method and recorded parameters (A1_STATE R-S1-1 through R-S1-5): 5px local standard
deviation >8, native 2px opening, density threshold 0.20 ranges / 0.05 foothills,
width-scaled morphology, glyph-water repair, enclosed freshwater, LP annotated
falls/drainage, Riftlands and Sil glyphs. Range/lone classification follows the
recorded per-sheet rule; LP/Alturasia keep author values. No parameter sweep or
terrain tuning was performed. Old baseline-dependent sweep code is disabled.

Manual passes are explicitly retained author interpretations, not inherited
computed masks: saved LP/Alturasia polygons are rasterized again against fresh
land. Their source hashes are recorded. Other automatic passes are recomputed.

## Ela Tarëm mountain / hill separation

`separate_ela_glyphs_v2.py` segments the authoritative art directly. Green fill
(G>R+20 and G>B+30) and blue water (B-R>15) are excluded from glyph foreground.
A 5px closing connects ink fragments. A component with at least 9 bright neutral
pixels (min RGB>160; max-min RGB<40) is mountain ink; a 5px dilation supplies a
local-contrast support mask. These are imaging heuristics in native pixels, not
physical widths or elevation constants. They avoid labeling new mountain shading
as hills, which naive subtraction against the older base would do.

Brown hill ink uses the recorded RGB rule, excludes mountain support, closes5px,
and removes components below200px. Saved segmentation contains 54 connected
mountain-ink groups and268 hill-ink groups; these counts are **not peak counts**.
Native west-island and northeast crop pairs were inspected. White/grey mountains
and brown hills separate clearly there; close contacts and disconnected shaded
fragments remain limitations for review. No old Ela geography is warped forward.

## Other hills and Kal Ushar correction

`extract_hill_ink_v2.py` re-derives brown ink differences from base/hill art,
registering changed exports before differencing. It deliberately stops at ink
masks; density membership and 300–900m lift await extraction/placement approval
and correct physical scale. Kal Ushar needs explicit registration despite equal
image dimensions: hill-to-base scale0.58638, offset(1811,1206)native pixels,
land IoU0.9789. Its earlier unregistered ink result is preserved but superseded
by `kal_ushar_hill_registration_20260918_02`.

## Registration and runtime handling

Refits use fresh native masks, the corrected Kethara component union and the
previously authorized bounded similarity search. Kethara: candidate rotation18.5°,
relative scale1.035, freshwater-excluded IoU0.91863, no search-boundary hit.
Small residual detached features still require inspection; do not equate this
score with author acceptance or complete island correspondence.

Two later fit attempts failed inside the old pure-Python flood-fill loop with
inconsistent runtime exceptions. Their partial outputs remain on disk; cause is
not established. `connected_components_v2.py` uses SciPy plus periodic-edge label
unions and retains raster label ordering. Eighty comparisons against the old
implementation passed across shapes, fills, 4/8-connectivity and longitude wrap.

## Gate and limitations

All fields remain proposals. Enclosed-water detection uses the recorded
morphological heuristic; overview/crop review is needed to catch narrow channels.
Authored hill ink is not yet a physical density field. Pass geometry is not a
height field. Coastline differences after refitting must be shown before choosing
stitch authority. LP's cap, rotation-aware scale/latitude and directional erosion
still require correction before new terrain. No new habitability result is
claimed from extraction alone.
