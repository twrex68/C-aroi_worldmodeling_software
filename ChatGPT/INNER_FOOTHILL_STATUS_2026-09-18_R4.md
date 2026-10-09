# Marked contacts resolved on all ten continents

The author has classified every formerly ambiguous brown contact as a hill
touching a mountain: the innermost foothills where the true mountain begins
and rises above them. No marked contact remains unresolved.

- [Updated review gallery](physical_model/outputs/inner_foothills_v4_20260918_01/review/index.html)
- [Native LP example](physical_model/outputs/inner_foothills_v4_20260918_01/review/lp_inner_foothills_native.png)
- [Validation](physical_model/outputs/inner_foothills_v4_20260918_01/review/validation.json)
- [Author ruling](AUTHOR_RULINGS_2026-09-18_R4.md)
- [Method](physical_model/derivations/07_inner_foothills_v4.md)

Applied to all ten native hill-art frames:562,033 marked pixels joined confirmed
rough-country evidence and were removed from mountain-ink support. Mountain
contrast/density, classification and automatic pass extraction were recomputed.
In the final resolved fields, the author-confirmed inner foothill class takes
priority over neighborhood-derived mountain classes, preventing double counting.
Author pass polygons were rasterized again.

Validation passed: every resolved contact is included in hills, none remains in
mountain stamp evidence or resolved range/lone classes, and none lies outside
land or in freshwater. All ten land masks are identical to R3, so its source-frame
placement proposals are explicitly reused without claiming a new fit. LP's
scale-bound and world-mask provenance limitations remain as previously documented.

Current native feature files are
`physical_model/outputs/inner_foothills_v4_20260918_01/<slug>/resolved_fields.npz`.
Use these priority-resolved fields, not the producer's intermediate density classes.
`inner_foothills` records the author's resolved transition separately; `hill`
includes both earlier hill evidence and these inner foothills. Gold in the review
maps denotes the newly confirmed inner foothills; orange denotes other hill ink.

All earlier outputs remain preserved. No elevation values were generated or
approved by this classification change, and no new habitability claim follows.
