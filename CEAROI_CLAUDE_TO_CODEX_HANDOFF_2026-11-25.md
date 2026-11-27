# Claude to Codex handoff, 25 November 2026

**27 November update.** The [author's geological map](ChatGPT/world_model/obligations/records/lp_geology_20261127/RULING.md) answers the northern LP-E021 question in this dated handoff. Use its yellow and orange fills for the uplifted sea bed and surrounding high plains. Its northern fjord hatch overlaps the uplifted substrate near Wuran and Osul.

**25 November update.** PR 104 merged at `f50416349` after the committed-revision suite passed 542 tests. Local S1 and S2 work continues from that merge. The dated handoff below preserves the incoming state. [Attestation](ChatGPT/world_model/evidence/ap25/REPORT.md) · [Current production checks](ChatGPT/world_model/evidence/sv25/REPORT.md)

The author: "prepare handoff for codex to continue work according to the audits results and current architected plan to terrain production". This hands the state of pull request 104 at commit `17a383526` to Codex. Claude returns to the advisory role (D-34) unless the author scopes another task.

It adds to the [24 November handoff](CEAROI_CLAUDE_TO_CODEX_HANDOFF_2026-11-24.md) and does not replace it. Where the two differ, this one holds. Everything written here by Claude is a claim to test. The author's quoted words are authority. Nothing here releases an attempt, a layout, an acquisition, storage or a merge.

## 1. State in six lines

1. **Nothing has been integrated yet.** All guardrail work sits on branch `claude/obligations-registry-20261124`, pull request 104, open and **not merged**. Stage S0 has not been started by anyone.
2. **The audit's verdict stands:** measurable engineering progress, terrain unproven, and results that contradict rulings for the mountain side of attempts 24 to 26 and for every unit built on the old lake levels ([report](ChatGPT/terrain_progress_audit_20261124/REPORT.md)).
3. **The registry has 334 rows, 289 current.** On Lishan and Palantine 115 are current, and 85 of those are carried by no input: 47 staged controls, 19 design payloads, 10 ruling only, 6 not carried, 3 for the hydrology layer.
4. **The author answered every geography question the audit raised**, on 25 November. Section 3 lists the answers. They are in the registry and the answer record, with the author's words.
5. **The plan is the [build plan update](ChatGPT/world_model/LP_BUILD_PLAN_UPDATE_2026-11-24.md)** and the ten-stage [terrain build series](consulting%20-%20claude/proposed_prompts/terrain_build_series_20261124/00_README.md), S0 to S9. Both are proposals until the author adopts them.
6. **No terrain is accepted, no source is admitted, attempt 27 and the full LP plate stay held.** Generated real 50 m area is about 0.04% of LP land. Zero ruling tests exist.

## 2. Read in this order

1. This handoff.
2. `AGENTS.md`, then one lookup, from the main checkout so the rasters resolve:
   `ChatGPT/world_model/.venv/Scripts/python.exe ChatGPT/world_model/obligations/lookup_place.py . "LP-8"`
3. [The audit report of 24 November](ChatGPT/terrain_progress_audit_20261124/REPORT.md): sections 1, 3, 6, 8 and 10.
4. [The build plan update](ChatGPT/world_model/LP_BUILD_PLAN_UPDATE_2026-11-24.md): what changed in the architecture, what survives, the route table.
5. [The series README](consulting%20-%20claude/proposed_prompts/terrain_build_series_20261124/00_README.md) and the stage prompt you are about to work.
6. `ChatGPT/world_model/obligations/records/AUTHOR_ANSWERS_2026-11-23.md` from the heading "Answers of 25 November to the conflicts the audit surfaced" to the end.
7. [The 24 November handoff](CEAROI_CLAUDE_TO_CODEX_HANDOFF_2026-11-24.md) for the gate's behaviour, what is not in the repository, and the pitfalls. Its section 7 (open with the author) is replaced by section 5 below.
8. [The coding master prompt of 24 November](consulting%20-%20claude/proposed_prompts/CEAROI_CODING_MASTER_PROMPT_2026-11-24.md) for method.

## 3. Author answers of 25 November

Each has a registry row and the author's exact words in the answer record. They are not in the decision log; enter them there as the next D numbers (stage S0, item 5).

| Subject | Answer | Registry row |
|---|---|---|
| Range fronts | "ranges get modest apron". A range has a modest foothill apron where it meets the plain (R121-2). The 23 November answer stands for the front itself: collision, Andean and alpine sharp; eroded, upland and volcanic graded | `OBL-R121-2a` |
| Small plateaus | 60% dissect, 40% keep the guard of 2 October (the seam ramp takes at most about 40% of local width). Confirmed: "Yes, 60/40". Plateaus with stated heights keep them | `OBL-ADQ138-2026-11-25`, `OBL-R121-3` |
| Core rule | "keep the original cores dominant, shoulders can rise close, but there should still be a peak where it was drawn." A ridge shoulder may branch or join another peak and stays lower than the peaks | `OBL-R151-core-dominance` |
| Basins P1 and P4 | "for p1 and p4 follow the 10/4 routing." P1 drains east to the lake, P4 north to the Carrand (R127). P2 stays closed and is Palantine's one closed basin | `OBL-R104-4`, `OBL-R127-1-Palantine` |
| Collision front and the plain west of it | The Kav Alar and the Num Ista have their collision front on the west. The land between them and the Kav Oritha is a risen sea floor plain "like you find in utah/nevada/colorado (geologically not climactically)", base elevation 3,000 to 5,000 ft (914 to 1,524 m), with mountains and plains rising from it. The Kav Oritha has its hinterland on its west | `OBL-FRONT-SEAFLOOR-2026-11-25` |
| LP-E021 | Where it lies between those ranges it is that raised sea bed, "geographically varied across it". Its northern part is not answered | `OBL-E021-2026-11-25` |
| High lake and valley country | "anything within ~125 miles of the shores of lake osul, wuran, carrand, or saral." A distance rule (about 201 km). It replaces the seven-instance list | `OBL-LAKE-COUNTRY-2026-11-25` |
| Island groups | The Farhold Islands lie between the Libera and the Jenti. The Isles of Fain divide the Palan, the Kunis and the Runiric. LP-ISL-097 is one of the Isles of Fain | `OBL-ISLAND-GROUPS-2026-11-25`, `OBL-R44-2` |
| Range names | LP-R01 Num Anasia (Shieldwall), LP-R02 Num Ri (Ristvan), LP-R03 Kav Oritha (Dragontail), LP-R04 Kav Alar (Breakmounts), LP-R05 Num Ista (Southern Breakmounts), LP-R06 Kav Lasi (Mask). Off the LP sheet: Num Granshi (Endless), Kav Caslia (Mistral), Kav Ziem (Ice) | `OBL-RANGE-NAMES-2026-11-25` |

### What these answers do to the plan

These are Claude's readings. Check each against the lookup before building on it.

- **Stage S4 no longer waits on P1 and P4.** The drainage skeleton routes both. Only P2 stays closed on LP.
- **A new landform is ruled and has no class, bank or operator:** the risen sea floor plain between the Kav Oritha and the Breakmounts. The base elevation is an author's number and so a control. It covers region LP-8, the southern part of LP-E021 and whatever else lies between LP-R03 and LP-R04 and LP-R05; its extent is not drawn. Propose the extent on a plate and ask once. The Earth analogue named is the geology of Utah, Nevada and Colorado, which points the bank at basin-and-range and high-plateau examples. The climate of those places is not the model.
- **Roles for three ranges are now fixed by name and by number.** LP-R04 and LP-R05: front west (R89-1), hinterland east. LP-R03: front east (R89-1c), hinterland west. The 25 November answer agrees with both. LP-R05 is LP-E008, so the east face that meets LP-E024 is hinterland, as the 24 November handoff says.
- **A sharp front still gets a modest apron.** The front operator needs both: the sharp rise and the apron below it. "Modest" has no number; do not invent one. Measure aprons on the front bank and show the author.
- **The plateau split needs a rule for which plateaus dissect.** The author gave the share, not the selection. The precedent is a seeded share per sheet (R104-7). Propose it; do not assume it.
- **The lake country is cut by a line, not taken by instance.** Build the 201 km buffer from the four lake shores on the native grid, measure what it cuts, and bring it to the author on the stage S3 plate. The registry row holds an enclosing box only, so the gate reads it wider than the rule.
- **The gazetteer and island inventory v3 are stale** for LP-ISL-097. Correct them at source in stage S3 (island join).
- **The toponym concordance** (`wiki articles/TOPONYM_CONCORDANCE.md`) still says the Breakmounts, the Mask Mountains and others are "not yet tied to an atlas ID". That file belongs to the setting track. Report the binding to its owner; do not edit it from the terrain track.

## 4. What Claude changed after the 24 November handoff

All on the pull request branch.

| Commit | Content |
|---|---|
| `40b6bb8ea` | The audit: gate version 2, `declared.py`, 14 registry rows, the plan update, the carry-over list, the coding prompt, audit prompt v6, the stage prompts, `AGENTS.md` repairs |
| `5a5a051c7`, `4d6ca61e8` | The author's answers on aprons, plateaus and the core rule |
| `17a383526` | The six geography answers, the range names and spellings, two author pictures stored through LFS by exact path in `.gitattributes` |

Evidence, none of it an attestation:

- The two obligations test modules pass, 38 tests, after every registry change.
- The full suite last passed with 537 tests before the 25 November registry edits. It has not been rerun since, and never under the owned supervisor.
- `check_on_lp_rasters.py` has not been rerun since the 25 November rows were added.
- The range binding was checked by drawing the range raster and comparing it with the author's picture by eye. The picture is not georeferenced.

Known weak points in the 25 November rows. Fix them in stage S1; do not work around them.

- `CARRY_OVER_LP.md` lists 81 rows. The registry now has 85 uncarried LP rows. Regenerate it with `checks/carry_over_lp.py` and place the new rows.
- `OBL-ISLAND-GROUPS-2026-11-25` is a standing rule with a whole-sheet box. It appears in every LP lookup.
- `OBL-LAKE-COUNTRY-2026-11-25` and `OBL-E021-2026-11-25` carry boxes, not shapes.
- `OBL-ADLOG-OPEN-2-tile-edge-crossings` is still marked an open question. The author answered it on 23 November (valleys may cross tile edges at shared heights). Confirm against the answer record and close the row with the evidence.
- Locator paths point into `v3_new_world/modeling/intermediates/rf1`, which exists only in the main checkout. Run the lookup with the main checkout as root, or set `CEAROI_ROOT`.

## 5. Open with the author

Run the lookup and search the decision queue before putting any of these. One question each, with a plate where the choice is about a place.

1. **The merge of pull request 104**, and whether a committed-revision attestation is written first.
2. **Adoption** of the plan update, the 24 November coding prompt, audit prompt v6 and the stage prompts.
3. **The northern part of LP-E021.** Its box covers the Kav Oritha itself and the land toward the Shieldwall. Whether that land is the same raised sea bed is not answered.
4. **The extent of the risen sea floor plain**, as a drawn candidate.
5. **The lighter bank grade**: a written definition, then the level-plain re-registration with its three blockers (24 November handoff, section 7, item 6).
6. **The front's height budget**: the registered 110 m front amplitude cannot reach reference incision.
7. **The shelf province registry** for Libera and Kunis, and the reference standard for a shore-normal profile.
8. **The tuned climate pass**: which saved generation, named and frozen with a replay.
9. **The through-rivers**, at the author's pace.
10. **Range numbers for the Num Granshi and the Kav Caslia** on the southern sheet, when that sheet is worked.
11. **Whether the untracked audit and ledger folders are committed** (24 November handoff, section 5).

Still owed and not the author's to do: an audit by a session that did none of this work, with [prompt v6](consulting%20-%20claude/proposed_prompts/CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v6.md). The 24 November audit was self-review in part.

## 6. Order of work

The stage prompts hold the items, pass conditions and stops. This is the order and what each stage needs from the list above.

**Now: S0, integrate and harden.** [Stage prompt](consulting%20-%20claude/proposed_prompts/terrain_build_series_20261124/S0_INTEGRATE_AND_HARDEN.md).

- Review the diff of `40b6bb8ea` to `17a383526` as a reviewer, not as its author. Run the two obligations modules, the full suite in an owned worker, and `check_on_lp_rasters.py`.
- Without the author's word on the merge, do items 1 and 3 to 9 on the branch and wait.
- Close the two holes the audit left: a job started without the launcher (supervisor v4, null path bit exact for every other caller) and a worker that does not prove its window (`require_inside`).
- Enter the decisions of 23 to 25 November in the decision log. Add the status note at the top of `AGENTS_LOG.md`. Correct the README status paragraphs, which still describe 16 and 17 November.

**Next: S1 for LP together with S2.**

- S1: sweep the ruling files for missing rows. The audit checked 7 sources of about 150 and found about one decision in five missing. Until this is done, an empty lookup does not mean the author was silent. Add route rows, narrow the broad locators, run the whole-registry quote check, regenerate the carry-over list.
- S2: build the ruling-test runner. Start with the tests the 24 November handoff names in section 8, step 3, and add from 25 November: P1 reaches the lake and P4 the Carrand; P2 closed; base elevation of the risen sea floor plain inside 914 to 1,524 m with the 3% allowance; steep side west on LP-R04 and LP-R05 and east on LP-R03; a peak at each drawn lone core and no shoulder above it. The proof of the runner is that it reports the LP-E008 front fault on attempt 26.

**Then: S3, bindings, with its one plate.** The block-level table with roles, the lake-country buffer line, the candidate extent of the risen sea floor plain, the island join. The plate needs a layout released by the author.

**In parallel from S3:** the S4 drainage skeleton, which needs no attempt, and bank qualification for the plains subtypes and the hinterland. Banks are the long pole: zero of eleven no-bank classes are qualified, and plains are 54.8% of instanced land.

**Then S5 to S9** as the route table in the plan update gives them: operators and banks by land area, coast and sea, the LP plate, the other sheets, the world.

**Stopped, and to stay stopped:** station 5064 valley fitting; Corprey bin corrections; any tuning toward coarse terminals; any real attempt before S2 and S4 are in place.

## 7. Rules that bind every round

They are in `AGENTS.md`. These are the ones the audit found broken.

- Look the place up before proposing, measuring or asking. Search the decision queue for the question's own identifier before asking the author anything.
- Every round passes the gate. Never change a carrier, widen an acceptance or shrink a declared region to make a refusal go away. A carrier changes only with evidence in the row and a test.
- When the author rules, write the row in the same turn, copy the words exactly, and read it back. Edit `REGISTRY.json` and regenerate the CSV; a suite test compares them.
- A specific ruling survives a later general one. Surface it for confirmation; never mark it superseded on your own reading.
- Bind the author's place-words as candidates and ask once. The range names were held as candidates for one turn and the author's picture settled them.
- The repository's commit guard refuses binary files without a storage rule. Add an exact-path LFS line to `.gitattributes`, as the review plates do.
- The repository has `* -text`. Preserve bytes; do not normalise line endings.
- Do not run Python from a heredoc in Git Bash on this host. Write the script to a file.
- No em dashes anywhere.

## 8. How to tell the route is not converging

The plan update, section 6, lists the signs. Bring any of them to the author with the evidence. The first to watch: the carry-over list growing between two audits. It grew from 81 to 85 on 25 November because the author ruled on new ground, which is the registry working. It must fall once S3 and S5 begin to carry rows.
