# Claude starting instructions for the Cëaroi medium update

The author has chosen the medium terrain update. Read [HANDOFF_PLAN.md](HANDOFF_PLAN.md) in full, [AUTHOR_REQUEST.txt](AUTHOR_REQUEST.txt) for the exact direction and subsequent clarifications, and [SOURCE_MAP.md](SOURCE_MAP.md) for the implementation entry points. Follow the project's physical-model master prompt and current ruling chain. This package is a handoff plan; no implementation was launched by its authoring agent.

Begin by refreshing the current state. Physical update runs take place **after the stitch and bathymetry creation finish**, using the completed R108 cliff/island refits and completed Stage H islands. Do not assume the historical S12_rollout_v2 arrays remain the latest candidate. Preserve those arrays as audit evidence.

The required work is:

1. Correct equal-scale comparisons, shared colour ranges and unexaggerated diagnostics before judging physical improvement. Preview resolution is not a terrain defect.
2. Diagnose and selectively repair repetitive comb cuts, valley/ridge orientation, excessive lobing and artificial terrain joins. Use valid saved evolution where possible. Do not replace the terrain with noise, blanket erosion or smoothing. Keep at most two compact documented comb oddities; preserve legitimate geological directionality.
3. Extend selected computed fjord valley complexes into the authored channels. Select 40% of eligible complexes by count with a reproducible size bias. Set each selected complex's land-side mouth to 100 m below sea level. **Treat all its branches**, inheriting depth at each fork without resetting to −100 m. Moving upstream, reduce depth by **5 m per 8–15 km** along the valley, continuously, until the actual valley ends or the bed naturally emerges to sea level/above it. An uninterrupted full 100 m rise would span 160–300 km; do not extend a short valley to force that length. Keep the exact branch/selection/termination ledger and marine connection.
4. Derive rivers, catchments, discharge, mouths and deltas from the updated physical surface. Remove both old-mouth candidate generation and snapping. Verify ET ≥1, KG ≥2 independent qualifying super rivers and LP ≥1 under R97. Save actual final paths, mouths, branch flows and water-reach checks; route again after surface changes.
5. Join appropriate terrestrial and submarine detail at fjords, estuaries, deltas and island flanks. Keep bed elevation separate from water level, update wet masks and affected assembly/hydrology, and preserve explicit marine controls.
6. Validate each stage and the final assembled candidate, retaining raw gate failures and attributed exceptions. R108 already authorizes cliff collapse; other unresolved author choices remain distinct from implementation repairs.

The handoff separates author requirements from proposed calibration choices. In particular the 40%, −100 m, all-branch treatment and 5 m per 8–15 km grade are requirements, while eligibility thresholds, selection weight, numerical sampling criteria and screening metrics are proposed pilot settings. Do not silently promote the latter into canon.

The previous audit did not prove a physical upgrade. First build representative pilots: a raised coastal fjord with forks and heads; a complete mixed island; a large mountain/transition catchment; both KG super-river systems and recipient delta/marine windows; and quiet/geometry controls. Record unsuccessful attempts and show the resulting fields. The small inland KT test in the historical audit is not a coastal-fjord proof.

Use the logical worker packages in the plan, with an independent reviewer and one integrator. Workers write separate versioned outputs; the integrator controls shared root files and production pointers. Do not launch overlapping full chains. After the pilots pass, issue a measured compute pre-flight and validate at most one affected full evolution tile before scaling up. Reuse actual valid checkpoints, not forced signatures.

Hand back the implemented producers and derivations, reproducible candidate generations, measured improvement, final branch/river/marine ledgers, independent gates, current unresolved decisions and exact continuation instructions. Preserve the existing computation and all expensive new intermediates.
