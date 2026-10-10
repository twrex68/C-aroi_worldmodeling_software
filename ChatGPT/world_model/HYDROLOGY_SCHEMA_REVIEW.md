# Historical hydrology: axes, units and dependency gaps

Later implementation, 10 October: the [current payload handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_HYDROLOGY_PAYLOAD.md>) records complete historical Kal Ushar river-index/seasonal-rate/receiver-structure reads, canonical mask checks, independent partial-window graphs and a complete zero-cycle graph pass. Independent water/storage closure, other real read sets and final terrain/water semantics remain open. The schema review below describes its recorded metadata-only scope; its original evidence is preserved.

The [corrected schema review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/hydrology_schema_review_v2.json>) derives 203 member definitions from the previous verified binding headers: eleven native continental archives × 17 members, plus one world forcing archive × 16 members. It freshly checks the identities of 13 preserved source files and 13 provenance files. It reads no numerical array payload and runs no inherited model. The world-island summary is not a continental raster and is excluded from this count.

The [review adapter](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/model_update_review_20261009/tools/derive_hydrology_schema_v1.py>) accepts explicit project/cold roots, binding, output and source-store arguments. It checks all member sets, shapes, dtypes and order against the saved headers, parses frozen sources without importing them, and refuses unknown structures. Its Cëaroi-specific legacy definitions belong in the adapter. They must not become hardcoded constants in reusable model kernels.

## Native continental products

Let H×W be the supplied native grid, R the saved river-row count, and K=16 the inspected historical phase count. There is no requirement that another world have the same H, W, R or K.

| Members | Shape | Meaning |
|---|---|---|
| `Q_ann_m3s` | H×W | Annual mean discharge, m³/s; not annual volume. |
| `runoff_mm_yr`, `P_mm_yr`, `aet_mm_yr`, `pet_mm_yr` | H×W | Integrated depth in mm over one 620-Earth-day Cëaroi year. |
| `swe_peak_mm` | H×W | Maximum phase-end snow-water-equivalent storage in mm; do not sum as a flux. |
| `rcv` | H·W | C-order flat receiver: row·W+column; −3 outside domain, −1 sea/domain outlet, −2 terminal, otherwise a receiver index. |
| `dest_kind` | H×W | 0 outside, 1 drains to sea, 2 drains to terminal. |
| `reservoir` | H×W | Integer component labels; 0 has no reservoir, positive labels identify components. Not lake-surface height. |
| `strahler`, `river_class` | H×W | Network order and historical discharge category. Class thresholds are source parameters, not universal physical constants. |
| `terminal_lake`, `valley_lake` | H×W | Modeled extents, not replacements for authored lake polygons. |
| `river_idx` | R | Flat grid indices identifying discharge-table rows. |
| `river_Q_phase_m3s` | R×K | Mean discharge during each orbital phase. It is neither K×H×W nor a phase volume. |
| `F_filled` | H×W | Conditioned routing-height field in meters. Do not substitute it for approved terrain or water-surface heights. Vertical-reference evidence must accompany its eventual migrated contract. |
| `breached` | H×W | Routing-conditioning mask; not an author-approved bed-edit instruction. |

The preserved v8 producer's `full()` writes zeros outside its native domain. Zero precipitation/runoff is also physically possible inside the domain; zero alone is therefore not a validity mask. Receiver sentinels and the exact partition/domain must be preserved together. Payload checks for masks, receiver bounds, cycles and graph consistency remain outstanding.

## World forcing and time

`runoff_phases`, `aet_phases`, `pet_phases` and `P_mm_phases` are K×H×W phase totals in mm. `swe_phases` has the same shape but stores phase-end state. `Q_year`, `AET_year`, `PET_year`, `P_year` and `glacier_release_year` are H×W annual totals in mm. The remaining members are boolean `open_water`/`soil`/`land`, H latitude coordinates, K×H mean top-of-atmosphere radiation in W/m², and a scalar text `basis`.

The frozen hydro kernel specifies 620 Earth days and 16 equal orbital-time phases starting at perihelion: 53,568,000 seconds per year and 3,348,000 seconds per phase. Calendar months and 28-hour local days must not be substituted. Native river mean discharge is accumulated phase volume divided by phase seconds; annual discharge is summed volume divided by year seconds. The archive's general text basis is insufficient by itself to distinguish the radiation and storage fields.

## Why input closure is still open

All 13 inspected historical provenance records have empty `inputs` lists. Their preserved producers nevertheless read terrain, graphs, partitions and climate through helpers/loaders. The source inventory lists imports, candidate file/path calls and loader defaults, without pretending that static AST scanning resolves every read.

The inspected frozen climate-loader source selects freeze v16 by default. The native v8 command omits `--freeze`. Producer reports contain additional input metadata; those reports and the exact freeze/geometry/helper reads must now be reconciled into an explicit input graph. Empty provenance cannot justify caching a numerical result against no data dependencies.

Next, trace each producer report's heights/graph/partition/air/precipitation identities against its preserved source and authority records, then trace their dependencies recursively. Include environment-selected frames, dynamically selected files, native geometry, package versions and all output-affecting arguments. Every unresolved binding is an explicit refusal for a new integrated numerical run.

Generic multi-axis fields, indexed tables and coordinate conversion still need implementation and independent fixtures. Required examples include a non-square grid, a polar projected grid, known receiver indices/sentinels, unequal phase durations, phase means versus volumes, snow storage change and area-weighted native precipitation conservation. The second world must use different sizes and planetary timing without engine edits. This metadata review does not close those requirements, P0, numerical recovery or scientific acceptance.

Review v1 remains historical with its exact source snapshot: annual 2D fields used an ambiguous `year_row_col` label despite correct two-dimensional shape checks. V2 uses `row_col` and records annual meaning separately. No numerical archive was changed by that correction.
