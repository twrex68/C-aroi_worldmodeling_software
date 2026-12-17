# Continuous receiving elevations across regional joins

16 December 2026 · join106 · Engineering diagnostic only

## Question

[shift105](../shift105/REPORT.md) identified dry stops in the untreated strip between independently conditioned elevations and exterior terrain. Here the same 9,230,007 starting cells, three partition widths and six unmodified relief99 perturbations are evaluated with the intervening terrain solved on both sides. The annual or instantaneous flow through a channel is outside the scope of this experiment.

## Implementation

Reused the domain104 5,870 × 6,250 native footprint covering all routed groups. The 136-cell observation collar of shift105 remains inside that footprint. Extended terrain comes from the unchanged net82 reference. A river contact uses the verified downstream reach, water uses its existing stage, and the corrected Riftlands floor and three registered approaches override the superseded drawing interpretation. The outermost row and column on each side are observable open edges. They provide no receiving elevation. No unknown outlet or artificial wall was inserted at a partition.

The [exterior solve](outer_r1/out/outer.json) gives initial elevations for 7,583,740 outer land cells from 115,810 adjacent controls, with the entire observation rectangle temporarily unavailable. Of these land cells 2,565,643 changed relative to the bank-constrained request. These are upper bounds on the minimum required elevations and can decrease when interior paths open.

For each variation we reconstruct the full P2 contributing set, its immediate neighbors and their original winning descent steps. These and the original protected margin, authored channels, stages and rim constraints are held. The perturbation, floor requests, bank minimum and nominal grade of 0.04 m/km match shift105. Moving the partition changes where information is exchanged. It does not move the physical sample, perturbation field or controls.

1. Independently initialize the interior and adjoining land for each join at offsets 0, 32 and 128 relative to the former regional frame. Keep the same nominal four-cell inset. This time land on both sides participates.
2. Starting downstream, update each editable elevation to the larger of its own requested minimum and the lowest neighboring receiving elevation plus the prescribed distance-dependent rise. Sweep the exterior first. Changes inside a region propagate in elevation order. Exchange lower receiving elevations across the join until neither side improves. The preserved rim rule is applied after grading.
3. Check every eligible cell against that minimum relation, count unsupported components, and compare every resulting height across the three separate solves. Retain exact float64 differences against shift105 and the common exterior, with a SHA-256 digest for each reconstructed array.
4. Reassemble each surface from disk. Trace actual steepest physical descent through the former observation boundary and all adjoining ground. Report dry stops, contact with the outermost frame, and protected or unverified endpoints separately. A mapped channel or waterfall approach is a network handoff. These tests do not validate continuous raster beds, split discharge or erosion.

[First three variations](first_r1/out/trials.json) · [Second three variations](second_r1/out/trials.json) · [Readback](read_r1/out/summary.csv) · [Width and endpoint detail](read_r1/out/detail.json) · [Persistent stops](read_r1/out/interior.csv)

The actual downstream endpoint arrays are in the readback job. In the trial files the first two relaxation counts describe initialization on each side. Further counts describe boundary exchanges. These count updates, which can revisit a cell. All pooled counts are repeated starting cells over six cases, not distinct streams or discharge.

## Findings

| Variation | Dry at shift105 width 128 | Recovered | Still dry | Changed basin among resolved | Sample heights changed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 173 × 5 | 7,333 | 6,880 | 453 | 1,809 | 3 |
| 173 × 20 | 10,242 | 10,205 | 37 | 1,741 | 3 |
| 307 × 5 | 2,639 | 2,541 | 98 | 1,686 | 1 |
| 307 × 20 | 8,432 | 8,267 | 165 | 1,689 | 1 |
| 461 × 5 | 3,016 | 2,637 | 379 | 1,702 | 0 |
| 461 × 20 | 3,166 | 3,099 | 67 | 1,703 | 0 |
| Pooled | 34,828 | 33,629 | 1,199 | 10,330 | 8 |

All three partitions produced identical elevations in each variation. Every local minimum equation passed and every editable cell had construction support. The observed hydrological results are from open steepest descent on the reassembled grids. Each reconstruction matched its stored digest. No previously resolved evaluation start became dry. The largest sample elevation change was 0.03006 m. This is a downstream integration result. It makes no claim about visual quality.

In each widest partition, all 5,986 immediate exits from constructed ground reached known receivers, with 390 ending back inside. At all three widths, zero interior starts reached the outer frame. The wider constructed region still has 3,422–6,263 dry starts per run, all terminating on frozen ground. Beyond the common observation rectangle, 303,210 exterior starts per run reach the outermost frame. They remain explicitly unresolved. They do not receive any of the scored interior flow. The result is regional.

All six runs retain the 9,940-cell P2 contributing mask and all 2,000 P4 routes to Carrand. The readback checks the fixed water and channel levels, both Ertu openings, grouped receiving codes for the existing river strokes, and protection of the corrected rim and floor. The western fork remains a dual handoff. None of the constructed starts enters P2 or bypasses the rim. No authored edits were made.

### Interior stops

All 73 case/site entries retained exactly the same upstream counts at the same endpoints. All had equal-height neighbors and no lower neighbor on the historical field. Of 1,199 starts, 87 end on the pre-existing protection margin and 1,112 elsewhere on the additional frozen P2 fringe. These cells were preserved during construction to prevent unwanted P2 capture.

A [separate flat search](flat_r1/out/paths.csv) follows actual steepest descent where present and permits an equal step only at a stop. It considers all such branches on the common observation rectangle. It reports reachability and leaves all elevations and routes unchanged.

- 997 starts have a descent to Carrand or Ertu avoiding the protected margin. Some have a competing P2 path if the margin is opened.
- 48 more can reach Ertu only when traversal on the protected margin is permitted in the probe. That probe also finds a P2 alternative.
- 125 have only P2 as a reachable endpoint. Such a connection would change protected membership and is rejected.
- 29 have no reachable endpoint under the tested rule.

### Basin transfers and decision

All [10,330 grouped changes](flat_r1/out/switches.json) among 55,345,214 comparable starts are from northern lake contacts to marine contacts. The former receiving classes are Carrand (3,965), Wuran (1,994) and Osul (4,371). Keys encode 100 times the former class plus the new one. These are generated first-contact changes. No through-lake flow, violation of a specified river or correct northern water partition can be inferred from these codes alone. Their consistent direction warrants a check against the current shoreline and signed water stages before interpreting them as improved drainage.

Retain the two-way boundary solution for engineering comparisons. Next check the first point of divergence for the northern changes and test a protected flat traversal that preserves the entire P2 mask. Keep unsupported and ambiguous exits visible. Do not lift or cut the protected ground. Hold erosion pending those checks.

[Job receipts](jobs.csv) and [source and array hashes](identities.csv) cover five supervised jobs, 349.05 seconds and 74,347,338 logical output bytes. All jobs exited successfully. Both obligation gates allowed each job with standing warnings for 54 unlocated obligations and unresolved corridor extents. The verification is limited to tested controls. No production attempt, new visual candidate or terrain acceptance.
