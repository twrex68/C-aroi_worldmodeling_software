# Claude handoff for bathymetry creation on the stitch

Updated 1 October 2026. **The author's next Claude step is detailed bathymetry creation on the new stitch.** Complete the current land and island inputs needed for that assembly, build the marine candidate, then pass the assembled land and sea to the already requested medium terrain update. This handoff updates the September instruction package; it does not launch a physical run or promote any candidate.

Read [BATHYMETRY_CREATION_INSTRUCTIONS.md](BATHYMETRY_CREATION_INSTRUCTIONS.md), [CURRENT_STATE_AND_AUDIT_CROSSWALK.md](CURRENT_STATE_AND_AUDIT_CROSSWALK.md), the [reference atlas](REFERENCE_AND_FEATURE_ATLAS.md) and the [build contract](PROTECTION_AND_BUILD_CONTRACT.json). Follow the live physical-model master prompt, current manifest and newest rulings. The contract still needs actual spatial masks, input hashes and calibrated tolerances before production.

## The order of work

1. **Resolve the new land stitch.** Freeze completed post-R108/R110 continent outputs, the completed R109 Stage H island surfaces, geometry and ownership, water identities and the selected structural marine bed. If the new stitch is already complete when this is read, validate and use it. Otherwise complete its base assembly as the immediate prerequisite. The September stitch is not an acceptable substitute.
2. **Create bathymetry now.** Preserve authored and climate-supporting controls, construct connected marine provinces and fine relief, realize the R109 reefs, and join existing island roots, fjords and estuaries to the actual new coasts. Keep present river-dependent deposits and exclusions traceable to their provisional routing inputs.
3. **Complete the marine phase.** Validate the new assembled candidate, preserve the detailed fields and incremental rebuild dependencies, and deliver a clear marine acceptance and exception report. This completes bathymetry creation for the next phase; it does not certify that the later river/fjord update or final coupled world is already complete.
4. **Run the medium terrain update afterward.** Use [its handoff](../s12v2%20audit/medium_handoff_v1/HANDOFF_PLAN.md), including the author's all-branch fjord rule and terrain-derived rivers. Refresh only affected coastal/marine dependencies, then rebuild the affected stitch tiles and run final combined checks. The final 32k release follows this integration.

This ordering resolves a dependency trap in the older final-assembly instructions: the **base stitch** supplies geometry to bathymetry; the **final stitch** packages the completed marine and later terrain/hydrology results. Do not demand final fine bathymetry before allowing the base stitch to exist.

## Bind the actual inputs before any production run

The inspected live state still selected `v3_new_world/modeling/intermediates/rf1/world_stitch_20260921_v1` and `bathymetry_20260922_v7`. The inspected stitch script hard-codes old v14/v15 land. No replacement stitch was found during this document review. The latest handoff names intended refit targets, but several target folders were not yet present. **A planned tag, a running log, a frame or an outline is not a completed physical input.** Refresh this observation when execution begins.

Use the candidate table in the crosswalk as a resolver checklist, not a highest-version glob. For each entry record the exact array, partition, metadata, completion evidence, raw gates, inherited exceptions, input/code hashes and any later replacement. The integrator must reconcile a stale manifest with later completed rulings before selecting a source. Freeze one internally consistent manifest for this run.

Keep bed elevation, water level, land/ocean/lake identity, sediment and reef attributes separate. Preserve native land and marine data; generate against physical coordinates on the stitch, not a coloured map. Reuse the current sheet geometry adapter, Polnaria's approved polar handoff and the one Farhold group frame. W-ISL-03/04 is one land body with retained lobe identities.

## Required changes from the September bathymetry plan

- **Realize the approved reefs.** R109 rule A is coldest-season SST ≥18 °C. Exclude a coast within `20 km × sqrt(Q / 1,000 m³/s)` of a mouth carrying Q ≥1,000 m³/s. Apply the adopted types, including some Solis barrier segments and lagoons. Preserve Titha's authored NW reef and narrow bay inlet. New reef geometry has a named author-authorized edit mask; it is not forbidden by the older blanket reef lock.
- **Preserve actual ocean controls.** Minith, northern sills and walls, circumpolar passages, adopted trenches, productive shelves and goal-supporting geometry remain protected. The experimental v8 ridge is not selected. Reef creation does not authorize climate retuning, moving a sill or adding a hotspot.
- **Prepare for moving mouths.** Current outlets are provisional marine inputs. Record their routing generation, full paths where available, actual endpoints, discharge and confidence. Do not cement old mouths into canonical fans or reef exclusions. The later medium update derives rivers from terrain, removes old-mouth seeding/snapping and verifies ET ≥1, KG ≥2 independent qualifying super rivers and LP ≥1.
- **Prepare for new fine fjords.** Keep per-feature marine connector records. The later update selects 40% of eligible complexes, biases selection toward larger ones, sets each selected complex's land-side mouth to −100 m relative to sea level, and treats every branch. Depth decreases continuously by 5 m per 8–15 km upstream; branches inherit fork depth. This bathymetry step does not carve those future land corridors early.
- **Use the audit's diagnostic rules.** Compare equal physical extents at equal final displayed km/pixel, with a common depth palette, illumination, scale bars, padded missing coverage and unexaggerated grayscale. Flat-blue rollout water is no evidence about stored seafloor quality. Failed delta/erosion trials are evidence, not approved producers.

## Build and review in bounded units

Start by delivering `bathymetry_input_manifest.json`, the spatial protection/authorized-edit atlas, a province and feature graph, the reef ledger and the measured pilot pre-flight. These are proposed output names, not files already produced by this package. Respect the master's compute pre-flight and any go-ahead already in force; do not seek another blanket approval for this instruction request.

Pilot a shelf–canyon–fan sequence, a ridge/fault province, a quiet basin, a Farhold island flank, a reef/lagoon/inlet, a current fjord-to-sea join, a river-dependent coast and no-edit controls at critical passages. Include tile corners, longitude wrap, a proposed deposit intruding on a guard, and a missing/changed routing dependency. Reject or isolate failed cases before ocean-wide generation.

Use global feature identities and seeded physical geometry; begin with 2,048-pixel cores and reduce to 1,024/512 if the measured memory budget requires it. Halos follow each operator's actual reach. Shared canyon, deposit and passage graphs cross tiles; solve their dependencies before committing tile interiors. Checkpoint by process and tile with dependency hashes, atomic writes and read-back verification. Resume from valid copies, never from a mutable archive or by forcing a checkpoint signature.

Report a feature-rich ocean through regional variety and supported scale, including quiet sedimented floors. Uniform roughness, decorative noise, repeated cones, rings, combs, false survey stripes and metre-scale features enlarged to kilometres fail the naturalness review. The retained atlas supplies 14 recipes spanning 25 marine feature families.

## What to deliver to the next Claude step

Deliver numeric marine tiles and regional refinements, their structural parent, bed/water/material fields, protection and authorized-change reports, reef and sediment ledgers, connected feature graphs, and a source-resolution map. Include measured consumer-interface comparisons, independent boundary/file checks, native and equal-scale reference plates, rejected attempts, exact resume instructions and a manifest of every generated tile.

Also deliver `coastal_dependency_ledger.json` and `medium_update_handoff.json`: each provisional mouth, fjord connector, reef exclusion and deposit must name its source generation, dependent features/tiles, replacement rule and required rechecks. A later mouth move must invalidate its affected fan, sediment and reef products without regenerating unrelated deep-ocean terrain. Reevaluate reef eligibility after the new routes; do not silently erase an explicitly authored reef if a new conflict appears—locate and report that conflict.

Keep three statuses separate: **marine phase complete**, **combined terrain/hydrology/marine integration complete**, and **final coupled/release acceptance**. Required failures cannot become passes because a picture looks finished. Explain inherited land exceptions, new marine failures and authorized changes separately. The integrator alone updates shared production pointers after the applicable acceptance; preserve every expensive intermediate and refresh provenance and the generation registry.
