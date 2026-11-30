# Physical helper source closure

30 November 2026. Phase A source evidence only. No target module was imported or executed, and no world cell was read. This closes a finite source-reading assignment, not a current production freeze, physical validation or author acceptance.

## Exact reconciliation

The parent requested native geometry v1, sheet geometry v2, metric v1, noise v1 and rough-country locator v1, plus their geography-to-control interfaces. The frozen inventory contains twelve exact source identities across eleven named modules. The explicit full-reading map already covers ten, including native geometry, sheet geometry, noise, the corrected metric, both district-loader versions, rough provinces, rough-region v1/v2 and the ruled range-type transformer. This is exact-hash reconciliation, not matching a filename to a different version.

Only two missing bodies remained, both now read completely: 48,033 source bytes and 739 normalized lines. Their immediate project imports are district-loader v1 and sheet-geometry v2, both already covered by exact source hashes. This closes the small assigned helper set without claiming transitive runtime resolution or all geography-control transforms in the project.

| Exact source | SHA-256 | Source role established by complete reading |
|---|---|---|
| Historical metric v1 snapshot | 0244d8b15739aea098b75fe4d8013cc70d55e3dff3195ef5bd4b15e981abc7d5 | Spherical distances, approximate cell area, bounded anisotropic distances, plain-height relation and south-polar pixel adapter |
| Rough-country locator v1 | d5573341fb19eac8d1b865986b9101b8c52c044b41dd9675e0f70ec74f5dc7a8 | Morphological province measurement and candidate matching for author review; no terrain construction or final assignment |

Exact paths, all frozen aliases, immediate imports, prior-review states, current shared-map hash and complete missing-body captures are retained in `F:/LP-terrain/ChatGPT/world_model/evidence/au120/physicalhelpers_r2/out/CEAROI_PHYS_LOG_physical-helper-scope_v1.json`. The separate `CEAROI_PHYS_LOG_physical-helper-coverage_v1.json` contains only the two actual new full-body reads. Neither a candidate import alias nor the frozen map's chosen source path establishes the module used by a historical run.

## Metric version and physical meaning

The historical snapshot uses radius 10,509 km, derives circumference and per-degree scales from that constant, samples raster cell centers in the truncated equirectangular frame, wraps longitude, and calculates haversine great-circle distance. Its nearest-source method queries unit-sphere Cartesian coordinates using a KD tree and converts chord to spherical arc. Its anisotropic Euclidean distance helper accepts scalar north/south and east/west steps and explicitly limits accuracy to a bounded crop with effectively constant scale.

Cell area is the center-latitude rectangular approximation `R*dlat * R*cos(lat)*dlon`, not the finite spherical strip integral. The helper also contains a height operator: a 90-to-330 m exponential plain-height curve with a 450 km length scale. It is therefore more than a geometry-only library. Its south-polar adapter applies colatitude, optional longitude flip and rotation, leaving rounding and bounds to its caller.

The complete normalized difference against the already reviewed live-script metric identity `ecab189e46f2d92b77585d6bc0f0dadc86689edfd3f30b577282882cc975e404` changes the documented radius to 10,512.07 km, retains the old value as explicitly superseded and adds the R53-3 correction explanation. The distance/area/plain/polar operators otherwise remain unchanged in that exact comparison. This distinguishes the historical metric identity from the corrected source rather than silently normalizing its old hash. The source delta does not prove which radius a particular terrain or climate run used.

## Geography to candidate rough-country controls

The locator reads explicit partition classes, lake IDs, historical feathered elevations, range ownership, atlas, ruled range types, promotions, district review labels and hill artwork. It defines water as partition classes 0-3 or any positive lake ID, and rough stamps as classes 5/6. On a half-resolution max-pooled mask it closes gaps with a proposed 50 km scale and adds a proposed 20 km fringe, masks to land, labels eight-connected provinces, then expands labels to the native grid. It uses mean sheet steps for these morphological footprints. Areas use the geometry provider's per-cell area, with full pixel evaluation on Polnaria and a repeated per-row area elsewhere.

The script measures stamp/hill/lone area, lone summit maxima from historical relief, province centroid and extent, nearest range-edge distance and sheet-frame bearing, district overlaps and water proximity. Only provinces containing at least 300 square km of stamps are retained. IDs are assigned by descending province area, so source/morphology changes can alter ID numbering. District labels are enlarged using fixed 96-pixel blocks for review; they do not become terrain classifications here.

The 28 literal regional rules are historical candidate selectors, including the old LP-1 through LP-6 descriptions and explicit unresolved flank/range/isthmus notes. Named anchors use range edges, district overlap, land center/south tip/west side, a northwest lake, Carrand lake ID 1, registered LP isthmus coordinates or ranked land components. The fallback isthmus detector searches for two sufficiently large cores after increasing water-distance thresholds. Candidate matching applies distance, sector/alternate-sector, district/island overlap, hemisphere/half, coast and lone-stamp rules; it scores province area with size penalties and retains at most five candidates.

Two implementation limits materially qualify the candidate semantics. The quantity named `sea_km` is distance to the combined water mask, so an inland lake can satisfy a nominal coastal-distance limit. The additional `between` condition accepts the minimum distance to any listed extra range, rather than requiring proximity to every listed range. Nearest-range distances and footprints use reduced masks and mean sheet steps rather than an exact wide-sheet geodesic distance field. These are source-level limitations, not measured output errors or new terrain rulings.

The output JSON, Markdown and plates repeatedly mark assignments as candidates awaiting the author. The default publication option copies those review artifacts to a review folder; it does not accept the candidates. Historical proposed size thresholds, regional wording, hardcoded water/range classes and geometry conventions remain subject to later authoritative rulings. In particular, this source cannot supersede the author's subsequent LP map bindings, elevated lake levels, drainage requirements or approved F3 quality.

## Boundary of this closure

The already reviewed ruled range-type transformer and rough-region/province/district interfaces connect authored geometry to physical controls. This finite set now has exact body coverage, including its historical metric variant, but a complete present-use manifest is still absent. Qualified source review, actual run input hashes, current terrain authority, physical operators and visual acceptance remain distinct. No new candidate selection, architecture, production source change or numerical execution occurred.
