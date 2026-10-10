# Cëaroi model acceptance and testing plan

The tests below distinguish software completion, numerical correctness, terrain constraints, map usefulness and author acceptance. A passing kernel fixture does not imply a passing continent, and a passing continent does not approve a mixed terrain/climate release.

Packages P0–P8 are defined in the [update plan](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/model_update_review_20261009/REVIEW_AND_PLAN.md>). Every test result must identify its input and output hashes, code closure, parameters, geometry, masks, units, phase and threshold authority. Thresholds marked proposed here require pilot sensitivity review before they become production gates.

## Completion cache and recovery

The [current implementation handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_FINITE_CELL_AREAS.md>) records 147 passing ordinary methods, pinned native/polar geometry, a two-profile discharge integral with four exact interrupted/resumed outputs and real historical Kal Ushar streaming checks. All sparse rows and receiver structure pass; complete traversal finds zero cycles. Small lake cases independently check wet/dry area and separately counted seasonal water/storage against analytical/Decimal oracles, with failed-solve refusal and timestep refinement. Finite footprints add independent boundary references, sphere/cap/subdivision closure, native samples across eleven sheets and bounded numerical error; whole-sheet masks, clipped/fractional edges and real catchment integration remain unproved. Missing storage and residual-derived evaporation still make the historical real budget incomplete. The earlier 57-method full suite includes process/supervisor-death and limit tests; those stress cases were not repeated. Dependency closure, terrain/climate runner adoption/recovery, app interruption and reboot recovery remain pending. Broader host crashes are documented, with continuation authorized and root cause unproven. This evidence does not mark every test below complete. Corrupt committed checkpoints cause refusal while retaining their bytes; production-stage predecessor/quarantine policy still needs its own design.

| Test | Fixture and independent evidence | Acceptance | Package |
|---|---|---|---|
| Required record schema | Status only, unknown schema, missing generation/output list, empty dependency bundle, wrong field types, string/numeric/null gates, duplicate JSON keys | Invalid records rejected with structured reasons; validator does not crash; exact required stage gates checked | P1 |
| Complete dependency identity | Change input bytes, imported helper, configuration, seed, geometry, control, planet parameter or relevant environment independently | Reuse denied for every relevant change; unchanged bundle reuses; invalidation reasons saved | P1 |
| Checkpoint corruption | Truncate NPZ/NPY, alter header/shape, remove member, replace data, leave only temporary file or directory | Corrupt/incomplete checkpoint quarantined, no accepted completion; restart from verified predecessor | P1 |
| Artifact scope | Absolute and relative allowed paths, `..`, symlink/junction escape, missing files, inconsistent expected outputs | Legitimate authorized roots supported; paths escaping them rejected before read/write; no arbitrary cleanup | P1 |
| Scientific failure versus process success | Worker exits zero with failed numeric/terrain gate | Preserve `COMPUTED_FAILED_QA`; dependent promotion stops; exit status cannot substitute for QA | P1 |
| Commit durability | Kill writer before write, during write, after flush, before/after replace, before completion marker | Previous committed checkpoint remains valid or new one validates; no half-written artifact advertised complete | P1 |
| Deterministic recovery | Interrupt a small real terrain job at several chunk boundaries and climate phase boundaries; compare with uninterrupted run | Same arrays/topology and counters under declared runtime; bit-exact where deterministic contract applies; any platform tolerance explicitly recorded | P1, P3 |
| Process-tree bounds | Deliberately exceed pilot memory/time/disk caps; cancel parent; force child failure; interrupt the app connection | Supervisor accounts for children, enforces limits, preserves last verified checkpoint and records cause; no orphan compute | P1 |
| Reboot recovery | First validate normal process/app interruption; then a planned reboot at a verified pilot checkpoint | Detached supervisor/restart reconciles journal and data; no double launch; recovery loss within the agreed checkpoint interval | P1 |
| Retry classification | Repeated bad input, repeated numerical failure and transient launch fault | Deterministic failures stop; infrastructure retry bounded; native/hardware fault escalates to diagnosis rather than perpetual relaunch | P1 |

An actual reboot test must be scheduled with the author because it interrupts the machine. Simulated worker death is useful preparation but must not be called verified reboot recovery. Do not deliberately hard-power-off the machine or modify firmware for this project test.

## Portable workflow and code contracts

These are stage 3 requirements agreed by the author on 9 October 2026. They are planned acceptance tests, not tests already run. P2 is the third implementation step; later models extend the same interfaces and fixtures as they are implemented.

| Test | Fixture and independent evidence | Acceptance | Package |
|---|---|---|---|
| Reusable engine boundary | Inspect each migrated module's imports and configuration; run two world profiles with different asset/region IDs and file/member adapters | No Cëaroi-specific file, region, generation, array-shape or authored-parameter dependency in numerical modules; world policies supplied explicitly; legacy dependencies confined to documented migration adapters | P0, P2 |
| Import and semantic extraction | Two small maps with different dimensions, layout, orientation and explicit legends; include ambiguous and missing legend entries | Known features extracted and registered against independent coordinates; ambiguity reported before approval; no inferred control promoted as an author decision | P2 |
| Supported planet configuration | Different radius, gravity and calendar values in the second-world profile; missing units and out-of-range/unsupported capabilities | Derived metrics agree with independent analytic values; applicable parameters reach their consumers; invalid or unsupported inputs fail clearly rather than reverting to Earth/Cëaroi defaults | P0, P2; expanded P6 |
| Grid and field compatibility | Unequal rectangular shapes, different supported resolutions/projections, changed origin, missing member, incompatible units/datum/mask and excessive size | Correct coordinate/metric behavior on supported inputs; mismatches rejected before allocation/computation; no implicit reshape or resampling | P2 |
| Approval binding | Preview with explicitly marked synthetic approval; then independently change map, control, configuration, code or preview bytes | Build requires the applicable exact approval bundle; changed dependency invalidates approval and identifies why; synthetic approval cannot authorize production | P1, P2 |
| Second-world complete workflow | Small synthetic map with analytically known ridge, pass, protected area and water outlet; import → extract → preview → test approval → topographic build → terrain/water reader | Expected features survive the complete chain and independent topology/metric checks; no Cëaroi asset needed; no engine source edit; bounded run records retained | P2 |
| Relocation and world isolation | Move example to a permitted directory with spaces/non-ASCII names; run two profiles with independent catalogs and output roots, including deliberately colliding logical IDs | Manifest-relative assets resolve; no dependence on original cwd/user directory; caches/output identities remain world-scoped; no cross-world reuse or overwrite | P1, P2 |
| Repeatability and recovery | Regenerate second-world output in different request order and after bounded interruption, using the same release and supported runtime | Declared deterministic equality holds; signature changes deny reuse; existing P1 recovery contract remains satisfied | P1, P2 |
| Compatibility and intentional changes | Replay preserved Cëaroi null/golden cases through compatibility entry points; compare repaired non-null behavior independently | Promised equal paths match; intentional differences have rationale and correctness evidence; historical versions and accepted assets remain recoverable | P2, P3 |
| Documentation and extension example | Follow supplied configuration/API/import/approval/build/resume guide from a fresh checkout of the supported environment | Small-world example works without editing engine source; required inputs, assumptions, errors and migration mappings documented; evidence states exactly which later stages are implemented | P2; expanded P5–P7 |

## Geometry and terrain

| Test | Fixture and evidence | Acceptance | Package |
|---|---|---|---|
| Planet and units | R53/R69/R135 values traced to their effective rulings; Earth control is a separate configuration | No hidden Earth radius, gravity, pressure or year; explicit units/derived quantities | P0 |
| Centers bounds and vector basis | Labelled point/river at known coordinates; rotated sheet; antimeridian; both polar geometries; east/north wind vectors | Roundtrip and neighbor distances match independent spherical calculation; no half-cell drift or axis reversal; class masks remapped categorically | P2, P3 |
| True area and diagonals | Integrate spherical zone; both diagonal families of a rotated Jacobian; compare basin thresholds using summed areas | Analytic tolerances justified by discretization; thresholds use actual km²; inherited approximation quantified | P2, P3 |
| Null path | Disable each new feature using preserved baseline inputs and runtime | Exact legacy result where null equality is promised; intentional non-null migration differences documented | P2 |
| Positive feature survival | Single ridge, valley, pass, outlet and fjord controls; follow through the actual complete chain | Final expected geometry/profile exists; later fits/restoration do not erase the feature; amplitude-only tests insufficient | P2 |
| Domain consistency | Corridor crosses old sculpt boundary and approaches protected feature; capture intermediate deltas | Admission/support/restore domains agree; changes only within authorized operation bounds | P2 |
| Heights and moats | Representative ranges, lones, plateau hills, islands and raised interiors; stamp ring profiles before/after | Effective ruled targets preserved; R23 ±3% where applicable; H13 on rebuilt outputs; proposed moat thresholds disclosed | P2, P3 |
| Basin enclosure and nesting | Low floor enclosed by mountains, nested basins, lake-to-lake chain, sanctioned terminal, protected Alturasia basin, R126 continent split | All qualifying components classified by floor and enclosing geometry; correct continent quota; no bypass via a generic `sanctioned` flag | P2, P3 |
| Physical outlets | Trace each qualifying final basin from actual floor through spill/outlet to sea or authorized terminal; long profiles, widths and excavation volumes | Continuous physical route and semantic water graph agree; no reliance solely on flood-conditioned receivers | P2, P3 |
| D29 stability | Perturb an unrelated independent basin by a small declared amount; change component enumeration | Independent basin outlet/cuts unchanged; connected effects attributable to changed upstream dependencies; deterministic tie handling | P3 |
| Cumulative changes | Compare every stage and final bundle to one fixed baseline, including inside operation masks | No unauthorized edits; report cut/fill distributions, volume and connected high-change components; mask membership does not waive size/profile bounds | P2–P4 |
| Cliffs passes seams and craters | Recheck worst locations after the last terrain edit of each phase | Effective H2/H5–H9/H13 rules satisfied; downstream changes invalidate ancestor checks; exceptions name object and ruling | P3, P4 |
| Window boundary validity | Same scored interior with expanded halo, shifted crop and complete small catchment/group | No invented edge outlets; differences converge with context or remain declared limitations; shared boundary continuity | P3 |
| Landform organization | Equal-footprint model/reference pairs at common effective spacing; relief spectra, ridge/stream hierarchy, orientation concentration and branching | Visible improvement judged with numeric diagnostics and a quiet holdout; no optimization to one metric or global noise increase | P3 |
| Polar and small-cell treatment | Polnaria off-grid land, Maris anisotropy, KT inverse resampling and one coarse control | Correct orientation/coverage; no duplicate polar reduction; resolved feature families survive transfer | P3, P4 |

Use S13 H1–H13 as the starting contract, with later rulings applied explicitly. Its proposed H4 cut/fill limits, tiny-pit allowance, moat thresholds and reproducibility sensitivity are not automatically author rulings. Its earlier H10 mouth-depth wording must be reconciled with the later per-feature R136 receiving-water contract; retain specifically locked older mouths where that authority still applies. Copying the r2 table unchanged into a validator would reproduce stale policy.

## Fjords rivers and marine interfaces

| Test | Fixture and evidence | Acceptance | Package |
|---|---|---|---|
| Receiving datum | Sea primary, raised lake primary, nested child junction and R139 placeholder-to-resolved level | Correct receiving level by graph; inherited branches use parent junction; no stale 84.5 m descendants or blanket sea snapping | P2 |
| Depth carry | Authored depth → ledger → glacial preview → physical bed → wet mask → final export; include former-land stations | Mouth/branch depths preserved under their effective rulings; bed and water surfaces sampled separately; no positive-land clamp interpreted as successful bed | P2, P5 |
| Width and cross-section | Straight/curved/diagonal U-sections; narrow high cliffs; wide low walls; subcell corridor | R136 geometry where applicable; R147 steepening separately attributed; parametric geometry validates unresolved raster sections | P2, P5 |
| Locality | Exact corridor footprint plus justified margin; compute signed deltas and connected remote components; isolated/batch/junction cases | Zero unauthorized far-field changes; no substitution of a 25 km centerline proxy for the operation domain | P2 |
| Selection and descendants | Eligible inventory, 40% selection, persistent IDs/seed, branches and confluences | Required selection count and branch rules by effective authority; no lost tributary branches or rerolling to improve appearance | P2, P5 |
| Falls and lake raise | Resolve five-step layout and stated spacing structure on actual course; four-lake raise and retaining strip | R139/R138 structure and ≥500 m design floor realized where authorized; proposed numerical drop split remains labelled; no disconnected hydraulic links | P2, P5 |
| River and delta completion | Actual terrain-derived ET/KG/LP systems; full trunk/branch geometry, final mouths, discharge provenance | Independent completed systems ET ≥1, KG ≥2, LP ≥1; every counted mouth reaches its declared water; duplicated branches do not count as independent rivers | P5 |
| Marine tile and lock tests | Existing bathymetry no-op, halo/shift fixtures and float32 lock-mask proofs, then the chosen real recipe | Original successful preflight tests stay valid as regression anchors; recipe-specific topology/continuity/locks and realistic profiles pass | P5 |
| Shore and reef constraints | Mouth–shelf–deep-sea transects, islands/reefs, sanctioned lake coastline and Minith controls | Land–bed–water masks agree; no lost island/neck or blocked passage; optional detail cannot overwrite habitability controls | P5 |

## Seasonal climate and hydrology

| Test | Independent fixture or comparison | Acceptance | Package |
|---|---|---|---|
| Repaired winds | Both hemispheres and equator; warm/cold land anomaly; ridge blocking; coordinate regrid | Existing five v10 fixtures pass; real selected-generation deltas reviewed before adoption; repaired candidate not confused with adopted v6 | P6 |
| Insolation and calendar | Circular/eccentric orbit; equatorial/polar cases; 620 Earth days; independent climlab reference if approved | Analytic sphere-mean/season phase checks; explicit calendar and solar longitude; Earth control retains its own constants | P6 |
| PET pressure | One-change 101.3 → R53 pressure test at several temperatures/elevations; independent algebra/FAO parameter reference | Only intended parameter effects; no unnoticed hydro-v3 coefficient adoption; units and radiation assumptions reported | P6 |
| Terminal lake wet/dry accounting | Published analytic U=80,D=10,P=10,E=30,q=2 counterexample; heterogeneous P/E/q, seepage and threshold edge | Consistent continuous area 100/22 in analytic case; discrete error bounded by declared cell resolution; no double precipitation or omitted dry runoff | P6 |
| Numerical source | Authorized ET source as explicit phase volume; groundwater transfer elsewhere paired with recharge withdrawal | Source enters arrays and independent ledger; no duplicate upstream water; flag alone fails | P6 |
| Independent water budget | Sum P, soil/water AET, source, aquifer export, sea flow and every storage change from independent state products | Phase and annual residuals finite; proposed relative 10⁻⁴ with an absolute dry-basin floor examined on pilots; no residual assigned to evaporation | P6 |
| Lake storage periodicity | Zero-flow, steady inflow, seasonal inflow and large/slow lake with known area–storage–outlet curve | Independent S_end−S_start and water balance meet proposed tolerances; nonconverged state not normalized into success; lake-specific histories exported | P6 |
| Atmosphere and energy meaning | Ledger calibration tendencies; moisture source/sink/transport units; chosen coupled feedback graph | Index model labelled if retained; physical closure claimed only with matching conserved terms; every imposed correction quantified | P6 |
| Solver/cache hard gates | Stale phase, bad finite value, high residual, maximum-principle violation and malformed shape | Relevant phase fails before pinning/clipping; proposed double-precision solver residual target 10⁻⁸ validated against conditioning and discretization | P1, P6 |
| Coupled convergence | Spatial T/SST/P/ET/snow/lake/wind residuals over full feedback passes | All enabled edges use named generations; provisional proposals: ΔT <0.05 K and area-weighted water-field change <1%, with tail checks over ≥3 passes; oscillation reported | P6 |
| Downscaling conservation | Coast–ridge–interior transect, sheltered valley, cold catchment; aggregate fine cells to parent climate/catchment | Parent water totals preserved; physically bounded temperature/rain modifiers; no claim of daily extremes from phase means | P6, P7 |
| External validity | Held-out Earth catchments and relief by humid/arid/snow/lake regime; independent benchmark forcing | Separate fitted and held-out quantities; compare timing, low flow, storage and terrain organization; Cëaroi not tuned to match Earth global shares | P3, P6 |

## Local tiles uploads queries and GIS

| Test | Fixture and evidence | Acceptance | Package |
|---|---|---|---|
| Required window usefulness | 5 × 5 km windows across all terrain families/island classes; priority 2 × 2 km windows including coast | Features relevant to travel distinguishable at physical scale; known unsupported microfeatures visible as uncertainty; author compares proposed spacings | P7 |
| Tile repeatability and joins | Same coordinate twice, shifted/adjacent tile, different request order, cache eviction and regeneration | Same constrained detail, exact shared boundaries where promised, continuous river/coast graph; stable seed independent of process/hash order | P7 |
| Island coverage | Every gazetteer body and R126 continent ID, including subpixel and world-only islands | No missing named body; explicit vector/parametric representation where base raster is insufficient | P7 |
| Upload validation | Valid raster/vector; missing/wrong CRS/datum; object array, oversized ZIP/header/dimensions; invalid control graph | Unsafe/ambiguous inputs rejected before allocation; valid edit has declared precedence, masks and bounded resources | P7 |
| Edit invalidation and rollback | Local terrain edit, moved outlet, new cove, cosmetic overlay, replaced upload | Correct dependent tiles/routes/seasonal products invalidated; unchanged independent data reusable; prior accepted release restored exactly | P7 |
| Land travel | Route crossing slope, pass, river, lake and disconnected island; mode-specific speed assumptions | Continuous feasible route or explicit obstruction; totals agree with geodesic profiles; seasonal availability labelled | P7 |
| Sailing | Strait, reef/cove, lake outlet and coast/offshore route under seasonal wind/current classes | Coast/depth constraints respected; seasonal corridor supported; unknown local tide or daily storm affects confidence rather than invented precision | P7 |
| Airships | Pass clearance, crest crossing, altitude limit and seasonal headwind; authored vehicle assumptions | Terrain profile/clearance rules respected; model states assumptions and range of travel times; no fictional daily wind forecast | P7 |
| GIS readback | Reuse 99-raster/1,002-point pilot plus new final coast/bed and detail cases; centered rotated reads, antimeridian and poles | Correct planet sphere, values and masks; existing ArcGIS behavior retained; QGIS separately tested; exported/rendered maps reviewed | P5, P7 |
| Offline release and backup | Restore source/config and selected data to verified location, rebuild a small accepted query | Reproducible provenance, path resolution and hashes; Git source history and large-asset backup both recover | P8 |

## Pilot order and stop conditions

Begin with synthetic tests that expose the known false-success paths. Then run the actual complete terrain chain on a small ET group with real boundary conditions. Add KT, LP, a mixed island, Polnaria and an unchanged holdout before a full-sheet pilot. Compare final products rather than only the stage just changed.

Each pilot must report wall time, peak committed memory, I/O/output bytes, checkpoint size and recovery cost. Use the driver's actual tile plan to count affected tiles. Extend scale only after new complexity has demonstrated value and predictable resource use. Preserve failed outputs and raw diagnostics with rejection reasons; stop a failing mechanism without discarding independent completed work.

Move to one full sheet, review its final acceptance bundle and worst-case plates, then proceed sequentially. Production rollout waits for the author to approve its concrete scope, costs and applicable visual choices. Test failures cannot be silently converted into author exceptions.
