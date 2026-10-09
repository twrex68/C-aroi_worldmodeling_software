# Author ruling R103 (2026-09-26, S12): batches 18 and 19 answered — LP-3 as fjordland, the further tilts, the kinds, the pass rim, the proof readings; the ET/LP REBUILD go

Recorded by the integrator (S12, Opus level; R14-5). Chain: … R101 → R102 → **R103**.

## The author, verbatim

> *"ADQ124 through 128, option a.  rebuild go"*

(In the session, 2026-09-26, after the delivery of `CEAROI_S12_HANDOFF_2026-09-26b.md` §5a (the rebuild pre-flight)
and batches 18–19 in `AUTHOR_DECISION_QUEUE.md`.)

## R103-1 — ADQ-124 (a): LP-3 is fjordland high country

The R94 fjord upland's southern tail is extended over LP-3 (the provinces LP-RC105, 106, 113, 165, 248 between the
two central ranges either side of the Carrand): its ground takes the R94 "ends" level (average 700 m, heights 1,000 m)
and tapers south beyond the region. *(impl)* a fjord-regions generation v2 (`c1_fjord_regions_v2`: v1's regions plus
the named bound region as an extension with the end-of-profile coordinate and a southward taper), read by Stage C v17
unchanged; Stage C's regions then leave LP-3 to the fjord upland (regions never overwrite upl_type 1).

## R103-2 — ADQ-125 (a): the further directional wordings are tilts

UA-3 "softening to the north" → tilt toward 0°, drop 0.5; KE-2 "roughen and raise to the north and east" → lower
toward 225°, drop 0.5; SI-3 "gentle sloping from the west" → from 270°, drop 0.5; LP-8 "fades to a high plain" →
drop 0.3 (270°). LP-1 and SI-2a stay untilted (no compass bearing in the wording). *(impl)* the regions file v2
(`c1_rough_region_bindings_v2`); of the two sheets in the rebuild only LP's field changes (LP-8).

## R103-3 — ADQ-126 (a): the kinds as assigned

The per-entry kind table of `rough_region_bindings_all_v1.md` stands (ALT-4 and LP-3 as hill and valley — LP-3 now
under the fjord upland anyway; LP-2 raised ridge and hill; LP-5 hill and valley; LP-8 raised plateau; SI-1b raised
plateau / canyonlands; SI-2a hill and valley; SI-2b raised plateau; UA-1 raised plateau; UA-3 hill and valley; KG-3
canyon and hill).

## R103-4 — ADQ-127 (a): the pass rim as built, judged on the full-sheet plates

Driver v20's held rim (range and lone cells within one cell of the pass complex and 15 km of the crest, at crest +
tolerance + a seeded 0–60 m undulation) stands; where it reads as a one-cell wall on the rebuild's plates, a wider
held divide following the range's own crest line is the v21 candidate.

## R103-5 — ADQ-128 (a): two readings confirmed

The counter-climb limit is 10% of the route's total relief (both drops); the rim reach is 15 km (the frozen proof's
foot distance).

## R103-6 — The REBUILD: go

Chain P4 (ET → `*_20260926_v6_ela_tarem`) runs on the tracked field `uplift_field_20260926_v5_ela_tarem` (nothing in
batches 18–19 touches Ela Tarëm); chain Q5 (LP → `*_20260926_v7_lp`) runs on a new LP field
(`uplift_field_20260926_v6_lp`: Stage C v17 with the regions file v2 and the fjord regions v2) once R103-1/2 are
built and proven. Driver v20 with `--plateau-hill-ceiling --plateau-hill-base-fit --pass-saddles --lone-prominence`;
fresh tiles; Stages E to the plates as chains P3/Q4; the D27 measure; the review plates for the author.
