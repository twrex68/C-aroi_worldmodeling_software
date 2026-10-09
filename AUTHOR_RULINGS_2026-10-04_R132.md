# Author ruling R132 (2026-10-04): the flagged orange mark is AUTHORED structure — two secondaries with inward-pointing sub-branches, not an orphan artifact

Recorded by the integrator (S13, session ce718594). Chain: … R130 → R131 → **R132**. Source: the author's reply to the
L2-a2 confirmation plate (`Review/overlays and ai output/S13_compositions/PLATE_L2-a2_confirmation.png`), on the
component-565 mark flagged there.

## The author, verbatim

> *"in the reference image i provided the orange plob is two secondaries going right and left off the primary each
> with their own secondary pointing back inward but not touching each other."*

## R132-1 — the reading

1. The mark (component 565 in the stroke extraction) is **not** an orphan branch and **not** drawing imprecision.
   It is **two secondary fjords branching off the primary trunk** (L2a1_trunk_34, the trunk the mark sits against):
   one going **right**, one going **left**.
2. **Each of the two secondaries carries its own sub-branch** (a tertiary) that **points back inward** — toward the
   other arm — **but the two do not touch**: the gap between their heads is deliberate.
3. The L2-a2 treatment of this mark (centreline straightened to a chord + a 293.61 km least-cost connection) is
   **discarded**.

*(impl)* Control version **L2-a3** = L2-a2 with only this feature group rebuilt:

- The drawn loop's own geometry is the guide (rough guide, per R131): its **left limb** becomes the left secondary
  and its **right limb** the right secondary, each springing from a junction on trunk_34 where that limb's proximal
  end approaches the trunk; the **inward-curving distal portions** become each secondary's own sub-branch, ending
  short of each other so the heads never meet.
- The four pieces are tier **authored_stroke** (they are the author's drawing, now correctly read) and get the same
  R131 organic-bend treatment as other authored lines; widths/depths from the standard secondary/tertiary stations.
- Everything else in L2-a2 is unchanged; only the removed artifact_fix feature's carve is dropped and the new
  features' carves added, recombining from the saved per-feature results (no full re-carve).
- A new confirmation plate (`PLATE_L2-a3_confirmation.png`) with a dedicated zoom on this structure returns to the
  author; the standing question ("carve this in the pilot?") then applies to L2-a3.

## R132-2 — the branching structure was lost in extraction (the author, same evening)

> *"I don't believe you read the overlay carefully you seem to have lost much of the branching structrure in what
> you provided."*

**Confirmed as an extraction defect:** the L2-a2 stroke extraction reduced each connected drawn component to its
single longest path, so wherever the author drew a trunk with branches touching it as one stroke, the side branches
were silently dropped (component 565's self-looping centreline was the extreme case of the same mechanism).

*(impl, folded into the L2-a3 build)* The extraction is replaced by full skeleton-graph decomposition: every stroke
component skeletonized, the skeleton graph split at junctions into trunk + ALL branch polylines (red = main trunk +
authored branches; orange = branch + sub-branches), junction topology preserved, only sub-stroke-width spurs dropped
(floor reported). A **coverage audit gates the carve**: share of drawn ink within 1 and 3 native cells of an extracted
centreline, with a QA image of uncovered pixels — effectively 100% of the author's ink must be represented. The
counts delta against L2-a2's 36 trunks + 121 tributaries is reported, and the carve re-runs for every changed feature.
