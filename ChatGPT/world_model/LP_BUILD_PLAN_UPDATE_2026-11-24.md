# Build plan and architecture update, 24 November 2026

## Amendment, 4 December 2026

The D3 bank hold lifts. The LP pilot determines build order. Finish each missing or unqualified carver when reached and collect sufficient samples for its feature, district or contact. This supersedes the historic quotas, the S5 area-ranked order and bank-count stop below. Use the current terrain README and harness queue for execution.

## Adopted update, 29 November 2026

The author adopted [carver readiness and use-specific reference qualification](obligations/records/CARVER_READINESS_POLICY_2026-11-29.md). Resume LP carver construction from existing qualified source uses. Collection counts, areas and continental coverage are library goals, not universal prerequisites. First address the raised LP-1 native floor/confluence and mean-form defects identified in the retained LD52 result, then prove appropriate forms and transitions at native 50 m and the approved F3 standard. Require independent comparison, two-size checks, authored hydrology and controls, joins and restart consistency. Additional references follow a demonstrated test gap. All geographic carry-over and specific production/attempt/sea holds remain. The historical stages below remain evidence and work inventory; a missing global bank does not delay an unrelated supported carver diagnostic.

Amends [the LP architecture of 20 November](LP_DISTRICT_CARVER_ARCHITECTURE_2026-11-20.md) after the author's answers of 23 and 24 November and [the audit of 24 November](../terrain_progress_audit_20261124/REPORT.md). Where the two documents differ, this one holds. Proposed by the advisory session; the integrator adopts or corrects it. It releases nothing.

The production objective is unchanged: a reviewable, reproducible LP build with 50 m land and islands, Libera and Kunis and the rest of the shelf at 250 m to its break, deep basins at 1 km, authored geography and water levels preserved, then hydrology, climate and refinement, then the other sheets and the world.

## 1. What changes in the architecture

| Subject | 20 November architecture | Now |
|---|---|---|
| Parent surface | The 1 October LP surface supplies fixed heights and protected samples | It supplies geography only: position and class. Heights are placeholders unless a ruling gives one. A request that fixes a parent height without a registry row is refused |
| Controls | Named in each request from the work front | Taken from the registry by place: levels, summits, tiers, floors, limits, fronts, routes. The request records the rows it carries |
| Drainage targets | 43 sanctioned low points and coarse terminals of the old surface | Pilot only. A sheet-wide drainage skeleton is built first from the author's routing (R127, R128, R130), kept closed basins, R117-9 outlets, fixed courses and drawn rivers |
| LP-E008 and LP-E024 contact | "West-dipping" front against a rolling plain | The front faces west (R89-1). The east face, which meets LP-E024, is hinterland. The front form built for attempts 24 to 26 does not apply to that face |
| Step 1, instance bindings | 105 instances, each one subclass | Block-level binding table. The 15 large plains are mixtures. Roles (front, hinterland, margin, interior) are bound and passed to operators |
| Class list | Twelve LP classes | Adds high lake and valley country around the interior lake system (no class, bank or operator yet) and the hinterland form as its own operator. The part of LP-E021 between Kav Oritha and Kav Alar/Num Ista is varied raised sea bed. The D-107 map supplies the geographic extent, surrounding high plains, eastern rift bed and northern fjord overlap. Northern-coast high plains inside the fjord outlines are fjordland |
| Fjord coast | D15 instances from the inventory | The author's nine outlined fjord districts (R121-6, R125) with the R94 upland profile and drawn strokes. On LP the district mask covers 13.5% of the sheet's cells |
| Interior lakes | Levels as on the parent surface (84.5 m for the Carrand system) | D-109 individual water targets are Osul 853.440 m, Wuran 874.776 m, Carrand 914.400 m and Saral 1,280.160 m. The local plain-ring means sit 35 m above each lake and exceed the 500 m plain minimum. Preserve approved bed depths and two-way powered navigation on the inland system. The five-step falls into the sea require transfer to airships. [Current targets](profiles/lp_d109_water_and_high_plains_v1.json) |
| Tiles and dispatch | Open decision 7 | Answered yes: overlapping trunk-rooted tiles, district dispatch, valleys across tile edges at shared heights |
| Sea floor | Sill and stage extracts; old depths measured for comparison | Fresh geometry from a province registry (R117-3). Old depths are never controls. Surveys are references for a profile class, not cells to reconstruct |
| Shape checks | Envelopes plus review | Comparisons only. The author's eye on a like-for-like plate decides shape |
| Bank grade | One grade | Full grade for shape or seed. A lighter grade for scalar measurements, once defined in writing and confirmed |
| Fronts | By class | Sharp for collision, Andean and alpine; graded for eroded, upland and volcanic. All ranges have a modest apron at the plain (D-100). Its dimensions await reference measurements |
| Verification | Independent readback and referee ranges | Adds the ruling-test runner on every real unit and the gate record of declared regions |
| Entry point | Evidence scripts for the real join | One supported entry point in `district_carver.py`. A round names its production consumer |

Unchanged and still required: the shared district request interface, class-owned behaviour, the plains regression patterns, the bank law (7 to 15 regions, 1,000 to 5,000 km2, 10,000 km2, three continents), the worker and correction policy, and the first proof of completion.

## 2. What survives from the work of 15 to 23 November

| Result | Standing |
|---|---|
| Network-first plains constructor, forms v151 to v153, level form on planes to 100 km | Usable. The rolling form's four passing measures on the attempt 26 panel stand |
| Attempt 26 drainage mechanics, native pit repair, dispatch order and restart proofs | Usable as software. Not a front-to-plain example |
| D02 prototype front and the station 5064 valley fit (D-63 to D-69) | Not to be generalised: fitted to hinterland ground with a frontal-thrust reference |
| Corprey shelf chain (D-71 to D-85) | Stopped. The authored shore crossing and the datum tie are usable references |
| Minith masks, island outlet routes, R13 sill and stage extracts | Usable as checks of function. No old depth is a control |
| D01 and D15 coastal grade (D-90) | Agreement with coarse terminals is a diagnostic only |
| Level-interior bank and registered ranges | D-113 registers seven scalar references and four terrain measures. Each of the three tree-screened surveys has half the weight of a bare-earth survey for the typical value |
| Instance ledger and D09 block proposals | The planning denominator; proposals until confirmed by ID |

## 3. The route

Stages are those of the [terrain build series](../../consulting%20-%20claude/proposed_prompts/terrain_build_series_20261124/00_README.md).

| Stage | Usable now | Still to build | Still to prove | Smallest discriminating test | Stop | Registry rows it carries | Authority needed |
|---|---|---|---|---|---|---|---|
| S0 Guardrails | Registry, gate v2, short AGENTS, 38 tests | Supervisor check for a gate record; test of worker scripts; pointers | That a direct launch is refused | A job started with the supervisor alone into a new round | A caller's bytes change | None | Merge of pull request 104 |
| S1 Registry | 289 current rows, LP locators | Sweep of about 140 ruling files; route rows; narrowed locators | Miss rate under 3% | Second independent miss check on ten files | Uncertain reading | All | Answers on conflicts |
| S2 Ruling tests | The 13 raster checks as models | Test kinds, runner, binding of rows to tests | That the runner reports the LP-E008 front on attempt 26 | That run | A number the author did not give | All measurable | None |
| S3 Bindings | Ledger, block proposals, region and district rasters | Block-level table with roles; island join | No ruled value contradicted | The confirmation plate | Conflicting ruled values | 19 | One layout; corrections by ID |
| S4 Route | Constructor, adapter, journal, pilot wiring | Drainage skeleton; trunk-rooted tiles; dispatch; entry point; 50 m manifest | Bit-exact crops through the entry point | Two pr21 crops, both orders, one interruption | A route through an authored feature | 8 | D-102 routes P1 east to the lake and P4 north to the Carrand. P2 stays closed. |
| S5 Operators and banks | Rolling and level plains forms; rosters; 29 retained grids | Every other operator; every bank | Each class on a plate beside examples | One class at a time by land area | No route to a bank's count | 37 (lakes 25, mountains 12) | Acquisitions; a layout per class; front height budget |
| S6 Coast and sea | Marine operator library; sill and stage extracts; staged fjord compositions | Province registry; fjord district operator; shelf and basin generator; final shore | A shelf strip from parameters alone | One R13 mouth | Unsupported shore position | 17 | Province registry; profile standard |
| S7 LP plate | | Manifest, run, verification, review | The plate | Dry run of the tile plan | A failed ruling test | All LP | Plate release; acceptance |
| S8 Other sheets | 141 unverified rows; September controls | Locators, verification, ledgers, bindings, extra classes | As LP, per sheet | Base verification of one sheet | Unlocatable row | Per sheet | Per-sheet confirmations |
| S9 World | Stitch library | Seams, world ocean, feedback cycle, delivery | One consistent readback | Edited-district rebuild | Storage above headroom | All | Retention decision; release |

PR 104 merged under D-105. The S3 inventory covers 3,907 native blocks and all 105 districts. The five D-110 plain transitions, detailed rift and fjord outlines and eight D-111 terrain assignments feed S4 and S5. Build for opposing loaded cargo vessels up to 80 ft by 30 ft and powered travel against the current. Preserve Saral–Carrand as the narrowest connector and the much wider and deeper northern waterways. [Current bindings and inland navigation](evidence/xp27/REPORT.md) · [Water and terrain heights](evidence/hv27/REPORT.md)

The basin graph carries 16 routed legs. P12 and P14 reach their indicated coasts. Along both corridors, tiles grouped by the receiving river station have exact shared heights at all 38 crossings on the two span tests. The P11 hill valley feeds the northeastern lake with two coastal outlets. The P7 coastal reach meets its confirmed bay. P9 now drains all 274 of its hill-country source cells into the eastern sea. The other 704 source cells need the mountain, range-margin and interior operators. The upper P7 reach, several other basin legs and 50 m bed and bank construction also remain. Rebuilt regional relief will set the final hill heights. [Basin dispositions](evidence/bc27/REPORT.md) · [P9 source terrain](evidence/pi27/REPORT.md) · [Tile seams and restart](evidence/tt27/REPORT.md)

Order inside S5 is by land area from the ledger: plains (54.8%), collision range hinterland and front (10.8%), lake country (area to measure within about 125 miles of the four shores), plateau (6.5%), alpine (6.2%), lowlands, fjord coast, then the five small classes.

## 4. Carry-over

The carry-over inventory lists 137 LP obligations, including the eight land rulings, three navigation requirements and the authored river systems. R102-1 supplies regional relief in bound hill country. D-113 supplies the level-plain texture. D-115 completed individual review for all 225 proposed block placements. D-116 directs 50 m construction, with D-117 supplying the production volume. D-118 through D-120 bind the coast-wide marked fjord network, both submerged continuations and the corrected shoreline through both former blockers. An obligation stays on the list until a passing terrain test demonstrates its control or the author closes it. [Retained LP carry-over](evidence/fx28/CARRY_OVER_LP.json) · [Current construction bindings](evidence/fx28/BINDING_INPUTS.json) · [Current block table](evidence/xp27/current_r1/out/BLOCK_BINDINGS.json)

## 5. From LP to the world

As the 20 November "Global completion after LP" table, with these additions: locators and base verification for the 141 rows on other sheets before any binding; a ledger and a drainage skeleton per sheet; the sheet-specific rulings named in stage S8; the retention decision before the world run (about 16 TB at 100 bytes per cell against about 11 TB free); the tuned second climate pass named and frozen as the baseline.

## 6. How to tell the route is not converging

Bring it to the author, with the evidence, if any of these holds:

- After S5 on plains, the author's plate judgment is "not yet" on two successive forms for the same subtype, with the numbers passing.
- A bank cannot reach its count at the required grade for a class that covers more than 5% of LP land.
- The carry-over list grows between two audits, or a row is accepted in more than three rounds without being carried.
- The ruling-test runner reports a failure that the operator cannot remove without breaking another ruling: that is a conflict between rulings and is the author's to resolve.
- Measured whole-tile cost puts the LP run beyond the available disk or beyond a time the author accepts.

## 7. Terrain decisions and construction status

The D-117 production store at `F:\LP-terrain` accepts independently checked terrain and water, drainage controls and restart files, up to 1,000,000,000,000 bytes. The dry-sheet inventory covers 3,849 native work windows and approximately 36.63 billion 50 m land samples. Current district and island assignments now cover the 723 windows previously missing block ownership. [Capacity](evidence/wh27/REPORT.md) · [District and island dispatch](evidence/io28/REPORT.md) · [Production releases](evidence/st28/REPORT.md)

Both R13 openings follow the replacement shoreline in D-120 and continue into submarine valleys under D-119. The earlier 11.30 and 12.10 km trial crossings identify the two sites. The blue water in the revised plan sets the banks through both passages. Marine water is at 0 m and both sills are at −170 m. [Maps and registration](evidence/fr28/REPORT.md) · [Constructed mouths and submarine valleys](evidence/of28/REPORT.md) · [Coast-wide construction controls](evidence/fj28/REPORT.md)

The northeastern split-outlet lake has a regional water elevation of 258.08775 m from the complete rebuilt shore-plain mean of 293.08775 m. The 55 outstanding 24/74 cells now have individual stages between 0.34250 and 26.26493 m and a descending path to 0 m sea. Five low dry-bank positions have individual shoreline fits. The assigned level concerns the unnamed northeastern lake. The four named inland lakes retain their own stages. [Regional grades and checks](evidence/ro28/REPORT.md) · [Absolute channel table](F:/LP-terrain/water/24-74/channel-levels-metres.csv)

**D-112 closes the through-river placement question.** The marked map supplies seven mandatory systems on LP and eight on Arisca–Ulthwain. Preserve every drawn branch and fit local meanders to the terrain. Additional tributaries grow from drainage. Both marked divergent lakes need descending outlet valleys to their separate coasts and intervening higher land. [Author's directions](obligations/records/lp_mega_rivers_20261127/RULING.md) · [Registered networks](evidence/ms27/REPORT.md) · [Terrain and routing evidence](evidence/mr27/REPORT.md)

The four divergent outlet valleys now have measured trial tributary networks. At the 35 m test lake elevation, 24 tributaries draining at least 1,000 km² join the longer northeastern LP river and 14 join the shorter river. Every join is upstream of its mouth. Carry the marked courses and these drainage checks into the rebuild of the surrounding plains. Use the resulting lake levels and seasonal inflows to evaluate discharge on each branch. [Tributaries and independent catchment checks](evidence/tf27/REPORT.md)

**27 November construction.** The D-111 cargo dimensions now apply to all 34,356 southern and 41,607 northern channel sections. All three northern shore approaches and both confluences have passing depth and turning room. A native-bed route through Carrand connects the two fairways. Seasonal flow, the loaded draft and achievable upstream speed still require hydraulic and vessel tests. The southern Riftlands margin has terrain weights across all 3,081 ruled cells. [Northern fairways and lake transit](evidence/nf27/REPORT.md) · [Southern course and Riftlands margin](evidence/wy27/REPORT.md)

**Level-plain texture and placement.** D-113 adopts the seven sites across four continents and half weight for each tree-screened survey. Typical relief within 1 km is 1.476 m, with a registered range of 0.817 to 2.366 m. The two 50 m test terrains passed all four measures and drained to their outlets. D-115 completes the D-114 individual review for all 225 blocks in 16 districts. The ground eligible for the texture fills the original plain footprint in 167 blocks, fills part of it in 37, and is absent in 21. Use the signed eligible cells for the D-113 form and carry the accepted edge treatments into district height construction. [Registered limits](evidence/lp27/REPORT.md) · [Test terrains](evidence/lv27/REPORT.md) · [Accepted treatments and maps](evidence/pa27/REPORT.md) · [Production bindings](evidence/pb27/REPORT.md)

The registry also records the 25 November rulings on the Isles of Fain, the P1 and P4 receivers, the LP-8 collision front and raised sea floor, the country within about 125 miles of the four lake shores, range aprons, the 60/40 plateau split, the core rule and the names of the six large ranges. LP-R03 is Kav Oritha, LP-R04 Kav Alar and LP-R05 Num Ista. D-107 sets the extent of the uplifted sea bed in LP-E021. The mountain-front height allowance, marine province registry and shore-profile standard need their evidence before review. The tuned climate pass still needs its reproducible baseline. [Geological map and ruling](obligations/records/lp_geology_20261127/RULING.md)
