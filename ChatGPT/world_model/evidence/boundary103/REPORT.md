# Regional boundaries and downstream coverage

16 December 2026 · boundary103 · Diagnostic only

## Common domain

Replayed basins101 base plus both treatments of the same six relief99 variations. Applied the retained face closure after grading. No new surface, changes to authored geography or adoption of generated heights. The native frame is 4,650 by 3,550 cells, with 9,230,007 editable starts. Counts are starts, not distinct rivers, flows or physical areas.

trace_r1 uses one open domain for independent downhill routing and the boundary graph. Every contact records its actual next destination, including a possible return to editable ground. The earlier list of 104 approved exterior continuations is no longer an exclusion mask. The graph contracts those paths, preserving their destinations. It does not reroute cells to a different neighbor at the edge. The test exercises the same terrain in panels, not independently regenerated elevation fields.

- Each of the 13 whole-region runs agreed exactly with a tiled replay for both the immediate receiver and downstream endpoint. The baseline also passed the second layout. The 2 by 3 layout uses nine-cell halos, the 3 by 4 layout uses 23-cell halos and reverse dispatch. Each checks 158,682 or 659,951 duplicate receiver observations. Coverage includes actual overlapping land, not just shared terminal IDs.
- Five exterior contacts reach Osul in the baseline, alongside 69 Carrand and 35 marine contacts. Of the potential exterior cells, 9,035 reenter the editable area. Actual used exits are counted separately. Keeping Osul available preserves 448 baseline starts and 377 to 481 starts per variation. Osul has a distinct receiving stage. No new lake transfer has been inferred.
- All 2,000 P4 routes reach Carrand. The open traces reproduced audit102 first-contact counts and preserved P2 and the closed rim outside the three waterfall approaches. A registered approach remains a handoff rather than a water body.

## Exterior spill checks

spill_r1 independently computes the lowest crest required for connection to a mapped receiving feature and to the unresolved frontier. The frontier includes the frame and unregistered river ink. Protected margins and the rim are excluded. The two costs include the starting elevation. Equal costs may merely reflect that the start itself is high. They cannot identify a unique pass.

Overlapping blocks independently check each minimum against its eight neighbors. The parent paths must terminate at a seed, with no cycles. This verifies a possible path at the computed level. It does not authorize filling a low, moving a ridge, choosing a direction among tied basins or assuming a new lake. No spill heights were applied to terrain.

The baseline's 61,015 dry starts end at 4,532 distinct exterior stops. Of the starts, 8,284 have a known path below the competing frontier level, 48,830 tie, 1,426 reach the frontier earlier or lack support, 2,473 stop on unregistered ink and two stop on the protected margin. Retain all five classes. A path can reach a known feature on flat ground while another frontier route competes. Record those as provisional.

## Downstream network

The earlier approach stops reported in audit102 are represented by explicit directed links, using falls84 paths, split85 crossings and registered native approach heights. The two exits at the western split are separate. The seaward path terminates on marine water. West reaches Sil Noxa, northeast reaches Sil Inferma and east reaches Sil Arctinis through the recorded lip and floor crossings. Each mapped reach descends in station order. The floor elevations are prior experimental profiles, evaluated at the geodesic distances of the drawing stations. Additional terminal profile samples remain in the original data. The analytic handoff alone does not prove continuous raster beds, branch discharges, or erosion readiness.

flat_r1 exposed a sample-count mismatch at the terminal profiles. flat_r2 verified the distance-based comparison, then rejected a flat-routing rule allowing local exits without checking their full downstream continuation.


## Verified flat continuations

The rejected local rule sent 13 baseline starts and 12 to 57 starts per variation into protected P2. No rim crossing occurred in that comparison. The bounded iteration in flat_r3 stopped before convergence. flat_r4 traverses backward from known receivers until the queue empties. It retains existing descents and only connects stopped exterior cells to equal-height neighbors with a verified continuation. It excludes unresolved ink, protected margins, the closed rim and frame from new paths. The check preserved every already resolved endpoint, P4 to Carrand and zero P2 or closed-rim entries in all 13 cases. This traversal was regional. The panel equality test above applies to strict downhill routing.

Of the original 61,015 baseline starts, 52,366 can reach a registered contact this way, leaving 8,649 dry. Only 8,284 also beat the competing frontier. Keep the other 52,731 unresolved for construction, including 44,082 with possible connections at tied cost. Equal-height traversal order cannot decide competing outlets.

The strongest sensitivity is s461 at amplitude 20. Free and shared leave 114,511 and 110,331 dry respectively, compared with 6,930 to 13,757 in the other ten perturbed cases. For 107,244 and 103,058 starts the frontier wins or known coverage is missing. The same problem survives both saddle treatments. There is no basis here for selecting a saddle policy or editing the authored geography.

## Next decision

Follow the high-weight s461 stops to distinguish missing downstream river registration from insufficient spatial coverage. Extend the affected adjoining reaches or frame and repeat with identical permissions. Keep Ertu lake entry separate from direct contact with either outlet. Verify actual channel transport and split allocation independently before constructing elevations. Hold erosion. No new production attempt, visual candidate or terrain acceptance.

## Evidence

- [Per-case accounting](results.csv) and [open panel traces](trace_r1/out/boundary.json)
- [Spill comparisons](spill_r1/out/coverage.json) and [flat routing](flat_r4/out/flat.json)
- [Reach stations](flat_r4/out/stations.csv) and [waterfall connections](flat_r4/out/connections.json)
- [Job receipts](jobs.csv) and [source and array hashes](identities.csv)

Six supervised jobs including three retained failures used 352.28 seconds and 23,798,132 logical output bytes. Both obligation gates allowed each job with existing warnings for 54 unlocated rows and unresolved corridor extents. Those warnings limit the geographic checks. No conflict found with tested authored controls.
