# All-continent hill-art extraction — R3

Authority: `ChatGPT/AUTHOR_RULINGS_2026-09-18_R3.md`. This replaces source selection
and terrain semantics from the earlier extraction. Prior outputs remain on disk.

## Source and imagery method

`run_hill_art_extraction_v3.py` runs source-only separation and native extraction
for each of the ten hill sheets listed in `audit_native_v1.SHEETS`. It never
subtracts base art or loads historical masks/elevations. It records source hashes,
commands, exit codes and separate stage logs. `separate_hill_art_v3.py` generalizes
the inspected Ela color-component separation: neutral bright seeds identify
mountain ink; brown rounded-glyph ink outside that support identifies rough-country
stamps. Native contrast/density classification and the existing author water/pass
rules are then applied by `continent_extract_v3.py`.

Imaging thresholds are inherited from the R2 Ela pilot, not tuned physical
parameters: blue water B-R>15; green background G>R+20 and G>B+30; bright neutral
mountain seeds minRGB>160 and maxRGB-minRGB<40, at least9 pixels per closed ink
component; 5px closure/support buffer; hills use the recorded brown RGB test,
5px closure and200px minimum component. Inspect every sheet because differing
stamp palettes, glyph contacts and image zoom can change segmentation quality.
These masks identify drawn ink, not physical hill footprints or peak heights.

Native mountain contrast uses the existing5px window and threshold8. Mountain
ink coverage is saved as a dimensionless float32 density field using the recorded
width-scaled16px box. Both source ink and connected component areas/bounding boxes
are retained for reproducibility. A connected range is not an individual stamp;
the component table must never substitute for within-range stamp sizes.

## Terrain rules carried forward

Dense continuous mountain ink supports a full range. Stamps' size and density
must influence height and thickness, not just a binary range mask. Small groups
or isolated stamps support small ranges/lone/scattered mountains. Brown hill
stamps specify rough-country extent, including elevated connecting land between
small mountain groups. Near chains they support rough elevated approaches; their
absence supports smoother plains and more abrupt mountain rise.

The detector's legacy field `foot` is now explicitly mountain-ink fringe evidence,
not a physical foothill belt. Do not propagate it through the old automatic
max(derived foothills, authored hills) rule. Context determines rough terrain
type/height; no universal elevation was selected in this extraction pass. The
previous fixed hill-lift formula is not silently reused as the new interpretation.

## Deferred physical mapping / review gate

Individual stamp sizing inside merged chains, rough-country density-to-extent
mapping in physical units, and context-to-height/type are terrain-stage work.
Use native imagery and documented geographic context; do not count each bright
snow facet as a whole stamp. No empirical physical sweep or new metre values are
authorized merely by implementing this source change. Show the new extraction
and its uncertainties before L3. Refits, if rendered, remain proposals and retain
the existing world-mask provenance and LP search-bound limitations until resolved.

No elevation fields, climate fields or new habitability claims are produced here.

## Inspection corrections and achieved result

All ten native hill-art extractions completed. Each includes land/ocean, enclosed
freshwater, range/small-group mountain classes, diagnostic mountain-ink fringe,
passes, LP special features, native mountain-density evidence and glyph geometry.
The final hill-ink layer is `completed_layers/rough_country_ink.npz`, not the
initial pilot's filtered `glyphs/glyph_classes.npz` hill field.

Inspection showed that the inherited200px hill-component filter deleted visible
small rounded marks. `complete_hill_art_v3.py` retains all brown-ink components
outside mountain support, closes5px and clips to land excluding lakes/Riftlands.
It additionally preserves broad brown contacts inside mountain support as a
separate **unclassified** review mask (component width>=2height, area>=20px).
This shape heuristic flags possible hill/mountain-color contacts; it does not
approve them as hills or alter mountain height. Do not interpret uncertain
contacts as confirmed absence of hill stamps. Tiny noise remains a limitation
of retaining all candidate ink; later spatial extent must be reviewed, not inferred
as literal hills at each pixel.

LP and Alturasia author-pass frame checks compared hill/base color silhouettes
and gave IoU0.99803 and0.99939 respectively, with identical native frames. Recorded
author polygons were rasterized anew against the hill-art land mask. The base
images were used only for this coordinate check, never to subtract new terrain.

The placement batch completed after an interrupted in-process run exited with
code1 near Ela without a diagnostic traceback. Completed fits and partial data
were preserved; remaining fits ran successfully in separate processes with logs.
Cause remains unestablished. LP's scale-bound and the inherited world-mask
cleanup/sampling provenance issue remain open; these are provisional placements.

Review entry point:
`outputs/hill_art_v3_20260918_01/review/index.html`. The validation JSON contains
source/data hashes, class counts, density maxima and placement results. Connected
mountain group counts remain distinct from individual stamp sizes.
