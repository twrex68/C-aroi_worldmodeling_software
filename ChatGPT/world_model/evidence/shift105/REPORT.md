# Shifted boundaries and regional elevations

16 December 2026 · shift105 · Diagnostic only

## Experiment

The six relief99 variations use seeds 173, 307 and 461 at 5 m and 20 m. The same 9,230,007 cells are scored in every comparison. The common frame adds 136 native cells on each side of divide98, including eight cells beyond the largest shift. Heights on the outer support come from the existing net82 ground. No new noise was introduced outside the original perturbation footprint. The archived saddle100 layers provide the same pre-grading elevations for the original editable cells. The earlier relief99 surface supplies fixed controls and background elevations.

Each variant includes four tests.

- **−1** is the historical relief99 elevation field evaluated with the common extended receivers. This case checks the contribution of the reconstruction as a whole. Earlier domain104 possible paths and basins101 graph-graded surfaces are separate experiments.
- **0** solves connected editable land around all verified water and river contacts within the original rectangle. This also admits previously unbuilt adjoining ground. It isolates the new construction from the boundary shift.
- **32 and 128** move the construction boundary outward on all sides. These use the same elevation requests, bank floor, fixed channels and receiving stages. The exclusion strip remains four cells wide. Distances in the stop inventory are relative to the nominal frame. The first excluded inside row lies three cells from the frame.

The existing regional solver raises ground as little as its lower bounds permit while building a downhill connection to a seed. It retains the prior 0.04 m/km construction grade and nominal pitch, then closes the exterior rim. The readback uses steepest descent over physical neighbor distances on the open surface, without clipping at construction boundaries. A cell can therefore have a constructed path and still flow to lower untreated ground. An admitted channel uses the verified domain104 reach connection. Water, the arms of the western split and the three waterfall approaches remain distinct. Tests measure handoff and terrain routing. They do not simulate split hydraulics or erosion.

## Protection

The first worker used a 2D mask on a flat array. After correcting the indexing, the first unguarded expansion exposed a real conflict in the generated surface. Of 2,476 constructed starts entering P2, 43 were in the fixed evaluation footprint. The result was rejected. A third preflight showed the protection fringe overlaps the scoring footprint. Those cells must remain scored.

The revised construction traces the full contributing set of P2 in the common reference, preserves its heights, its immediate neighbors and the winning downstream step for those neighbors. This preserves the slope that keeps adjacent ground outside P2. The solver checks the complete P2 membership mask against the reference for each treatment. No authored feature was moved. P4 is checked separately at all 2,000 starts. None of the failed trials is used for scoring.

## Results

The construction boundary causes most unresolved routes on the fixed sample. The same 73 interior case/stop combinations retain the same coordinates and upstream counts at every construction width. They account for 1,199 starts pooled over six runs. All other dry starts stop in the ungraded perimeter strip one to three cells inside the moving frame. Both shifted treatments have zero dry stops within four cells of the old frame.

| Variation | Historical | Rebuilt at 0 | Shift 32 | Shift 128 | In the 128 strip | Interior |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 173 × 5 | 38,832 | 13,260 | 9,515 | 7,333 | 6,880 | 453 |
| 173 × 20 | 41,453 | 17,114 | 11,726 | 10,242 | 10,205 | 37 |
| 307 × 5 | 52,366 | 20,230 | 5,570 | 2,639 | 2,541 | 98 |
| 307 × 20 | 40,291 | 19,464 | 7,991 | 8,432 | 8,267 | 165 |
| 461 × 5 | 30,625 | 8,636 | 13,758 | 3,016 | 2,637 | 379 |
| 461 × 20 | 33,308 | 11,542 | 23,583 | 3,166 | 3,099 | 67 |
| Pooled | 236,875 | 90,246 | 72,143 | 34,828 | 33,629 | 1,199 |

Counts are upstream starting cells with dry endpoints. Repeated starts across runs do not represent distinct rivers or discharge. Width 128 recovered 67,340 starts relative to 0 and lost 11,922 that had a valid destination. Among starts resolved on both surfaces, each 32 shift changed zero grouped destinations and each 128 shift changed one. The nominal margin is not a guarantee of stability. The widest solve leaves 521,488 to 530,782 dry starts per run among roughly 13.27 million constructed cells, including land outside the evaluation sample. Erosion remains on hold.

The separate downstream walker reproduced every stored endpoint on the six widest surfaces. Each preserved the 9,940-cell P2 contributing mask, all 2,000 P4 routes to Carrand, the fixed strokes and stages, two Ertu openings, and the receiving codes for the waterfall and western arm contacts. All 58,602 new samples match their source levels. No protected entry or rim bypass from the solved land survived. The 1,199 residual interior starts include 87 ending on the protection margin. These are dry contacts, not entries into P2.

The three paired 5 m to 20 m changes switch 38,220, 35,548 and 128,223 grouped destinations among resolved starts respectively. Of these 16,208, 7,208 and 1,710 involve the western fork. Rerouting due to relief still matters. Median three-by-three elevation range changes by less than 0.004 m relative to the historical field, but individual elevations differ by up to 90.04 m. The maximum raise over the pre-grade request reaches 277.07 m. Local shape and visual fidelity remain unproven.

## Decision

Carry continuous downstream profiles across construction boundaries before the regional solve. At each open contact, use the next adjoining region's actual downhill continuation to supply the receiving elevation. For unresolved connections solve both sides together until they reach verified water or a channel. Keep the full open-surface readback and repeat the shifts, including the wider constructed area. Diagnose persistent interior stops separately with the P2 controls fixed. Avoid treating a larger rectangle, a closed perimeter or a routing override as a repair.

Six supervised jobs including the three retained failures used 287.76 seconds and 915,602,376 logical output bytes. Both gates passed with standing warnings covering 54 unlocated obligations and unresolved corridor extents. The checks apply to tested controls only.

## Evidence

- [Summary by variation and width](audit_r1/out/summary.csv) and [dry stop coordinates](audit_r1/out/stops.csv).
- [Independent readback](audit_r1/out/readback.json), [cross-variation transfers](audit_r1/out/variations.csv) and [channel level check](audit_r1/out/links.json).
- [First batch](west_r1/out/summary.json) and [second batch](east_r1/out/summary.json). Each retains the 128-cell rebuild as a float64 array and endpoint and code arrays for all four comparisons. The batches are scheduling groups, both cover the same geography.
- [Supervised jobs](jobs.csv) and [hashes](identities.csv). All observations remain nonbinding. No new candidate, layout, production build or erosion.
