# Author rulings — 2026-09-20 (R33)

Recorded by the integrator (S8). Authority: the author's session statement of
2026-09-20 — *"ADQ17 option c accepted, as well as fix on ADQ18 proceed."*

## R33-1 — LP glacial realization: ADQ-17 option (c) ACCEPTED

The round-3 ~50% cold-latitude glacial directive is realized on LP with a
SUB-DISTRICT overlay: seeded connected chunks of LP-E037's (v6 LP-E036's)
cold-latitude (|lat| > 55°) blocks are selected, in stable-seeded order,
until the glacial share of LP's cold lake-district area is closest to 50%.
The boundary is latitude + seed, deterministic and area-weighted — not
invented geography. Author-designated glacial instances (LP-E038 / v1 E035)
always count first and are never deselected. Everywhere else the corrected
v7 record-level selector stands (Kethara 50.7%; KG-E031's erroneous 43°S
default stays dropped). **(impl)** Realized as a dedicated overlay product
(`glacial_overlay_20260920_v1`), the audit's "overlay that can cross
district boundaries" architecture; it supersedes the v7-embedded `glacial`
field as the consumer-facing overlay.

## R33-2 — Polnaria graticule furniture: ADQ-18 fix APPROVED

The graticule text/line furniture (latitude labels 70/75/80°S, dotted
parallels, dashed meridians) is clipped from the Polnaria land mask as a
new partition generation (**partition v4, Polnaria sheet**; the other ten
sheets remain partition v3 — their inputs are untouched). Mechanical
detection per the ADQ-12 precedent, conservative: only components already
UNASSIGNED by the v7 coverage policy (no land adjacency) that are thin
(half-thickness ≤ 3 px: dotted/dashed line work) or sit on a 5°-multiple
graticule ring (label glyphs); anything not demonstrably furniture stays
land. Verification plate published with the clip overlaid on the source
art. Downstream: the Polnaria heights sheet is rebuilt on partition v4
under the full v13 invariant suite; districts consume the corrected mask at
their next generation (v7's coverage already excluded these components from
every district).
