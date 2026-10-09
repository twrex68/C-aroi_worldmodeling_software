# A reusable Cëaroi modelling system

**Recommendation:** preserve the accepted R71 implementation, first put a reliable replay interface around it, and then extract a configurable modelling package one stage at a time. Keep scientific corrections and generalization separate from that extraction. This proposal implements neither a replacement model nor a new physical result.

The useful common foundation already exists: spherical/native geometry, deterministic seeds, connected terrain processes, explicit water contracts, input freezes, independent benchmarks, immutable generations and visual review. The main missing piece is a consistent interface tying those parts together.

## 1. What the current source actually needs

| Finding | Evidence | Consequence / proposed remedy |
|---|---|---|
| The production freeze does not cover every important input read | Coupling v3 line 184 loads `--core` with `np.load`; air2d v4 line 151 loads the selected coupling directly; L7 v3 line 159 loads the requested L6 directly. Winds v6 line 190 and the coast-owner helper line 43 read the stitch directly | The complete record's “every input through the loader” statement is broader than implementation. Register all consumed artifacts, verify their hashes/status/schema and record **actual consumed inputs**, including directly supplied paths |
| The thermal core is adopted but absent from v15's 15 named entries | R71 lists core v3 sth; freeze v15 has no `thermal_core` entry | Extend the next release lock to include the core, report/calibration dependencies and all other consumed artifacts. Do not rewrite v15 |
| Parameter defaults can reproduce the wrong configuration | `c1_greenhouse_tunes_v1.py` lines 59–75 retains older star and transport settings; coupling v3 CLI has `--s0-scale`/`--greenhouse`; S10 record explicitly requires 1.002/1.065 | Resolve parameters once into an immutable scenario; stages must receive values, not mutate imported module globals or independently choose defaults |
| Winds are not a generic rerunnable stage | Winds v6 lines 111–113 fixes its source/output generation; lines 188–189 refuses an existing output; line 216 loads whichever `air2d` the default freeze currently selects. Its report says the original lag came from `20260922_v3_r69_w4` | The documented first command cannot recreate a fresh generation unchanged. Add an output/run parameter and an explicit lag-source artifact, or explicit derived lag parameters with provenance |
| A naive linear pipeline hides a historical dependency cycle | Winds use an air-field lag seed; air depends on winds and coupling | Model a **frozen bootstrap/lag seed** as a distinct input for exact R71 replay. A later iterative wind/air closure would be a separate scientific experiment, not a refactor |
| The older terrain freeze no longer matches two live library files | 198/200 hashes match; metric and noise differ. R53 changed radius; S10 added periodic noise | Recover an authentic historical source snapshot where available, or declare the replay boundary and issue a new validated release. Never “repair” history by replacing expected hashes without recording the changed producer |
| Freeze coverage of code is partial | v15 directly hashes metric, noise, passages and the L4 solver; most other producer names are strings, not a transitive source lock | Hash/version the entire executable source closure plus dependency/runtime identity, not only the named entrypoint |
| Old modules remain active dependencies | Static closure reaches erosion v3 through v4 and several earlier boundary-contract/district helpers; terrain rollout imports detail candidates and round-2 code | Extract reusable functions before retiring old files. Version suffix is not a dependency policy |
| Geography and numbers are spread through code | Hard-coded sheet slug lists, owner IDs, source/output paths, named overflow sectors, map bounds, orbital constants, calibration tables | Move world-specific choices into a validated map package and planet/scenario configuration; retain scientifically general operators in code |
| Some older useful models are unsafe unchanged | [modeling/scripts/18_l8_hydrology_c.py](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/scripts/18_l8_hydrology_c.py>) lines 50–52 has the audited dry-limit runoff defect and uses old v12 inputs; audit F12 also flags protected depressions | Port only after correction and fixtures; do not make the existence of old L8 data look like completion of new-map hydrology |
| Host behavior is part of reproducibility | S10 documents repeated in-process SuperLU failures and subprocess workaround | Keep isolated stage/solve processes, capture return codes and logs, and pin runtime/library versions. The bundled Python used for this inventory is not certified as the model runtime |

The observations above are static source/hash findings. They establish reproducibility risks, not that the adopted arrays are numerically wrong. All 15 current freeze entries and all 444 S10 preservation entries matched in this review. No full end-to-end replay was attempted.

The two historical terrain library versions are recoverable: their exact expected bytes were found inside the S8 documentation/source backup, verified by SHA-256 without extraction. [Recovery evidence](historical_code_locations.json) names the members and additional metric copies. This closes the source-location question for those two files; an environment-compatible numerical replay still needs validation.

The commands in the complete record are useful notes but not yet a turnkey recipe: new outputs must be threaded through newly issued freezes; source-relative versus project-relative paths need an explicit working directory; winds needs a new output interface; and its lag seed needs pinning. Keep the original commands as history and create a tested replay recipe beside them.

## 2. Separate the things that currently travel together

Use five independently versioned components:

1. **Engine:** numerical operators, geometry, schemas, diagnostics and render tools. No Cëaroi sheet names, hard-coded input generation or personal filesystem root inside numerical functions.
2. **Planet configuration:** body, star, orbit, calendar, atmosphere and material assumptions, each with units and provenance. Distinguish authored inputs, derived values, empirical parameters, design targets and unresolved values.
3. **Map package:** source art, registrations, projections, native/coarse grids, masks, feature IDs, tectonic structures, lakes, passages, drainage constraints and authored exceptions.
4. **Scenario:** selected physical operators, resolution, tuned parameters, held fields, explicit habitability biases, experiment flags and stopping rules. A scenario references a planet and map revision.
5. **Run/release record:** resolved configuration, actual input artifacts, source/runtime hashes, results, tests, plates and adoption state. A release is an accepted selection of immutable artifacts; it need not rename their generation directories.

This structure permits a different world map on the same planet, a changed star on the same geography, alternative erosion recipes, or an Earth benchmark without editing the same constant in many scripts.

## 3. Proposed package layout

```text
worldmodel/                         # illustrative future root, not created here
  pyproject.toml                   # package metadata; locked environment recorded separately
  src/worldmodel/
    geometry/                      # spherical/native/polar grids, areas and transforms
    contracts/                     # schemas, artifact resolver, statuses, unit/time checks
    geography/                     # extraction adapters, registration, masks and topology
    terrain/                       # districts, structure, channels, erosion, craters
    ocean/                         # bathymetry, passages, barotropic/thermal/overflow operators
    atmosphere/                    # radiation/EBM, winds, seasonal air, precipitation
    classification/                # Köppen and duration-weighted calendar adapter
    hydrology/                     # corrected runoff/routing/lake balance, added after validation
    hazards/                       # labelled L9 hazard climatology, not invented event frequency
    diagnostics/                   # budgets, benchmarks, uncertainty, numerical gates
    rendering/                     # shared relief and thematic/seasonal plates
    workflow/                      # subprocess runner, dependency plan, logs and resume
  configs/planets/                  # Cëaroi, Earth benchmark, future planets
  maps/<map-id>/<revision>/         # references to immutable sources + authored features
  scenarios/                       # R71 replay, named experiments, future accepted recipes
  releases/                        # author-approved artifact selections; original hashes retained
  runs/<run-id>/                    # resolved inputs, stages, reports, plates, logs
  tests/                           # carried fixtures + integration/portability tests
  docs/                            # equations, assumptions, contracts, migration and source index
```

These are logical responsibilities, not a demand for a separate framework or dependency for each folder. Start with the existing Python/NumPy/SciPy/Pillow stack and standard-library configuration/runner code. Choose new storage or workflow libraries only after measuring a concrete need and following the project's install policy.

Old folders remain read-only source evidence. A compatibility adapter can resolve their existing artifacts while the new package is introduced. New code versions may evolve under source version control, but every emitted run must pin the exact source revision and content hashes; it must never retrospectively point to a moving checkout.

## 4. Configuration: exact replay versus new-world derivation

The **R71 replay configuration** must preserve executable values, even where prose rounds them. For example, the current star path uses **2.215 × 1.002 = 2.21943**, while canon reports 2.2194. Preserve the expression/value used by the original producer in replay; do not round it silently during refactoring. Similarly, the wind code's rotation multiplier and the canonical sidereal-day description need an explicit reconciliation if a future derivation changes their numerical equivalence.

An illustrative scenario, not an executable file or complete parameter set:

```yaml
scenario_id: cearoi-r71-replay
mode: replay
planet_ref: cearoi-r69
map_ref: cearoi-r40-stitch-v1
release_ref: climate-stage-freeze-v15
lag_source_ref: air2d-v3-r69-w4        # original historical input, not latest air2d
physics:
  ocean_topography: flat
  solar_scale_on_r55: 1.002
  greenhouse_increment_multiple: 1.065
  atmospheric_transport_D_mid: 0.80
  air_sea_exchange_W_m2_K: 15.0
  storm_track_fraction: 0.5
  subtropical_highs: enabled
  coastal_upwelling: disabled
calendar:
  year_earth_days: 620.0
  phases: 16
  classification_window_days: [30, 30, 30, 30, 30, 30, 30,
    30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 20]
  precipitation_rate_basis_earth_days: 360
```

The real resolved file must also include all empirical constants, material assumptions, resolution, solver controls and inherited/held fields. Store each parameter's source/ruling, units, uncertainty or sensitivity basis, approval status and derivation. Keep **accepted B_SEA = 15 for this scenario** distinct from a claim that the physical uncertainty is settled. Record the deliberately held R55 thermal-core fields instead of silently presenting them as fully re-equilibrated under R69.

For a **new planet**, derive insolation from luminosity/orbit; geometry from radius/projection; calendar weights from the actual year; circulation parameters only through their justified scaling. Revalidate empirical closures when leaving their benchmark domain. “Configurable” cannot mean arbitrary constants produce trustworthy physics automatically.

For a **new map**, do not assume eleven sheets, the same latitude coverage, the same owner IDs, three northern sea sectors, the same number of trenches, the same polar convention, or any Cëaroi feature names. Required geometry must be supplied in the map package or reported missing. Authorial decisions are data, not universal algorithmic defaults.

## 5. A complete data contract

Each artifact should identify:

- Stable artifact ID, immutable content hash, original path and current storage/restore location.
- Producer source revision/hash closure, full command/configuration, runtime/package versions and platform/solver details.
- Actual consumed artifact IDs and hashes, including auxiliary reports used as numeric inputs; never a dump of unrelated freeze entries as a substitute for actual lineage.
- Array names, dtypes, dimensions, physical units, missing values, coordinate reference/frame, row/column order, longitude convention, cell centers/edges and cell areas.
- Coverage and off-grid polar contribution; method used for native-to-world, world-to-solver and fractional-mask remapping.
- Phase timestamps, phase edges/durations, reference epoch/solar longitude, rate basis and classification-window weights.
- Separate dry-land, freshwater and ocean fractions; water-body/feature IDs; lake surface versus lake bed; protected channel/closed-basin/passage contracts.
- Status and authority: proposed, validated, author-approved, experimental, superseded, known-defective or historical reconstruction. Computational validity and scientific limitations are separate fields.
- Diagnostics, acceptance evidence, visual plate references, limitations, declared calibration and habitability biases.

Implement one resolver for data references and one strict validator. Both should fail on missing, stale, incompatible or unauthorized inputs before an expensive solve starts. Extend the existing loader discipline; do not discard it and recreate another unconnected guard.

**Storage:** keep current NPZ/NPY formats at first. They already hold accepted evidence. A later format migration should be a separately checked conversion preserving dtype, arrays, topology, coordinates and provenance. Large-array chunking/memory mapping may help future regional work, but a new format does not itself improve model accuracy. Source-image pixels must never become elevations through a rendering convenience function.

## 6. Run planning, invalidation and repeatability

A proposed command interface could be `plan`, `validate-inputs`, `run --through`, `compare` and `render`, each given an explicit scenario/map/release. These are future commands, not tools that presently exist.

The plan must resolve inputs and output destinations before running. Each stage gets a private output directory, configuration, log and subprocess. Record failure state; only publish a completed artifact after its checks pass. Never allow a new run to overwrite an earlier generation. Resume should verify hashes/configuration and skip only genuinely identical completed stages. A nonempty directory is not proof that a stage succeeded.

Handle the climate coupling as an explicit loop with a recorded stopping criterion and per-pass diagnostics. Handle R71's lag as a pinned input outside that loop. Do not accidentally turn the preserved one-way/held-field model into a different fully interactive climate model during packaging.

Invalidation should follow actual dependencies:

| Changed input | Minimum consequences to plan |
|---|---|
| Source map or registration | Revalidate extraction, coast/lake topology, metrics, selected terrain and downstream masks/physics; require author review of changed geography |
| Radius or coordinate frame | Recompute affected distances, areas, native metric fields, routing/transport geometry and dependent outputs |
| Star/orbit/greenhouse/calendar | Recompute relevant radiation/seasonal forcing and dependent climate; re-evaluate whether held ocean/lag fields are still justified |
| Wind operator/parameters | Stress, ocean transport, thermal chain, air/moisture and downstream classification where consumed |
| Lake/channel/passage contract | Revalidate connectivity at each consuming resolution; rerun affected flow/thermal/hydrological stages |
| Rendering style alone | Regenerate plates from the same frozen numerical fields; physics must remain unchanged |

The runner must also present **unmodelled sensitivities**. If a held field prevents an upstream change from propagating physically, mark it as held and explain the limitation; graph traversal cannot discover missing scientific couplings.

## 7. Map flexibility without losing authorship

Adopt a common geography interface with adapters for the current annotated Inkarnate maps and future sources such as supplied elevation grids or feature geometry. Store source authority and interpretation separately from extraction heuristics. Keep original art, annotations and author rulings immutable.

Generalize sheet registration and grids while preserving current native detail. Retain polar projection support and explicit off-frame area accounting. Water topology must survive resampling: a sub-grid passage is a contract, not merely a wet pixel. Give islands, lakes, channels, basins and districts stable IDs independent of raster cell numbers.

Implement authored special geography as map-specific constraints: sealed lakes, Riftlands, protected passes, Sil crater floors, Sea Walls, Titha and named drainage corrections. For another world these features may not exist. The numerical engine should receive constraint geometry and semantics, not hard-code their names or placements.

Keep physics at the resolution supported by its operator and validation. The proposed display pyramid, 32,768-wide intermediate and regional tier belong to delivery/downscaling. They must not imply that coarse currents or rain were physically solved at every display pixel. Terrain's author-approved fine structure and coarse climate should remain distinct, with downscaling provenance.

## 8. Migration in bounded stages

| Stage | Concrete deliverable | Gate before continuing |
|---|---|---|
| M0: release dossier | R71 artifact selection, actual dependency inventory, immutable parameter values, runtime record and corrected current/historical navigation | Current files verify; missing code/environment history and held-field choices are explicitly listed |
| M1: replay wrapper | One scenario and runner that supplies paths, parameters, lag seed, new generation names and per-stage freezes; current numerical functions unchanged | From a clean output directory, reproduce accepted artifacts or document exactly which unavailable historical source/runtime prevents exact replay |
| M2: contract/parameter extraction | Shared planet/map/scenario objects; all important reads through validation; remove implicit current-pointer dependencies and imported-global mutations | No silent defaults; mismatched schema/time/masks rejected; R71 comparison passes |
| M3: shared operator package | Geometry, loaders, deterministic seeds, terrain/water operators, climate operators and common rendering extracted stage by stage | Existing fixtures retained; per-stage comparisons show no unintended numerical change; old imported modules retire only after references are replaced |
| M4: map/configuration portability | Small synthetic map and a separately configured benchmark, with different dimensions/coverage/calendar as appropriate | Changes require configuration/adapters, not code edits; seam/polar/water contracts and conservation still hold |
| M5: next science | Corrected L8, L9, documented open climate work; one scientific change per experiment | New derivations, quantitative checks, plates and author decisions; no science change hidden inside refactoring |
| M6: delivery and archival | Stable artifact resolver, release view, regional/globe/flat outputs, verified archival bundles | Restored bundles reproduce the agreed reference level; full link/dependency review before moving original files |

M0–M2 are the highest-value first implementation. They reduce accidental wrong-world runs and make later hydrology safer without requiring an immediate rewrite of all terrain generation. Continue L8 planning from the current accepted artifacts while those interfaces are built; do not make completion of every historical cleanup a prerequisite for useful science.

## 9. Validation that earns repeatability

Retain the existing metric, native geometry, seed/noise, erosion, channel, district-loader, passage, island-rule and climate-loader fixtures. Their defects and counterexamples are valuable fixtures for the new package, not test boilerplate to discard.

Add only tests with a distinct failure mode:

- **Replay comparison:** same resolved configuration, code and environment should reproduce deterministic masks/IDs/seeds exactly. Compare floating arrays, budgets and classifications with justified per-stage tolerances; distinguish platform numerical drift from scientific change. Do not invent one permissive global tolerance.
- **Unambiguous input selection:** a changed core, coupled array, precipitation file, calibration report or producer source must be rejected unless issued as a new explicit input. A `--path` override must not bypass status checks.
- **Calendar/units:** phase durations sum to the year; rate-to-total conversions round-trip; classification windows cover it exactly, including the remainder. Duration and month-count criteria remain distinct.
- **Geometry/topology:** periodic seam and polar coverage; metric-correct routing on rotated sheets; conserved fractional areas; protected lake identities and legal channel crossings; contracted passage section on every consuming grid.
- **Conservation and bounds:** existing island-rule analytic fixtures, transport budgets, maximum principles and seasonal-mean checks. Preserve their original assumptions and diagnostic meaning.
- **Corrected L8 behavior:** wet/dry runoff limits, nonnegative discharge, basin water budget, no invented outlet through a protected closed basin, and preservation of authored channels/lake surfaces while adding beds.
- **Portability:** a new map/planet configuration does not consult Cëaroi's named files or silently substitute its features. Reordering independent stages must not change results through mutable global state.
- **Visual review:** common-scale diff plates plus representative native-resolution crops. Scalar green checks do not substitute for the author's appearance sign-off.

The previous numerical tolerances in derivations and null-case checks are starting evidence, not universal acceptance limits for every new grid. The first refactor must preserve current limitations: weak coastal winds/sidedness, experimental upwelling, ACC dependence, seasonal snow/ice omission, held thermal fields and unresolved area/freshwater issues. Improvements belong in named, measured follow-up experiments.

## 10. What success would look like

A future user selects a map package and planetary configuration, receives a dependency/cost plan, runs a reproducible candidate, and sees its numerical checks, plates, assumptions and author decisions together. A changed constant invalidates the correct descendants; a missing authored passage is refused; a historical release can be restored without guessing which version was “current.”

That result comes from making the existing accepted machinery explicit and testable. Preserving the old results, defects and decisions is part of building it.
