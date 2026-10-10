# Lake area, storage and water accounting

Continuation: the [current implementation handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_FINITE_CELL_AREAS.md>) and [finite-area guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/FINITE_CELL_AREAS.md>) record the subsequent footprint-integration milestone. Lake evidence/counts below describe their original recorded revision; selected cell areas do not yet supply a real lake mask or independently closed catchment budget.

Recorded 10 October 2026. These small maintained operators repair the accounting and convergence defects identified in the [hydrology review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/environmental_gap_audit_20260923/reviewer_terrain_hydrology.md>) TH-02 through TH-06. They are tested components, not replacements adopted into Cëaroi's production chain. The [lake milestone handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_LAKE_ACCOUNTING.md>) retains its original delivery and next-work queue; current continuation is linked above.

## Source reconciliation

The preserved `c1_l8_route_sheet_v16.py` first uses precipitation on the whole potential lake floor for its reservoir decision, later switches the dry floor back to land runoff, but sizes terminal water using the earlier input against E−P. Rain is therefore counted inconsistently. The exact audit example has floor area 10, upstream volume 80, rain depth 10, evaporation depth 30 and dry-floor runoff depth 2, in consistent arbitrary units. The old continuous equation yields area 9; the consistent wet/dry equation yields **100/22 = 4.54545…**. That is a source-confirmed counterexample; its effect on Cëaroi's real masks is still unmeasured.

The preserved `cearoi_route_v3.py` uses constant lake area and a universal empirical weir-width relationship. It iterates seasonal hydrographs for at most 400 years, then rescales their annual total whether or not storage converged. The dated LP report has three unconverged lakes. The new operator keeps constant area as an **explicit restricted geometry**, replaces the universal outlet law with a supplied rating table, solves the periodic initial state within a supplied bracket, and refuses failure without scaling outflow.

[R75-3](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-23_R75.md>) authorizes an external spring/aquifer contribution for ET lake 2. The old driver records an annotation without inserting water into its arrays. The new operator has a numerical, separately counted source input. Its tests use synthetic sources; **ET's real magnitude and seasonal allocation have not been supplied or adopted**. The old approximately 0.5 km³/year difference is not a current forcing measurement or an automatic seasonal distribution.

The author's [source index](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md>) remains incorporated through the [application crosswalk](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/SOURCE_INDEX_APPLICATION.md>): D9/D10 are future independent lake/reach analogues; P5/P7/P10/H1 guide small hydrology/erosion comparisons; P3 guides prescribed river/outlet topology. No external model code, dataset or weights were imported for this milestone. R139 supersedes the index's stale R138-pending line.

## Steady terminal-area interface

[lake_area.py](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/lake_area.py>) defines immutable `TerminalBand` records: logical ID, floor elevation, area in m², precipitation/evaporation/seepage/dry-runoff depths in **metres over the explicit period**. `terminal_wet_area` requires a world/lake/period ID, period seconds, upstream and source volumes, forcing/source provenance, an explicit band cap and absolute/relative volume tolerances. There are no project paths, implicit Earth year or map dimensions.

For potential floor D and selected wet subset W, the steady equation is:

```text
upstream + source + integral_D(q) = integral_W(E + seepage - P + q)
```

This replaces dry-land runoff on wet area. The exported ledger independently evaluates upstream, source, dry-floor runoff, direct lake precipitation, evaporation and seepage from their inputs and selected fractions. Outlet and storage change are explicitly zero for this steady terminal diagnostic. This explicit assumption cannot stand in for missing storage in a historical or seasonal dataset.

Bands must be ordered by floor elevation with unique IDs. Equal-height bands share one wet fraction, so array order does not prefer one of them. The solver retains fractions and all supplied band data. It supports dry, partially wet and full-at-balance outcomes. Full coverage with remaining positive input returns `SPILL_REQUIRED`, an independently failing zero-outlet budget and a separate **required**, residual-derived spill volume. That volume is never counted as verified hydraulic outflow. Zero-demand bands use the documented lowest-floor/zero-target selection convention.

This is an area-budget diagnostic with fixed period-average forcing, all dry-floor runoff reaching the lake, nonnegative net wet-area demand, and no unrepresented exchange. Negative E+seepage−P+q refuses the restricted monotone solve. Fractional bands are **not a physical shoreline or raster mask**, particularly for a flat band. A bed/hypsometry and routing adapter must determine real stages, connectivity and water extent. Band allocation is linear in band count; sums/volume evaluation are separately checked. At most 4,096 bands are accepted, within the caller's smaller cap.

## Seasonal level-pool interface

[lake_storage.py](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/lake_storage.py>) defines:

| Type or function | Contract |
|---|---|
| `StorageRating` | Immutable 2–4,096 point storage/discharge table; SI m³ and m³/s; increasing storage, nondecreasing discharge, zero discharge at zero storage, provenance; no extrapolation |
| `LakeSpec` | Stable lake/world/datum IDs, bed elevation, constant positive surface area, rating and geometry provenance |
| `LakePhaseInput` | Runoff/source/seepage volumes in m³, precipitation/actual evaporation depths in metres over each phase, independent forcing and source provenance |
| `LakeSolverLimits` | Explicit substeps, bracket-iteration cap, total-work cap and separate storage/budget absolute and relative tolerances |
| `route_lake_period` | One transient period from an explicit starting storage; exports actual nonzero storage change without claiming periodicity |
| `solve_periodic_lake` | Bracketed solve for T(S)−S=0; requires valid bounded trajectories and opposite residual signs; refuses nonconvergence |
| `LakeSolveError` | Refusal carrying bounded failed-budget or failed-periodicity diagnostics, with `passed=False`, `converged=False`; no usable hydrograph |

Both entry points require a supplied `WorldSpec` and `PhaseAxis`. World ID, vertical datum and exact year seconds must agree. Unequal phases are supported. Every supplied volume is spread uniformly across that phase; smaller substeps do not introduce daily weather. Constant area implies a vertical-wall pool and `elevation = bed + storage/area`. Dead storage and different outlet classes can be represented by flat/segmented parts of the rating, but physical hypsometry, changing area, downstream backwater, gates, water quality and salinity are not implemented.

The substep equation is backward Euler:

```text
S_end + dt * Q(S_end) = S_start + runoff + rain + source - evaporation - seepage
```

The strictly increasing **storage indication** table S+dt·Q is inverted by binary search and interpolation. A new Q(S_end) evaluation supplies the actual independent outlet volume dt·Q; outflow is never defined as a water-budget residual. Each substep checks numerical closure. Per-phase and full-period budgets separately check supplied influxes, individually counted losses, summed outlet flow and saved end-minus-start storage. All tolerances are exported. The repeated-state solve requires both the state-return bound and the periodic water bound; it retains the small finite storage change rather than rewriting it to zero. It certifies a periodic solution within those bounds, not uniqueness for ratings with flat portions.

Outputs retain phase durations, starting/ending storage and elevation, substep storage extrema, mean outlet discharge, each flux, term provenance, complete forcing inputs, rating, geometry, phase axis, settings, per-phase/full-period gates and periodic residual/work counters. `annual_outflow_rescaled=False` and `author_accepted=False` are explicit. Provenance declarations and arithmetic are tested; they are not observations proving a natural lake's forcing or geometry.

Specified **actual** evaporation and seepage that exceed available water refuse the calculation. The operator does not invent source water, silently reduce losses, accumulate negative storage or choose a potential-to-actual evaporation model. A caller needing drying must supply and validate that additional model. Table overflow, nonfinite/negative inputs, wrong datum/year, excessive work and floating-precision interval collapse also refuse.

## Evidence and cost

The recorded lake [bounded fixture record](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/portable_fixtures_v16.json>) passes **130 methods**, including 22 added lake methods. It snapshots 54 maintained Python files and eight profiles, runs in 1.58 seconds and samples 37,916,672 bytes private commitment (36.2 MiB), with exit zero and no active owned processes. The existing 256 MiB/one-CPU/120-second/8 MiB/no-automatic-retry policy was unchanged. These are costs of the whole small fixture selection, not isolated operator benchmarks or estimates for a full catchment. V14 and v15 retain earlier passing revisions.

Tests cover the exact terminal counterexample, heterogeneous forcing and equal-height permutation, seepage, explicit numeric source, dry/full/spill distinction, an independently perturbed evaporation budget, transient growth/depletion, dead pool, segmented ratings, 40 seeded inverse comparisons against separate direct-interpolation/bisection calculations, strict bounds and malformed inputs. Periodic cases use Cëaroi's year/datum profile and the deliberately different Example Moon profile, with three unequal phases. A separate 60-digit Decimal linear recurrence and an analytical periodic root check the states and individual outflow volumes.

Each constant-input periodic fixture finds initial storage 1,011.99999998789 m³ after 33 bracket iterations (420 substeps including the two bracket evaluations). Its exact equilibrium is 1,012 m³. The actual storage change 7.46e−9 m³ is retained within the explicit 1e−7 m³ state bound. A one-iteration case fails deliberately and publishes only refusal diagnostics. These are synthetic geometry/forcing cases, not natural-lake or Cëaroi outlet calibrations.

For the continuous linear transient, increasing substeps per phase 1→4→16→64 reduces final storage error 29.61→8.25→2.13→0.536 m³. This distinguishes conservation and discrete-solver correctness from time-discretization accuracy. A real lake needs a declared error criterion and refinement comparison; a stable method alone is insufficient.

The [independent delivery receipt](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/lake_delivery_v1.json>) reconstructs the saved terminal and two-world periodic counters with separate Decimal arithmetic, verifies six saved phases, refusal/refinement evidence and all 62 current/snapshotted source/profile identities. Its [checker](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/model_update_review_20261009/tools/verify_lake_delivery_v1.py>) imports no production lake solver. This milestone creates no model-specific checkpoint or new recovery proof.

## Choices before a real lake is adopted

| Approach | Data and interpretation | Added work and cost |
|---|---|---|
| Atlas approximation | Authored lake surface/extent with an explicitly approximated bed, constant area and outlet-class rating; seasonal states/flows carry uncertainty | Needs current forcing/source totals, area metric and outlet sensitivity checks. No new software/license cost. Small operator fixture cost is measured above; full catchment cost remains unmeasured. Cannot certify crossing depths, channel navigation or event safety. |
| Physical lake geometry | Constrained bed/hypsometry, stage–area–storage curve and surveyed/derived outlet cross-section, with realistic variable-area rainfall/evaporation | Requires author review of bed/outlet geometry, variable-area routing/drying, coupled lake/land balance and resolution/refinement checks. Larger data and implementation effort; a bounded pilot must measure memory/time before rollout. No paid tool is presently needed or selected. |

Both approaches need genuine independent counters, the correct world parameters and stable feature identities. The current component repair selects neither new terrain behavior. Before proceeding to real lake adoption, present actual controls, candidate outputs, unresolved source/geometry inputs and pilot costs for the author's choice.

## Sources

- [USGS, Hydrological cycle and water budgets (2022)](https://www.usgs.gov/publications/hydrological-cycle-and-water-budgets): explicitly bounded budgets include inflow, outflow and storage change.
- [USACE HEC-HMS, available reservoir routing/storage methods](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/reservoir-modeling/available-reservoir-routing-and-storage-methods): storage/discharge, elevation, area and explicit initial conditions. This supports the interface choice; the new constant-area geometry is an implementation restriction.
- [USACE HEC-HMS, outflow curve routing](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/reservoir-modeling/outflow-curve-routing-method): storage indication and level-pool applicability; backwater and non-storage-controlled gates require another model. HEC's described method is Modified Puls; the maintained operator uses the separately tested backward-Euler equation above.
- Internal authority/evidence: R75-3, the preserved v16 driver and route v3 sources, hydrology review TH-02–TH-06, the user source index/application crosswalk, the fixture and delivery records linked above. These originals remain unchanged.

Primary sources checked online 10 October 2026. No dependency installation, dataset download or full natural-lake validation occurred.
