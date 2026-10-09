# Registration review v1 — corrected seam geometry

Producer: `../scripts/c1_registration_review_v1.py`. This supersedes the two
legacy seam-survey scripts for ChatGPT diagnostics, not the approved registration
or elevation datasets. Source: `v3_new_world/modeling/scripts/c1_seam_survey*.py`.

## Physical target and equations

Measure disagreement between registered continent outlines and their approved
world component unions. Pixel centers map linearly into the longitude and
latitude bounds in `v3_new_world/CEAROI_V3_CONSTANTS.md`. Read radius R in km from
that document at runtime; record its SHA-256 in each report.

For latitude phi and longitude lambda (radians), unit-sphere coordinates are
u = (cos(phi)cos(lambda), cos(phi)sin(lambda), sin(phi)). For nearest reference
point v, chord c = |u-v| and surface distance d = 2 R asin(c/2), in km.
Nearest chord and nearest great-circle distance have the same ordering.

Use an optional scipy cKDTree or exact NumPy Euclidean distances in bounded
chunks. Both evaluate the same metric. Distances wrap at longitude zero without
a special distance correction. Do not substitute Earth kilometres per degree,
planar raster EDT, or distance to the overlapping land area.

Report separate detail-to-world and world-to-detail coastline distributions.
These are distributions over coastline raster pixels, NOT coastline-length- or
surface-area-weighted statistics. Resolution limits apply, particularly at narrow
channels and small islands. Null percentiles indicate no samples, not zero error.

## Fixed placement and freshwater handling

Reconstruct baseline placement with the original full-land workflow: reduce by
nearest sampling, approved reflection and rotation, crop using full land,
area-match to the approved target union, align centroids. Freeze source size,
reduced size, reflection, rotation, crop, scaled size, translation and world size
in a transform JSON BEFORE reading freshwater into scoring. Integer resizing
introduces the same small axis-rounding difference as the historical algorithm;
the nominal scale and exact dimensions are both saved.

The nearest resize uses OpenCV's legacy floor indexing without importing OpenCV.
Rotation uses pixel-center order-0 inverse mapping with ndimage-style output
shape and constant-zero borders. Exact quadrants are handled without roundoff.
This is a reconstruction of the original method, not a claim that the old
pipeline ever stored a complete fixed transform. Non-quadrant parity with the
old SciPy implementation should be checked when that runtime is available.

Apply the SAME transform to land and lakes (or any co-registered diagnostic
field). Lake exclusion cannot recompute the transform. The field application
uses nearest sampling and is intended for registration diagnostics; a production
continuous-elevation stitch requires its own interpolation and conservation review.

Scoring ignores transformed known lakes and enclosed water on the world sheet.
World enclosed water is a diagnostic exclusion, NOT a new freshwater/salinity
classification. Report the excluded area in pixels. External coastlines adjoin
the largest connected water component, with longitude wrap. A one-pixel neighbour
ring around excluded water removes lake boundaries from coastline samples.
It can also omit genuine coast near ambiguous lake/sea junctions: inspect those
on overlays, especially Carrand. Narrow-channel topology is resolution-dependent.

Candidate transforms are read from a separate JSON and only evaluated; no
optimizer or automatic promotion is included. Raw IoU and freshwater-excluded
IoU are reported for each fixed transform so placement and masking are not
conflated. Lake exclusions can change when a candidate moves; do not use the
excluded-pixel IoU alone as a refitting objective.

## Diagnostic constants and alternatives

| Parameter | Basis and sensitivity |
|---|---|
| Source reduction 8 | Reproduce the prior RF1 seam survey; loses sub-pixel detail. |
| Fringe threshold 200 km | Existing diagnostic cutoff, retained for comparison; changes fringe/interior categories, never placement or raw distances. |
| 4-connected target labels | Preserve approved saved component IDs on the cached world mask. |
| Southern target-label cutoff 112/120 of image height | Historical label convention required by those IDs; not an extrapolation to the poles. |
| 8-connected disagreement components | Retains prior detached-island classification; longitude wraps. |
| One-pixel freshwater boundary exclusion | Removes boundary raster ambiguity; may suppress nearby coastal samples. |

Fringe cells are non-detached disagreement within 200 km of the joint open-ocean
boundary, measured spherically. Remaining cells are labelled interior; that label
does not imply a lake or a specific physical interpretation. Detached components
have no agreeing land. Classification partitions the non-excluded disagreement.

Rejected: re-scaling after lake subtraction (moves geography); squared pixel
buffers (vary in physical width with latitude); a single directed coast metric
(can miss unmatched islands); silently refitting components independently
(changes authored geography).

## Preservation, provenance and validation

Inputs are read-only. Native masks must match their existing SHA-256 and boolean
stats sidecars. The world mask, constants, component IDs, fit file and any candidate
transform get recorded hashes; the cached world mask has no assumed independent
integrity guarantee. Component existence and approximate saved union area are
checked. Outputs always require a new directory. No arrays or prior outputs are
overwritten, and every report carries `_meta`, geometry and script hash.

Synthetic checks cover equatorial and high-latitude distances, dateline shortest
paths, pixel centers, empty-distance semantics, cardinal rotations, fixed
placement under off-center lake exclusion, periodic connectivity and matching
external coasts with an interior lake. These check correctness of geometry and
mask separation, not artistic correctness of a refit.

No new canon figures, refitted positions or habitability changes result from this
code update. Kethara is the first intended real-data diagnostic and later refit
pilot. Candidate positions require visual review before any stitch uses them.
