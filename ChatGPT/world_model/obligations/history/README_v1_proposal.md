# Registry of authored obligations by place, version 1

Built 23 November 2026 at the author's direction ("Yes, start registry"), from the full-history audit and the author's answers of the same day. **This is a proposal held in the advisory workspace. It binds nothing until the integrator installs it.** No production file, ruling file, control or ledger was changed.

- Rows: [REGISTRY.json](REGISTRY.json), [REGISTRY.csv](REGISTRY.csv)
- Check: [check_region.py](check_region.py) · builder: [build_registry.py](build_registry.py)
- Sources: `ChatGPT/terrain_progress_audit_20261123/FULL_HISTORY_AUDIT.md` and `AUTHOR_ANSWERS_2026-11-23.md`

## What a row is

One decision of yours that fixes geography: a level, a position, an extent, a class of ground, a drainage relationship or a dimension. Each row carries the place, the values, your words where the source quotes them, the source file and line, its standing, and how it is carried today.

**The base rule the registry is built on** (your answers of 23 November): the 1 October sheet candidates are the base for geography only. Heights and relief are rebuilt. Your numbers remain controls.

## Counts

314 decisions were taken in. 274 are current obligations. The other 40: 16 superseded by a later ruling of yours, 12 that are Earth reference sources or pilot extents and not features of the world, 4 withdrawn with the rejected late-October rebuild, 3 open questions, 2 duplicates, 2 pilot-only, 1 closed question.

| Sheet | Current obligations | Expected in base, unchecked | Staged control | Design file | Ruling text only | Not carried | November track |
|---|---:|---:|---:|---:|---:|---:|---:|
| lp | 106 | 63 | 16 | 19 | 7 | 1 | 0 |
| kethara | 32 | 22 | 8 | 0 | 2 | 0 | 0 |
| arisca_ulthwain | 31 | 19 | 9 | 0 | 3 | 0 | 0 |
| world | 29 | 28 | 0 | 0 | 1 | 0 | 0 |
| ela_tarem | 27 | 22 | 4 | 0 | 1 | 0 | 0 |
| karas_guran | 25 | 20 | 4 | 0 | 1 | 0 | 0 |
| farhold_group | 23 | 22 | 0 | 0 | 1 | 0 | 0 |
| alturasia | 20 | 17 | 1 | 0 | 2 | 0 | 0 |
| sironia | 18 | 13 | 4 | 0 | 1 | 0 | 0 |
| kal_torith | 16 | 8 | 5 | 0 | 3 | 0 | 0 |
| maris | 16 | 9 | 4 | 0 | 3 | 0 | 0 |
| polnaria | 13 | 13 | 0 | 0 | 0 | 0 | 0 |
| unassigned | 12 | 8 | 1 | 0 | 1 | 0 | 2 |
| kal_ushar | 9 | 6 | 2 | 0 | 1 | 0 | 0 |
A decision that names two sheets is counted under both, so the column totals exceed 274.

| How it is carried | Meaning | Count |
|---|---|---:|
| Expected in base, unchecked | Dated on or before 1 October. Should be in the geography base. Not yet checked cell by cell | 200 |
| Staged control | A mask or control file exists. No current code loads it | 38 |
| Design file | An approved design file exists. No terrain carries it | 19 |
| Ruling text only | Exists only as words in a ruling or record | 14 |
| November track | Made inside the current LP work | 2 |
| Not carried | Tested on the base and absent | 1 |

## The check

`check_region.py` takes a planned or saved LP region and exits with failure when the region overlaps a current obligation that the control surface does not carry. It accepts a native pixel box or an instance name. An obligation can be accepted explicitly by name, which leaves a record of the choice.

Four runs on today's state:

| Region | Overlapping obligations | Not carried | Result |
|---|---:|---:|---|
| Attempt 26 pilot window (collision front and rolling plain) | 0 | 0 | Pass |
| LP-E037, the lake-rich lowland around the Carrand system | 26 | 20 | **Fail** |
| LP-E020, the large northern plain | 12 | 8 | **Fail** |
| LP-E024, the plain used for attempts 21 to 26 | 9 | 1 | **Fail** |

The LP-E037 failure lists exactly what today's conversation found by hand: the lake raise extent over 99% of the instance, the four lake levels and beds over 71%, your fjord district over 16%, and the falls. LP-E020 fails on the fjord district over 40% of it. LP-E024 fails only where it touches the lake raise extent. Had this check existed on 18 November, the plains proposals of today would have been stopped before they were drafted.

**The attempt 26 pass is weak.** Only 37 of LP's 106 current obligations have a machine locator. The other 69 are not tested. A pass means "no located obligation is violated", not "nothing applies here".

## What version 1 does not do

1. **69 LP obligations have no locator.** Examples: the rough-country regions LP-1 to LP-8, the Lishan and Palantine boundary, basin routing, the Saral connector course, range types and fronts, the super river. Their places exist in older files (province ledgers, routing ledgers, the control file's stroke lists) and need to be bound.
2. **200 obligations are assumed to be in the base and are unchecked.** They were implemented by the September build, which you have now ruled a base for geography only. Each needs a test of whether its position or class is truly on the class raster, and a note where it is a number that must become a control.
3. **Only LP has locators.** The other sheets have rows and no masks.
4. **Standing rules are not in the check.** Rules that apply everywhere (lake 35 m below its plain, no sea cliff above 1,100 m, sharp fronts by mountain type, plateaus may dissect, authored river levels hold) need their own short list and their own tests.
5. **Supersession was curated by hand** for 16 rows, from what the rulings state. One is my reading and not stated in the source: that R138's yellow box replaces R77's falls location.
6. **It reads the audit's extraction.** The extraction was checked for quote fidelity (769 of 780), not for completeness.

## The audit step to add

Proposed wording for the next version of the recurring audit prompt. It is a proposal; the prompt file is not edited.

> **Test the governing documents against the ruling chain.** Before assessing the window's work, load the registry of authored obligations. (1) For every ruling, approval or author instruction dated inside the window, confirm it has a registry row, or state why it fixes no geography. (2) Run the region check on every region generated, planned or proposed in the window; report each failure and each acceptance with its justification. (3) List current obligations whose carrier is a staged control, a design file or ruling text only, and state which of them lie on the critical path named in the README. (4) A finding that an obligation "does not gate this unit" is a statement about one region. Carry it as open, with that region named, until the obligation is carried by a control the production route loads. Never close it by scope.

## Where it would be installed (integrator's decisions)

- The registry and check move from this folder into the project's maintained code, with tests.
- The production manifest references the registry, so "complete authored production obligations still require binding" has something to bind to.
- The preflight of any real attempt calls the check and records its output.
- The instance ledger gains a column listing each instance's uncarried obligations.

## Suggested order for working through it with the author

1. Bind locators for the 69 unlocated LP obligations, starting with the ones that cover the most ground.
2. Check the 63 LP obligations assumed to be in the base.
3. Write the standing-rules list and its tests.
4. Repeat for the other sheets, in the order they will be built.

---

# Second round, same day: locators bound for LP

The author said "Yes, bind them". Locators now come from rasters and ledgers the project already holds. The mapping is in [locators_round2.py](locators_round2.py).

| | Before | After |
|---|---:|---:|
| Current LP obligations | 106 | 102 |
| With a machine locator | 37 | 90 |
| Not tested by the check | 69 | 12 |

Four rows left LP because a keyword had put them there by mistake; their subject is another sheet.

## Where the new locators come from

| Obligations | Locator | Source file |
|---|---|---|
| Rough-country regions LP-1 to LP-8 and their tilts and kinds | Region raster built from your R101 bindings | `uplift_field_20260927_v2_lp`, field `region_id` |
| Lishan and Palantine boundary | Where the two continent labels meet, buffered about 45 km | `continent_ids_20261004_v1` |
| Basin routing for Lishan and Palantine | The 21 closed basins named in the routing ledger | `basin_inventory2_20261004_w1_lp`, `basin_routing_20261004_v1` |
| Range types and front directions (LP-R01, R03, R04, R05) | Range raster from your circles | `ranges_20260918_v3` |
| Collision front, glacial lake region, long interior system, basin and range | District instances | `districts_20260920_v9` |
| Saral connector and its eight approvals | The 78 approved courses, buffered about 13 km | `saral_connection_design_v3.work` |
| Estuary north of the falls | Approved guide line, buffered | `carrand_estuary_review_v3.work` |
| Mid-mountain islands and the completed island coasts | Boxes from the island inventory | `island_inventory_20261001_v3` |
| Lone mountains, channels, lakes, Riftlands | Class and stamp rasters | `ranges_20260918_v3`, partition v17d |
| Northern flattening, three accepted valleys, the "no enclosed basin" lone, Minith, Angrathan Peninsula | Boxes computed from stated coordinates | Stated in the rulings |

## The check, rerun

| Region | Overlapping | Not carried | Result |
|---|---:|---:|---|
| Attempt 26 pilot window | 4 | 0 | Pass |
| LP-E024, the plain used for attempts 21 to 26 | 16 | 2 | **Fail** |
| LP-E037, the lowland around the Carrand lakes | 35 | 21 | **Fail** |
| LP-E020, the large northern plain | 17 | 8 | **Fail** |
| LP-E021, the plain you corrected to highland | 17 | 9 | **Fail** |

LP-E021 fails on the lake raise extent over 32% of it and on the Saral connector, which crosses it. LP-E024 now also fails on the 25 October ruling that LP-R04's collision front faces west.

## A conflict the new locators exposed

The attempt 26 pilot window passes the check, because the four obligations it overlaps are all marked "expected in base". Reading those four turned up a conflict that the pass hides.

- **Your ruling (R89-1, 24 September):** "r04, r05 front faces west (lishan sits west heading east into palantine and subducting beneath)". The ruling names LP-R05 as instance LP-E008 and replaces the earlier "front east" reading.
- **The pilot:** the joined face runs from LP-E008 on the west to LP-E024 on the east. The work built a collision **front** on that face, with frontal valleys draining east onto the plain, and its records call it "the west-dipping LP-E008 collision front". That is the wording of the earlier ruling R35-4, which R89-1 replaced.
- **What follows if I have the geometry right:** the side of LP-E008 that meets LP-E024 is its east side, which under R89-1 is the hinterland, not the front. Attempts 24 to 26 and the seven rounds of valley fitting at station 5064 then modelled the wrong flank, using frontal-thrust gorges as references where the hinterland bank applies.

I have not verified this beyond the block positions and the ruling text. It needs the integrator to confirm which flank the pilot face is on. I flag it because it bears directly on the collision-front work.

It also shows a limit of the check: "expected in base" rows pass silently. Until those rows are verified, a pass is not a clearance.

## Assumptions in this round

1. **Range numbering.** I read range label k on the raster as LP-R with number k. It fits the count of thirteen and the places I can check, but no file states it.
2. **Region numbering.** Region labels 1 to 8 follow the order of the bindings file (LP-1, LP-3, LP-4, LP-5, LP-6, LP-2, LP-7, LP-8). I checked each against its centroid on the raster.
3. **Minith is approximate.** It lies on the southern edge of the LP sheet; its authored dimensions are in the world frame and belong to the marine registry rows.
4. **Buffers are mine.** About 13 km around the connector courses, about 45 km around the continent boundary, 80 pixel boxes on stated points.
5. **Basin labels** are the ones the routing ledger names. That ledger predates the R128 and R130 corrections for some continents; for Lishan and Palantine the labels are unchanged by them.

## Still without a locator (12)

| Obligation | Why |
|---|---|
| Target map of 9 November; Libera sea footprint (18 October) | The registered masks are in the October evidence and need converting to the sheet frame |
| Regional requirements for the seas and coasts (R14-2); the 1 km area-of-interest list | Checklists, not places on one sheet |
| Volcanic register and arc classification (R41-2, R42-2) | Island groups; need the island raster by group |
| Super river on LP (R97) | No place until the hydrology places it |
| Lone and range classifications by stamp component (R17-1, R22-2, R22-3) | Need the stamp-component raster those numbers refer to |
| A superseded-override note (R31-A4-3) and the fjord category definitions | Not places |

---

# Third round, same day: the "expected in base" rows for LP, verified

The author said "Yes, verify them". Each of the 58 LP obligations that had been assumed present in the 1 October geography base was tested against the class rasters, the district inventory and the control files. Facts are in [BASE_FACTS.json](BASE_FACTS.json) (written by [verify_base_facts.py](verify_base_facts.py)); verdicts and their reasons are in [verification_lp.py](verification_lp.py).

## Result

| Verdict | Count | Meaning |
|---|---:|---|
| Verified in base | 6 | Tested on the class rasters and present |
| Verified in part | 7 | The feature is present; one stated aspect is absent or untested |
| Staged control | 30 | Not in the base. It exists as a control file that current work does not load |
| Standing rule | 4 | A rule on rebuilt heights, not a place |
| Old hydrology only | 3 | Exists only in the September hydrology on the old geography |
| Not carried | 4 | Tested and absent |
| Not an obligation of the base | 4 | Two release checklists, one open question, one bookkeeping note |
| Unclear | 2 | Put to the author below |

**Thirteen of fifty-eight were in the base as assumed, seven of those only in part.** The assumption that a ruling made before 1 October is "in the base" was wrong for three quarters of them. Most were implemented in September as inputs to the height build (region rasters, range types, fjord profiles, island overrides). With heights now rebuilt, those inputs are control files that nothing loads.

LP after this round: 96 current obligations. None is unverified.

| How LP's 96 are carried | Count |
|---|---:|
| Staged control file | 46 |
| Approved design file | 19 |
| Verified in base, in part | 7 |
| Ruling text only | 6 |
| Verified in base | 6 |
| Not carried | 5 |
| Standing rule | 4 |
| Old hydrology only | 3 |

## What the tests found

- **Lakes are sealed and level, as ruled.** Five lake bodies; no lake cell touches ocean or fjord; every surface has zero spread.
- **The two northern fjords are fjord class and still sealed.** Exactly the 67,382 cells of your override, and not one touches the ocean. R13 and R116-4 both say they open to the sea.
- **The Riftlands class is present** at 530,860 cells against a ruled basin of 540,404.
- **The three lobes of the Carrand system are one body on the raster.** Your October approvals treat Carrand, Wuran and Osul as separate lakes with separate levels, so they need separate masks. Those exist in the lake-bed design files.
- **Your rough-country regions sit on district classes that contradict them.** LP-7, which you described as Utah-like canyonlands, is 49% collision class and 17% plain on the district inventory. LP-3, ruled fjordland high country, is 45% lake-rich lowland and 45% lowland. LP-5 and LP-6 are about two thirds plain. The inventory was made six days before you described the regions and was never updated.
- **The stale wording that misled the pilot is in the inventory itself.** LP-E008's note still reads "west-dipping", from the ruling yours replaced. The range-types file has the correct west-facing front for LP-R04 and LP-R05. The marine registry was never moved to the version your ruling ordered.
- **Range numbering is confirmed.** The range-types file ties range label k to LP-R with that number, so that assumption from the last round is now a fact.

## The check after verification

| Region | Not carried | Result |
|---|---:|---|
| Attempt 26 pilot window | 2 | Fail: front direction, and the plate-boundary datum missing from the marine registry |
| LP-E024 | 6 | Fail |
| LP-E021 | 13 | Fail: Saral connector, lake raise, the LP-7 canyonlands region, range types |

## Two unclear items for the author

1. **Three accepted closed valleys against the outlet rule.** On 27 September you accepted three closed intermountain basins on LP, each 7,800 to 9,700 km², as built (R104-4). On 2 October you ruled that every closed mountain basin over 1,000 km² gets a graded outlet (R117-9). The later ruling appears to replace the acceptance. Is that right?
2. **LP-ISL-097.** Your ruling of 21 September (R44-2) moved it from the Farhold Islands to the Isles of Fain, calling the earlier grouping a transposition error. The gazetteer table and the island inventory both still list it under Farhold Islands. Which is right?

## What is left

- 141 obligations on the other sheets and the world are still "expected in base, unchecked". On LP three quarters of that assumption failed.
- 10 LP obligations still have no locator.
- The standing-rules list is not written.
