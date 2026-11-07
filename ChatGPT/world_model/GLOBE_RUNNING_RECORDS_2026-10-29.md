# Full globe: running decisions, guidance and evidence index

**29 October 2026. Maintainer working index.** This index points to authoritative records; it does not replace `AUTHOR_DECISION_QUEUE.md`, author rulings, approved controls or R73 provenance. Update it when a decision changes the product, code path, review gate or forecast. The [product charter](GLOBE_FINISHED_PRODUCT_CHARTER_2026-10-29.md) is **ratified**; the interim date/content follows v62 review. The [build plan](GLOBE_BUILD_AND_REVIEW_PLAN_2026-10-29.md) is a forecast, not a run approval.

## Authority order and where to write

| Record | Purpose | Update rule |
|---|---|---|
| Author's live instruction, `AUTHOR_RULINGS_*`, `AUTHOR_DECISION_QUEUE.md` | Geographic/physical/product choices and verbatim answers | Root maintainer records exact reply with date, plate/source hash and affected scope. Do not create a competing decision ledger or silently infer assent. |
| `AGENTS.md` and `consulting - claude/proposed_prompts/CEAROI_OPERATING_LAW.md` | Cross-track working law, adopted by author 18 October | Change only on author instruction; retain historical incident citations. |
| `prompts/CEAROI_MASTER_PROMPT_physical.md`, `prompts/CEAROI_MASTER_PROMPT_setting-culture.md`, later agreed globe prompt | Track-specific working instructions | Refer to the law and current references; do not copy stale constants or make another pipeline rule. |
| `v3_new_world/CEAROI_V3_CONSTANTS.md`, `v3_new_world/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md`, `guidelines/`, `reference/`, `canon_final/` | Physical constants, methods, palette and canon | Exact effective source identified per run; author approval controls canon changes. Older references remain evidence, not automatic current values. |
| `v3_new_world/modeling/registry/`, selected stage contracts, `COMPLETE`/`ACCEPTANCE` records | Generation, code/input identity, saved-output checks and phase status | Append immutable generations/attempts; validate saved files and gates. A registry entry is not author visual acceptance. |
| This index, audit crosswalk, code/product inventory, build plan and charter | Navigation, source findings, gaps, risks, dates and release definition | Refresh after every phase and after any source/requirement change; cite exact authoritative record. Keep superseded forecasts visible with date and reason. |
| Stage handoffs and review manifests | Context for the next session and exact plates/decisions | Write before stopping; each plate binds source/control/render count and one question. OL §7's four closing lines apply. |

## Major existing decisions and effects on the globe

| Decision / guideline | Authoritative evidence | Current implication | Verification or open edge |
|---|---|---|---|
| The active law governs all AI work, with author instructions above it | `AGENTS.md` 18 Oct instruction; Operating Law | Reuse-first, one installed parameterized line, exhaustive pre-run questions, measured G4 gate, preserved failed work, coverage and visual review | Check every new run brief and code version against it. |
| Fidelity is feature identification, not a fixed raster spacing | `AUTHOR_DECISION_QUEUE.md` 18 Oct globe detail; `LP_AND_PLANET_TOOL_SUITABILITY_SPEC_2026-10-18.md` | ≥1 km identifiable across complete AOI union; ≥4 km over most remaining globe; persistent GIS IDs, significant narrow vectors, refinable layers | Final native AOI/island/sea polygons and actual zoom/ID tests. |
| Three switchable house styles and listed globe tools | R82-6, map style guide; author direct answers 29 Oct in decision queue | Final viewer includes three styles, point query, saved pins, great-circle distance, polyline routes, elevation profile and temporal slider | Specify offline persistence, units and test cases on accepted release. |
| Planet datum and world-grid boundary | `world_stitch_manifest_20261001_b1/grid_and_datum.json`; GIS handoff | R=10,512.07 km, 0–360 longitudes, ±84.375° map grid, separate cap handling | Final stitch datum identity and polar source/readback; old Phase G's 10,509 km is superseded. |
| 14 continents, Carrand and new terrain controls | R126–R138, later R151 queue, S13 handoff | Old F80/F81 are comparisons; source/fjord/lake controls must survive current terrain | H1–H13 and phase bundle on each rebuilt sheet. |
| Old seabed geometry discarded | R117-3; S12 bathymetry handoff | Bed v7 supplies habitability controls only; new shore gets new bathymetry | B-0…B-7 and marine author acceptance. |
| Medium/fjords/rivers/stitch/bathymetry/GIS/climate order | R120, R121-5, S13 W7 | One dependency chain, with later discharge/coastal threshold recheck | Each phase acceptance and invalidation record. |
| Installed D47 fix and rebuilt-sheet H13 | R135, S13 handoff | H13 applies to new outputs; older F80 cannot pass by retroactive assumption | Per-sheet H13 readback and author review. |
| R151 height and detail clarification | `AUTHOR_RULINGS_2026-10-28_R151.md`, top of `AUTHOR_DECISION_QUEUE.md` | Sub-100 m errors on >2,000 m mountains accepted; higher shoulders alone are not defects; F80-level general detail checked at completed relevant stage | Preserve numeric findings and review artificial form/hydrology at full duration. |
| Interim review globe added | Consultant audit §5a held “Move the date instead”; later author direct answers 29 Oct say “Add an interim review globe” and “Choose date after v62 review” | Plan a separately labeled interim review viewer with per-layer provenance; keep final phase gates | After saved v62 review, present a date/content proposal and record exact answer in root queue. |
| Final release scope and platform | Author direct answers and whole-charter ratification 29 Oct in decision queue | **Local web bundle opened in a browser without network**, GIS with persistent IDs, authored styles, reproducible build package, climate/current/hydrology/precipitation/storm data; **16-phase** storm/wind/precip display; all named AOIs | ArcGIS Pro gates first release; QGIS app readback later; qualify file-versus-local-loopback loading without remote fetch. |
| L9 launch boundary | Author direct answers 29 Oct in decision queue | TC, convection and monsoon likelihood/frequency on 16 phases; tornado, polar-vortex, oscillations, intensity and biomes later | Qualify historical method on current accepted climate; calibrate units, source-backed regions and physical/visual thresholds. |
| Review and schedule | Author direct answers “Over 5 hours/week” and “No hard deadline; use evidence-based dates” | Protect weekly review time and a buffered, measured forecast | Reforecast after first non-LP full sheet, L9 pilot and viewer size/cold-launch proof. |
| Globe and GIS only at final sign-off | Author direct answer 29 Oct in decision queue | Regional/fine maps remain mandatory review plates; no separate novel/worldbuilding map package at sign-off | Keep required review coverage and source counts. |

## Matters requiring explicit author resolution before charter sign-off

1. **Whole-product charter:** the author ratified it verbatim in the root decision queue. This does not replace per-cycle G4 approval.
2. **Interim review milestone:** choose date, extent and permissible provisional layers after the saved v62 review, as the author directed.
3. **L9 implementation choices:** decide calibrated likelihood or frequency units, source-backed region geometry/IDs and phase-specific thresholds with bounded evidence. The old script's 12 months plus four seasonal averages cannot be mapped by name onto the selected 16 equal phases.
4. **Acceleration constraints:** the author asked to evaluate review capacity, hardware, independent code work and sequencing and offers over five review hours/week. Actual holiday availability, host throughput and resource economics still need measurement; no resource change is implied.
5. **Phase-specific proposed thresholds:** S13 H3/H4/H5/H12/H13 contains `PROPOSED` and `IMPLEMENTATION READING` values. Bind reference/sensitivity and author decision before using them as hard production gates.
6. **Later compatibility:** QGIS app readback follows first release. Keep portable GIS formats and provenance so it is a bounded compatibility phase.
7. **Offline packaging implementation:** the author chose a local web bundle opened in a browser without network. Qualify file versus local-loopback loading on a bounded pilot, bind the cold-launch test and reproducible instructions, and prohibit runtime remote fetches.

## Standing inventory and update checklist

At every phase close, update the [inventory](GLOBE_CODE_AND_PRODUCT_INVENTORY_2026-10-29.md) row with selected generation, exact source/control/code hash, saved-output checker, acceptance status and author plate/ruling. Update this file's major-decision table only for an actual ruling, with verbatim quote in the root queue. Update the [plan](GLOBE_BUILD_AND_REVIEW_PLAN_2026-10-29.md) with measured fixed/marginal time, memory, retained disk, host interruption, review duration, work invalidated and next forecast. A handoff links all three, names the active owner and precise next action. If a new code/model repair reopens an accepted phase, mark affected dependent phases invalid before work proceeds.

## Source-guideline inventory for future maintainers

| Subject | Read first | Known limitation |
|---|---|---|
| Project purpose and science standard | `CEAROI_PROJECT_AND_GOALS.md`, `modeling/cearoi_model/SCOPE_AND_STOPPING.md` | Purpose doc's September status and L9 wording conflict with newer physical track; do not use its old layer table as current. |
| Terrain and phase acceptance | S13 final terrain plan §2/§8, October 18 suitability spec, current LP coverage catalogue | Some H thresholds are proposals; old pilot windows are not final-generation IDs. |
| Current source/code selection | `README.md`, repository `CODE_MAP.md`/`MODELS.md`/catalogue, current stage contracts and run ledger | October 9 catalogue and guide predate LP C35/v62. |
| Bathymetry | `ChatGPT/bathymetry_creation_instructions_20260925/` and S12 bathymetry handoff, R117/R120 | Historical B-1 order was superseded; bind current b2 coast. |
| GIS | `CEAROI_GIS_EXPORT_HANDOFF_2026-10-02.md`, GIS pilot README, October 18 suitability spec | 99-raster pilot and ArcGIS checks do not qualify final production or QGIS. |
| Globe design/style | old Phase G, R82-6, style guide, October 18 fidelity decision | Old texture size, artifact limits and radius are stale. No viewer code is accepted. |
| Existing project skills | `guidelines/SKILL_REVIEW.md` | It describes seven historical skills, some stale constants/cross-references; no local `SKILL.md` was found in this checkout. Verify availability before reusing them. |
| New globe working aids (draft) | `prompts/CEAROI_MASTER_PROMPT_globe_PROPOSED_20261029.md`, `prompts/CEAROI_GLOBE_WORKING_PROMPTS_20261029.md`; `ChatGPT/world_model/skills/cearoi-{evidence-inventory,cycle-preflight,saved-output-review,gis-globe-release,hazards-temporal}/SKILL.md` | Repository drafts only. Refresh against exact phase evidence before use; install only by the author's later choice. They do not change the Operating Law or approve compute. |

Wall-clock spent: read-only authority/source review and this index; exact duration not recorded.  
Compute and disk consumed: text reads and one Markdown file; no model job or array movement.  
Files added: this index.  
Product value: a single navigation point for the decision, guideline, validation and schedule records the full release will need.
