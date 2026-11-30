# Historical hydrology and boundary source evidence

Date: 30 November 2026. Phase A, root direct source review. No historical
producer was imported or run and no world cells were decoded.

The gated `au122/hydrocode_r1` source reader exited zero and exposes the first
executable baseline and all adjacent executable deltas for 28 files in four
families. Exact paths, hashes, unverified header claims and source spans are
retained under `F:/LP-terrain/ChatGPT/world_model/evidence/au122/hydrocode_r1/out/`.
Every baseline and operation delta in that package was read. This is source
semantics, not proof that any named historical result used the same flags,
inputs or installed dependencies.

## Native L8 routing driver, v1-v16

V1 loads September v14/v15 heights, v3 partitions, a prescribed drainage
graph, lake levels from the final-recheck table, native registration and
climate-loader products. It builds a separate routing surface: ruled lake
stages replace lake values, graph courses receive descending burned profiles,
and ported lake rings are blocked except at ports/courses. Priority flood
and receivers operate on that conditioned field. The source DEM is not
rewritten by this operation. A filled routing field is exported separately.

Climate is bilinearly sampled to native cells. Fifty-metre elevation bands
index lapse-adjusted temperature and a fifteen-year bucket spin-up. This
vertical sampling is not fifty-metre horizontal terrain. Local runoff and
lake precipitation/evaporation are accumulated through a single receiver
graph. Reservoir spill/terminal decisions use annual water balance, followed
by sixteen-phase accumulation, river discharge classes, Strahler order and
an evaporation-supported terminal-lake footprint. Annual seconds use the
620 Earth-day project year. It reports mass as input minus sea/terminal
exports and labels the remainder reservoir evaporation; this alone is not
an independent numerical closure residual.

The retained transitions materially change this route:

- V2 replaces very high ring barriers with one-way gates in router v2 and
  filters unruled roughness depressions below 100 square kilometres.
- V3 assigns separate ruled-lake reservoir identities rather than letting
  adjoining depression labels absorb them. V4 repairs rasterized course
  continuity and asserts adjacent samples. V5 points reservoir members
  directly to their exit, an abstract reservoir connection that can skip
  spatial neighbours.
- V6 adds 6/15/40 km Gaussian noise to a secondary routing surface, with
  slope-scaled amplitude capped at 25 m, outside protected water/course
  neighbourhoods. It measures 100 km reach sinuosity and records sustained
  groundwater inflow for a specifically ruled lake. That noise is not a
  bank-migration simulation and is not saved as a new physical terrain DEM.
- V7 forces selected mountain depressions to spill using class fractions
  and retains valley-lake pixels within 20 m of their minimum. V8 adds a
  ten-kilometre surrounding-class criterion. These are routing decisions,
  not physical excavation of the corresponding banks or basin outlet.
- V9 introduces sheet geometry/partition selection; v10 delegates height
  and graph paths too. V10 clears terminal-lake display in crater-overlap
  basins and records the ruled aquifer export. V11 keeps repeated course
  samples except consecutive duplicates, fixing a continuity problem in
  the earlier global de-duplication.
- V12 represents the LP Riftlands with wall/interior/falls/window masks and
  separate aquifer terminal categories. V13 chooses capture sources from
  earlier discharge fields and finds penalized shortest paths to configured
  falls candidates, appending graph edges. V14 pins their receiver chains;
  v15 repeats that pinning after terminal rerouting and separates nearby
  capture selections. This is constrained graph/routing construction, not
  evidence that a real descending channel was carved in the source DEM.
- V16 imports router v3 and optionally routes spilling lakes with a
  level-pool storage calculation. It reports unconverged reservoirs,
  closure residuals and water-level ranges. The storage branch depends on
  the explicit `--lake-storage` flag; filename v16 does not establish use.

The last driver SHA256 is
`3ff48dce9384aa63bffb45d65c9e22c363edcb9b8fc6670ae3254fb3a6044f0b`.
This matches the producer identity in the located tuned-climate lineage.
Its report still labels the router `cearoi_route_v1` although execution
imports v3. Several earlier report labels have the same stale dependency
name. Actual source/import and receipt identities take precedence over that
label. Main writes arrays/reports without a final refusal on all acyclicity,
unreached or storage diagnostics. Course assertions and other exceptions can
still stop execution. Exit zero alone does not certify every reported check.

Each reservoir has a single abstract exit in this driver. This does not
implement the later specific divergent-lake and cargo-passage rulings. It
also establishes that the historical L8 product was not wholly independent
of prescribed graph courses. The audit's removed-river wording and later
mandatory systems must be reconciled from author authority, not from a
generic label saying model-derived.

## Climate-grid water balance, v1-v3

All three source bodies/deltas were read. V1 loads temperature and
precipitation through the climate loader, verifies land/latitude agreement,
runs a sixteen-phase snow/soil/open-water bucket for twelve spin-up years,
and writes precipitation, runoff, AET, PET, snow and glacier-release fields.
It reports zonal means, periodic budget difference, runoff ratio, dry-limit
monotonicity and a fitted Fu curve. Its Earth anchor uses a small synthetic
latitude table, not an independent observed spatial catchment validation.
V2 imports hydro kernel v2, uses fifteen years and expands the anchor with
seasonality and five rainfall multipliers. V3 imports hydro kernel v3.

The v3 water-balance source SHA256 is
`2b06c3f3f37c65d7b0bc503ef7bf0289c4cee2df0f780f5cfffdb46253f7b5ec`.
The v16 native routing driver still imports hydro v2. A newer standalone
water-balance file therefore does not establish a newer kernel inside the
selected native chain. The reports disclose no sublimation, no lateral
groundwater, phase-mean temperature and no added precipitation lapse
adjustment. No new fictional-material assumptions are adopted here.

## Terrain routing QA, v1-v5

V1 measures a selected height crop using the native partition and provisional
L8 forcing. It fills for diagnostic routing with sea, crop-edge and retained
terminal outlets; reports filled area/depth/volume; accumulates area and
runoff; screens whether channels sit below two-cell lateral samples;
calculates network density, stream order, raster-axis alignment and seam
Laplacians. Its network is the diagnostic conditioned network, not proof of
strict descent on all raw heights. Output includes the conditioned surface
and changes, making that distinction inspectable.

V2 adds explicit sanctioned sinks/basin classes and selected long profiles
with maximum raw rise. V3 changes the geometry interface. V4 corrects annual
discharge conversion from 31,557,600 seconds to the 620-day project year and
records the prior overstatement factor. V5 can use verified native-source
water/land identity and calls the native downstream readback, while declaring
that final prescribed-network and P3 hydraulics certification are outside
scope. It optionally suppresses review plates. The QA writes metrics, not a
general final morphology pass/fail gate. The latest SHA256 is
`f717d8fb612938cc0aa1802b6befc70ee59b777ad42a21acb7b5d757c2c78034`.

## Boundary contracts, v1-v4

V1 creates unresolved per-adjacency contracts using a review worklist and
class-pair conventions. V2 assigns support policies, width bands and proposed
test descriptions; it measures crossings at 96-pixel block faces and
approximates face lengths with the square root of block area. Fields marked
resolved here mean the contract prescription was populated, not that those
terrain tests ran or passed. Structural and D04 pairs remain pending.

V3 attaches OP-STRUCT evidence and promotes scarp/fault prescriptions. Its
scarp rule uses a frozen v13 built height step of at least 300 m as the
support for a sharp prescription. That dependency must not be mistaken for
independent geological evidence. V4 applies R35-4's LP-E008 collision-front
reading, changes pending D04 class labels and width prescriptions, then
asserts 576/576 contracts resolved. It still does not construct or measure
all 576 terrain joins. The v4 SHA256 is
`6a7e3ec4e7c946a9774896686fd024c52682c66fed0213e12b0510e0120085b7`.

The recipes and specific authority in these historical records remain
evidence. Their status strings do not supersede later authored fronts,
rejected height products or the current geography-only rebuilding rule.

## Related audit integrity check

The audit append requires an exact multiline author-source mode in the
registry provenance bridge. The change preserves the older required quote
marker, rejects unknown modes, and keeps exact source identities. The gated
`au122/registry_r1` ran the affected registry module: 19 tests, zero failures,
errors or skips, 1.532 seconds, zero remaining processes. This is a focused
software result, not a full-suite attestation or terrain acceptance. No
terrain numerical operator changed for this check.
