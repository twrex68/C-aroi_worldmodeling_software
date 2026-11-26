# Full-history audit of authored decisions and work, project start to 23 November 2026

Commissioned by the author on 23 November: audit all work to the beginning of the project, say what needs integrating and what was rightly discarded, and surface anything not fully clear with its context. Read-only. No production file, ruling file, ledger or control was changed. Findings are proposals for the author.

## 1. Bottom line

1. **Every height surface in use was last built on or before 1 October.** LP's control surface was written at 11:04 that day and the last of the eleven sheet candidates at 15:02. About 100 of your geography decisions were made after that. None of them can be in any height surface the project is building from.
2. **Your decisions were recorded and then not carried.** Of 314 decisions that fix geography, 23 are cited anywhere in the documents a new session is told to read. For the 93 made between 2 October and 12 November, the figure is 5.
3. **Your three corrections today had all been ruled before.** The purple "high plains" on the northern coast are 81% inside the fjord districts you outlined on 2 October (R121-6, R122-1, R125-1). The "high lake and valley country" is the red circle of R138: the seven instances I proposed sit 58% to 100% inside its raise mask. You were asked to repeat yourself because the current work does not load either file.
4. **Most earlier work was not thrown away by decision. It was left behind when the front moved.** Of 60 work streams, 19 reached your acceptance or were awaiting your review and are no longer in use. For the early height builds I can point to the ruling of yours that replaced each one. For most of the later ones the replacement was an assistant's choice, a pause that never ended, or silence.
5. **The changes of direction that were yours are sound and should stand.** They are listed in section 5. The problem is not that the approach changed. It is that each change dropped the geography along with the method.

## 2. What was audited and how far to trust it

| Source | Read by | Rows |
|---|---|---:|
| Rulings R2 to R151, 146 files | Six extraction runners, every file complete | 660 |
| Carrand and Saral approvals, 35 profile files and three records | One runner | 38 |
| Author instructions in AGENTS, the 12 November plate decisions, category and island frameworks, the globe charter | One runner | 90 |
| November decision log, D-1 to D-90 and its open list | One runner | 104 |
| Decision queue (about 199 questions) and gazetteer | One runner | 46 |
| October work records (1 MB repair plan and four others) | One runner, grep-first | 224 |
| Work streams: 28 handoffs, plans and audits | Three runners | 60 streams |
| **Total** | | **1,162 decisions, 60 streams** |

- The runners were Sonnet agents following a written runbook that told them to extract and not to judge. All classification in this report is mine.
- **Check of the extraction.** Of 780 rows that quote you, 769 quotes are found word for word in the cited file; the other 11 are quotes the runner joined or shortened. That tests fidelity of what was extracted. It does not prove nothing was missed.
- **Checks I ran myself on saved data:** the dates and inputs of the LP control surface; the falls site, lake levels and class raster on that surface; the overlay of all 105 LP instances with your fjord districts and the R138 raise mask; citation counts in the governing documents; existence of the staged control files.
- **Not done.** I did not open each of the 1,162 rows against its source. I did not test the ten other sheets' surfaces cell by cell against their rulings; for those I rely on the build dates. The October work-record runner used helper agents of its own, which I had not asked for; its quote check passed at 168 of 171.
- Row-level data: `full_history/MERGED.json`. Runbooks, batches and scripts are in `full_history/`.

## 3. The structural finding: surfaces against rulings

| Period | Your geography decisions | Cited in the current reading set | Where they live now | In a height surface in use? |
|---|---:|---:|---|---|
| To 1 October (R2 to R116) | 210 | 14 | The eleven sheet candidates built 26 September to 1 October, the class rasters, the districts and contracts | Mostly yes, at the old coarse resolution, and only where the September build implemented them |
| 2 to 8 October (R117 to R147) | 50 | 2 | Staged control files and producers that were installed and never run on a full sheet | **No** |
| 9 October to 12 November | 43 | 3 | Approval files for the four lakes and the connector; sea footprints; the target map | **No** |
| 13 to 23 November | 6 | 4 | The current LP track | Partly (pilot patches) |

"Current reading set" means the README, the handoffs of 16, 17 and 20 November, the coding prompt, the audit prompt, the LP architecture, the November decision log, manifest v6, the policy file and the November entries of AGENTS.

The November LP work takes the 1 October LP surface as its fixed parent and builds finer relief on top. So it inherits September's geography and nothing later.

## 4. What needs integrating

Each item is a decision of yours that is still valid, as far as the records show, and is absent from the surface and from the reading set. Evidence is in brackets.

### 4.1 Lishan and Palantine

| # | Decision | Source | State today |
|---|---|---|---|
| A1 | Four lake surfaces: Carrand 645 m, Wuran 605 m, Osul 550 m, Saral 1,045 m; plains at surface plus 35 m; floor of 500 m | R138, R139, selection of 10 October | Surface has 84.5 m and 287.4 m [fresh] |
| A2 | Raise extent: your red circle, about 10.1 million km² of LP land | R138-1.4, R139 | Mask staged, never applied. It covers 90% of the lake-rich lowland class and 52% of the lowland class [fresh] |
| A3 | Falls in your yellow box, five falls, about 400 m, retaining strip removed | R138, R139, falls geography approval | Surface still has land to 1,923 m beside open ocean in the box [fresh] |
| A4 | Falls fronts 50 to 68 km wide, ten break islands with heights of 25, 80 and 100 m, estuary channel and shelf north of the falls | Carrand approvals, 10 and 11 October | Design payloads only |
| A5 | Four lake beds (for example Carrand mean 700 m, maximum 1,500 m), northern basins C1, C2, C3, C5 with C4 a flowing reach | Approvals of 10 and 11 October | Payloads only |
| A6 | Saral to Carrand connector: about 1,700 km, width 1.6 to 6 km, depths 10 to 15 m mean and 35 to 40 m deepest, 77 tributary courses, bank openings, head-land and joins | Twelve Saral approvals | Payloads only |
| A7 | Nine fjord districts by your outlines; all land inside becomes fjord upland of 700 to 2,500 m with a 150 km inland taper | R121-6, R122-1, R125-1 | LP district is 8.04 million km² on the instance map; the fjord class holds 3.05 million of it. 3.43 million km² classed as plain, plus parts of lake lowland and lowland, lies inside it [fresh] |
| A8 | Your drawn fjord and valley strokes: 1,239 trunks and 21,944 tributaries on LP, with rules for shore termination, mouth depth by trunk length, and density | R133 to R137, R141, R144, R145 | `control_LPF-b1_full.json`, 267 MB, staged 6 October. Zero references in the reading set [fresh] |
| A9 | Two R13 fjords opened to the ocean with a 170 m sill | R116-4, R117-6 | Class raster still seals them. The 22 November fixtures rebuilt the openings from scratch |
| A10 | Two art-artifact boxes on LP cleared to sea | R135-3 | Staged in the control only |
| A11 | Mountain interiors: floors never below about 1,000 to 1,500 m in ordinary ranges and 2,500 to 3,500 m in the highest, by the crest rule | R121-2, R123-1, R124-1 | Producer installed, never run on LP. Today's "E021 should be highland plains" restates it |
| A12 | Passes are raised high plains | R117-7 | Not in the surface |
| A13 | Every closed mountain basin over 1,000 km² gets a graded outlet; at most one endorheic basin per continent | R117-9 | Not in the surface. The 21 November pilot instead adopted 43 coarse-surface sinks as controls (D-57) |
| A14 | Basin routing for Lishan and Palantine: L4 drains both ways, L2 by L3 to the west shore, P2 the one kept endorheic basin, five Riftlands basins exempt | R127, R128 | Tracked routing file predates the R128 and R130 corrections; version 2 was ordered and never made |
| A15 | Continent boundary between Lishan and Palantine by your yellow lines | R126-1 | Not in the instance inventory |
| A16 | Rough-country regions LP-1 to LP-8 with the ground you described (for example LP-7 "canyonlands, buttes, mesas, similar to Utah"), their tilts, and LP-3 as fjordland high country | R100, R101, R103 | Built into the September surface as coarse relief. Absent from the district inventory, which is six days older. The November plains proposals did not consult them |
| A17 | Summits ride on raised ground with no ring moat; the only hard cap is 8,424 m | R129, R135-1 | Fixed in the producers, proven on two sheets' windows, never rebuilt on LP |
| A18 | Sea footprints for Libera and Kunis accepted as sources; the target map; the unit-1 river ends in the Palan Sea at 34.265°N 85.082°E; Minith needs its own identity | 18 October and 9 November | Partly carried (the names are in the README). The footprints and target map are not cited |
| A19 | "No enclosed basin intended" at the marked points of the lone at 61.15°N 72.34°E; lone 225 and lone 18 need more carving | 24 and 30 October | Belongs to the October LP candidate, which is no longer the base |

### 4.2 Other sheets and the world

| # | Decision | Source | State today |
|---|---|---|---|
| B1 | Kethara's northernmost lake is a bay, joined to the sea by a 5 km channel; lakes 1 and 3 drain by accepted fjord trunks; the others drain by terrain grade | R140, R143 | Staged in the Kethara control only |
| B2 | Basin routing on every continent, including the kept endorheic basins and the Arisca correction (no endorheic basin) | R127, R128, R130, R142 | Routing ledger, not rebuilt |
| B3 | Fjord districts and drawn compositions for Ela Tarëm, Kethara, Kal Torith, Arisca-Ulthwain; Kal Torith's banded density | R122, R133, R141 | Staged controls only |
| B4 | Maris lakes 1, 4 and 6 rise with their ground; one western Alturasia basin stays low | R123-2, R124-2 | Not built |
| B5 | Fresh sea floor from a province registry, keeping only the sea walls' function, Minith, the circumpolar passage, the authored deeps and the 3,834 m mean | R117-3 | Not built. Trench placements B3, B5, B10 and reef rules are recorded and waiting |
| B6 | Farhold islands: Titha's second shield, rift zones, the bay and inlet, reef sequence | R107 to R113 | In the Farhold candidate of 1 October, which was never accepted or rejected |

### 4.3 Method and process decisions that still bind and are easy to lose

- **The joining rule of 2 November.** Authored features and prescribed drainage are fixed; coarse placeholder heights and incidental coarse-raster paths must not be promoted to constraints. D-57 and the 23 November coastal scoring both lean on coarse-raster paths.
- **Show the author before a fit touches an authored feature** (same rule).
- **Lake surfaces are level and sit 35 m below their surrounding plain** (R11, R12).
- **No sea cliff above 1,100 m, on sea coasts, fjord sides and lake shores** (R107-7, R108-1). Carried in the September surface. Any new 50 m carve must keep it.
- **The seam rule**: plateaus and cliffs grade into the land (R106).
- **Rounded authored numbers carry about 3% variance** (R23).
- **Channel paths are general direction only and should meander** (R25-4).

## 5. What was rightly discarded or replaced

Each has your ruling or instruction behind it.

| Discarded | By | Note |
|---|---|---|
| ETOPO as seed, comparator or acceptance target | Author, 31 October | Old ETOPO results are history only |
| Land resolutions of 2 km, 250 m, 75 m and 25 m as the target | Author, 31 October, 1 November, 11 November | 50 m stands. The scientific register still says 25 m |
| Six to twelve examples per subclass | Author, 9 November | Seven to fifteen stands |
| Exact Earth-terrain mosaics and the 7,774 km² fitting-coverage target | Author, 12 November | Earth seeds up to 20% are allowed conditionally (D-16), not implemented |
| The old sea-floor geometry (shelves, slopes, plain, ring trenches) | R117-3 | Function of the sea walls is kept |
| Bathymetry before the fjords and the medium update | R120 replaced R114-10 | Paused by your reordering, not abandoned |
| Hosted test runs | Author, 13 November | Local attestations stand |
| The Carrand pilot's bespoke execution path | Author, 18 October ("stop all work") | The design approvals in 4.1 were explicitly carried forward by the same record |
| Falls at 41.5 to 44.3°N, then at 62.5°N 73.4°E | R77 replaced R74-4; R138 replaced R77 | The yellow box stands |
| Falls width of 20 miles | Falls-fronts approval, 10 October | 50 to 68 km stands |
| Lishan's front facing east | R89-1 replaced R87-3 | Lishan west, east-dipping slab |
| LP-3 fading to a plain | R103-1 replaced R100 | Fjordland high country |
| Arisca's endorheic lake country | R128 withdrew R127 | Arisca keeps none |
| The Ela Tarëm sketch-extraction lineage | R133 | Your fresh marking plates replaced it |
| Kunis as the unit-1 receiving sea | Target map, 9 November | Palan Sea |
| Heights v6 through v15, world stitch v1, the droplet erosion pilot | Successive rulings R19 to R40, R28, R84 | Each replaced by the next build with your sign-off |
| The 2,950 m northern cap | R8 | Progressive polar flattening |

## 6. Not clear: put to the author with context

These are the cases where I cannot tell from the records whether something was dropped by decision.

**U1. The eleven sheet candidates and Farhold (1 October).** They passed their gates and were shown, and I find no record that you accepted or rejected them. On 29 October an inventory written by an assistant relabelled them "historical verified comparison candidates". Yet the November LP work uses the LP candidate as its fixed parent surface. *Are those candidates the base to build on, a comparison only, or should the sheets be rebuilt with the October rulings first?*

**U2. The October LP rebuild (driver versions 55 to 64, 23 to 30 October).** It reached "review pending". You gave detailed repair directions (R151) and asked whether it improved on the 1 October candidate; that question has no recorded answer. On 31 October you ordered Earth-referenced shaping for all terrain and said the rejected smooth LP baseline must not advance. The work then moved to small pilots and this line was not mentioned again. *Was that whole rebuild rejected, or only its plains?* It matters because its mountain and summit repairs are not in the surface now in use.

**U3. The detail you accepted on 9 November ("Yes, retained").** The fitted detail of attempt 7 on the first LP unit was accepted. Six days later its method was replaced after an assistant diagnosed it as building in the wrong order. You approved that session to "fix and repair" and merged its work. I find no statement about the accepted result itself. *Is that accepted area still to be preserved, or did it go with the method?*

**U4. The September mountain and plains pipeline (uplift field, erosion driver, glacial stage, plains stage, seam grade, cliff collapse).** These built everything in the current surfaces. The November architecture replaces them with district carvers from Earth reference banks and mentions none of them. Your 12 November correction asked for district carvers, so the direction is yours. *Should the district carvers replace those stages everywhere, or only supply finer detail on ground those stages have already shaped?* The answer decides whether items A7 to A17 are applied by the old producers or have to be rebuilt inside the new ones.

**U5. Coarse sinks as controls.** D-57 approved "C2 elevations and sanctioned sinks" for one pilot. R117-9 says closed mountain basins over 1,000 km² get outlets and each continent keeps at most one endorheic basin, and R127 and R128 route every basin. *Does D-57 stand only for that pilot?*

**U6. The other purple blocks.** Fifty blocks of high, steep ground (1.35 million km²) sit on small tropical islands and at mid latitudes, entirely outside your fjord outlines. Today you said the purple high plains are fjordland. *Does that apply to these, or are they island interiors under the island rules of R100 and R101?*

**U7. Level inland plain against the September rulings.** D-40 made the level inland plain its own class and you offered to draw through-rivers. The September regional schedule gave much of LP's interior specific characters, and R97 required at least one super river on LP. *Do the rivers you intend to draw replace R97's river, or add to it?*

**U8. Climate and hydrology baselines.** The climate baseline and first hydrology pass were accepted in September and paused by R83 until the terrain was done. The second-pass tuning was left as an experiment with its adoption question (ADQ-53) unanswered. All of it sits on the old geography. *Keep as the starting point for the feedback cycle, or treat as superseded?*

**U9. Things never started or never mentioned again.** The storms and hazards layer, the large world map, and the cold archive of working copies on F: (your decision on whether to delete them was never recorded). *No action proposed; listed so they are not lost.*

**U10. Unanswered questions put to you.** Seventeen from the old queue are still open, among them: the northern sea wall's "about 2,000 ft" crest (depth or height), Kal Torith's capped ranges and weak fjord strip, mountain fronts steeper than Earth's, the Enidar plateau losing 550 m under the seam rule, the arc name Anasura or Sana Ger, Kethara's fjord detail pick, and LP pass complex 14. Fourteen more are open in the November log. The full list is in `full_history/MERGED.json` (rows with an open question).

## 7. Work streams: what to reconnect

| Stream | Reached | What happened | Recommendation |
|---|---|---|---|
| Staged author-drawn controls, five fjord sheets | Awaiting consumption | Never loaded after 9 October | **Reconnect.** Highest value: it is your own drawing |
| Four-lake design payloads (levels, beds, falls, islands, connector) | Approved designs | Execution stopped 18 October; designs explicitly carried forward, then not cited | **Reconnect** as controls |
| Fjord districts, mountain-interior rule, basin routing, continent split | Accepted | Producers installed, never run on full sheets | **Reconnect**; route through U4 |
| Glacial stage with the receiving-level mechanism | Verified | Listed as current on 29 October, absent from the November architecture | Reconnect through U4 |
| Sea-cliff collapse, seam grade, spike grade | Accepted | In the September surfaces; the collapse step's order was found wrong and never re-verified | Keep the rules; re-verify when next run |
| Marine registry, Minith throat control, marine proofs | Accepted | Still valid inputs for the fresh sea floor | Keep |
| Districts, boundary contracts, structural direction fields | Accepted | In use | Keep; update for A7, A15, A16 |
| Reusable package (run control, lake accounting, cell areas, recovery) | In use | In use | Keep |
| GIS conversion pilot | Pilot | Still cited | Keep |
| Climate baseline, hydrology pass 1, wind repair | Accepted or verified | Paused by R83 | See U8 |
| October LP rebuild | Review pending | Dropped without a ruling | See U2 |
| Slice chain and attempt 7 detail | Accepted | Method replaced | See U3 |
| Earth-reference admission gate | Verified | Not mentioned after 31 October | Low priority; note only |
| Noise-projector plains carver (13 to 15 November) | Failed morphology | Closed by diagnosis, merged on your word | Rightly closed |

## 8. Why the audits did not catch this

The audit prompt starts at the previous cutoff, caps the window at seven days, carries earlier findings without reopening them, and tests the work against the README. It never tests the README against your rulings. A decision therefore stays visible only while its region is the active front. The falls and lake raise were set aside on 9 November with the words "does not gate this unit", which was true for that one frame and was read afterwards as closed. My own audit this morning repeated the error.

## 9. What this means for the registry you asked for

The first rows are already identified: section 4.1 and 4.2 are the registry's opening entries, each with place, value, source and state. `full_history/MERGED.json` holds all 314 geography decisions with their places and values, 210 of them from before 1 October, which still need a cell-level check against the sheets. The check you described (a planned region may not overlap an obligation its control surface lacks) can be run today for LP using the instance ledger, the fjord-district mask and the raise mask; `full_history/LP_INSTANCE_VS_OCTOBER_RULINGS.json` is a first version of that overlay.

Questions U1 to U5 decide how the registry is applied, so they come first.
