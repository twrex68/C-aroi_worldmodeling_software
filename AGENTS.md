12 December 2026. Start with ChatGPT/world_model/loop/session-start.ps1
in .claude/worktrees/obligations-registry. The handoff at
ChatGPT/world_model/production_research/critical_review_20261212/CODEX_HANDOFF.txt
governs the three-day CPU measurement, eight fixed milestones and review controls.
Only milestones 1 through 4 are exceptions to the preparation rule. Agents may
record checks passed or failed. Only the author closes 7 and 8 or accepts ground.
Every agent review batch needs identical, blurred and planted-defect controls
and both orders of every comparison. Discard a reviewer missing a control.
A flip gives no verdict. Keep the six shadow cases out of tuning. Preserve
go-live and canyon holds. After these patches freeze the harness through
9 January 2027. Queue proposals for before/after comparison on one real candidate.
One GPU job at a time, 30 minutes maximum. Present workload, data and expected
time and wait for the author's yes each time. Surface every install separately.
No production, acceptance, checkout consolidation or removal is released.

16 December 2026. The author confirms the current west, northeast and east
Riftlands waterfalls. The western river splits into a falls branch and a
sea branch. Preserve both. Trial elevations remain nonbinding. See
ChatGPT/world_model/obligations/records/lp_rift_falls_20261216.

16 December 2026. Use the irregular current LP Riftlands outline. The older
class mask covers 70% more pixels. Preserve all three drawn contacts and
check waterfall assignments separately. See ChatGPT/world_model/evidence/water83/REPORT.txt.

16 December 2026. R01 east of the Riftlands has one southeast outlet
on the current LP drawing. The older two-outlet instruction for R01
is superseded. R06 retains both outlets. See
ChatGPT/world_model/obligations/records/lp_r01_20261216.

16 December 2026. LP authored rivers and shorelines follow the current
regional drawing. E040 lake 4 has BOTH southern outlets. The December 15
single-outlet rule is superseded. Preserve the orange Santhoman canal and
its junction. Supply plausible high ground at apparent natural sources.
See ChatGPT/world_model/obligations/records/lp_geography_20261216.

16 December 2026. Review/Cearoi reference images/Current Authoritative
in the shared project root supplies authoritative world maps. Check these
alongside the regional drawings and text. Surface registration conflicts.
See ChatGPT/world_model/obligations/records/current_maps_20261216/scope.json.

16 December 2026. Only author drawings and author text or spreadsheet
definitions bind terrain. Generated ground, partitions, grades and drainage
remain experimental. Trace each required feature to its authored source.
See ChatGPT/world_model/obligations/records/terrain_authority_20261216/RULING.txt.

16 December 2026. Standing upstream review of terrain engineering.
For each terrain fix, suggestion or finding, the builder and independent
engineering reviewers must check whether an earlier architectural decision
explains it. Follow ChatGPT/world_model/evidence/flow74/REVIEW.txt and
record the competing explanation, discriminating evidence and unresolved
limits. Apply this before a new local adjustment and after verification.
Keep blind visual and goal packets isolated. The independent engineering
review carries the upstream check separately from those frozen roles.

Current amendment dated 1 December 2026: read prompts/CEAROI_CURRENT_GATES.txt
before the historical rules below. The author accepted audit checkpoint
section 4. Larger model/token work needs justified prior approval. Default
tests use approximately 30 percent aggregate CPU and RAM, up to 30 minutes;
GPU use needs individual approval. Every removal needs prior approval of
an explained, named set, including duplicates and temporary files. The author
governs decisions. Review documents use ODT, sheets ODS, simple notes plain text.

Current terrain continuation: read ChatGPT/world_model/README.txt and
ChatGPT/world_model/TERRAIN_CONTINUATION_PROMPT.txt. The justified architecture
is delivered as CEAROI_LP_TERRAIN_PLAN_ARCHITECTURE_2026-12-01.odt in the current
physical audit folder, for author review before a new scientific coupling run.
Cargo detail review follows hydrology carving; authored widths/depths remain.

# Cëaroi project instructions

The original instructions are archived in `AGENTS_LOG.md` (24 November).

## 1. Before you work on any place, look it up

This comes first because it is the rule most often broken.

The author has made over a thousand decisions about this world. You will not find the ones that matter by reading. Ask the registry.

```powershell
ChatGPT/world_model/.venv/Scripts/python.exe ChatGPT/world_model/obligations/lookup_place.py . "LP-E008"
```

A place can be a district instance (LP-E008), a range (LP-R05), a region (LP-7), a basin (P4), a lake or island name, or coordinates ("61.15N 72.34E", or native pixels "4022,3546"). The answer lists every ruling that touches the place, the author's words, and whether the control data carries it.

1. **Before proposing, generating or measuring anything on a region, run the lookup and work from what it returns.** State in your work record which rulings applied.
2. **Before asking the author a question about a place, run the lookup.** If the author has ruled, use the ruling and say so. Do not ask again.
3. **Every job passes the gate.** A new evidence round starts from `ChatGPT/world_model/obligations/run_job_template.ps1` and carries an `OBLIGATIONS.json` naming the regions it touches, or stating with a kind and a reason that it touches none. `obligations_gate.py` refuses a job whose region overlaps a ruling the inputs do not carry. An exception names one ruling that the region overlaps, gives a reason specific to the job and an authority (a ruling, a decision, or the author with a date), and is recorded. The test suite fails on a new launcher that goes around the gate.
   - **A worker that reads or writes real cells calls `declared.require_inside(sheet, box)` before it loads world data.** The gate cannot see what a job does after it starts; this is how the job proves its window is the one declared.
   - **Never change a carrier, widen an acceptance or shrink a declared region to make a refusal go away.** A refusal means an input is missing. Carry the ruling or take the conflict to the author.
   - **A lookup that returns nothing is not proof the author has not ruled.** The 24 November audit found about one ruling in five missing from the files it checked, mostly sheet-wide rules. If the place matters and the lookup is thin, search the ruling files by the place's names before building.
4. **When the author rules, write the registry row in the same turn and read it back** (`ChatGPT/world_model/obligations/REGISTRY.json`, and the CSV beside it). Copy the author's words character for character. Say what it replaces, and whether that is a specific ruling or a general one. A sheet-wide rule gets a row too, marked STANDING_RULE.
5. **Before asking the author anything, search the registry and the decision queue for the question's own identifier** (an ADQ number, a D number, the place). On 23 November two questions were put to the author as open that had been answered on 2 October, and the answers differ.
6. **When the method or the working assistant changes, produce the carry-over list** of what the old path carried, and have the author assign or drop each item.

The registry covers Lishan and Palantine in version 1. For other sheets it holds rows without locators: read the rows by sheet in `REGISTRY.csv` until locators exist.

## 2. How to read the author's rulings

- **Specific survives general.** Author, 24 November 2026: "specfic rulings over take general unless clarified. so if I clarfiy specific exceptions, and later state a general rule, surface the specfics for confirmation but it's presumed that the specifics survive the general."
- **Authored and identified features are fixed; incidental numerics are not.** Author's joining rule, 2 November 2026: preserve specifically identified features and their prescribed relationships, including prescribed hydrology and drainage directions. Numerical tile edges, coarse placeholder heights and incidental coarse raster receiver paths must not be promoted to authored constraints. Before a fit would touch an authored or identified feature, show the author the overlap, the implication and the alternatives.
- **Rounded authored numbers carry about 3% variance** (R23).
- **Bind the author's place-words as candidates.** Never flip a direction or move a feature on your own reading. Show the candidate and ask once.
- **A statement that a ruling "does not gate this unit" is about one region.** It never closes the ruling.
- **A drawn channel gives the general direction only.** The carved path follows a natural river or canyon course with S-curves and bends, honouring the drawn endpoints and authored connections, on all sheets (R25-4).

## 3. What the terrain is built from (author, 23 and 24 November 2026)

- **The 1 October sheet candidates are the base for geography only**: coasts, ranges, lone mountains, lakes, channels, passes and classes. Their heights and relief are rebuilt.
- **The author's numbers remain controls** even where they are heights: lake surfaces, summit data, range tiers, the fjord-upland profile, mountain-interior floors, the 1,100 m sea-cliff limit, falls drops, sill depths.
- **District carvers build the relief.** Stages of the September pipeline may be reused as tools for a specific job. None runs as the pipeline.
- **The whole late-October LP rebuild is rejected.** The 9 November accepted detail is not preserved as heights.
- **Coarse-surface sinks are pilot-only** (D-57). Production drainage follows the author's basin routing and outlet rulings.
- **Authored water levels hold** (D-8). **Earth forms may seed up to 20% of ground, conditionally** (D-16); not implemented, and forbidden in code until a deliberate tested change.
- Fronts by mountain type: collision, Andean and alpine sharp; eroded, upland and volcanic graded. Ordinary small plateaus may dissect. Shape checks are comparisons only; the author's eye decides shape.

Source for this section: `ChatGPT/world_model/obligations/records/AUTHOR_ANSWERS_2026-11-23.md`.

## 4. Standing targets and laws

| Subject | Rule | Authority |
|---|---|---|
| Land detail | 50 m horizontal cells globally, with finer local refinement. Retain actual terrain at that spacing through shaping, hydrology, assembly and export. Upsampling a coarse surface is not detail. | Author, 11 November 2026 |
| LP seas | Shelves and coastal water at 250 m, deep basins at 1 km, for Libera and Kunis plus remaining shelf to the break. Final shoreline before sea polygons. | Author decisions D1, D2, 12 November |
| Sea floor | Built fresh from the province registry and authored controls. The old sea-floor geometry is discarded; the sea walls' function, Minith, the circumpolar passage, the authored deeps and the 3,834 m mean are kept. | R117-3 |
| Earth references | Collect sufficient examples of the feature, district or contact for the named carver or builder. Full grade for shape and seeds, lighter grade for scalar use. No exact copies. | Author, 4 December |
| LP build order | The D3 bank hold lifts. Finish missing or unqualified carvers when the pilot reaches them, on actual features needing acceptance. | Author, 4 December |
| Carver qualification | Preserve effective resolution, provenance, source-use limits and uncertainty appropriate to the intended measurement. Demonstrate useful reference effects, independent comparison, native 50 m terrain, authored controls and drainage, natural joins, restart consistency and the approved F3 appearance. Bank counts alone do not qualify a carver. Existing source permissions and registered ranges do not expand automatically. | Author, 29 November; supersedes generic collection-completion gates, preserves terrain rulings |
| Sources | Fine GIS elevation from multiple independent sources. ETOPO has no role. Bare-earth preferred; vegetated surface models allowed with confidence marked and weighted. | Author, 31 October and 9 November |
| Neighbours | Modules record their natural border set. The share of borders without an Earth corollary is a parameter, zero by default. Authored geography overrides. | Author, 9 November |
| Feedback | The first terrain build feeds hydrology and climate; their outputs feed terrain refinement; affected products are recomputed. | Author, 11 November |
| Climate baseline | The tuned second pass is the baseline for the first pass on new terrain. | Author, 23 November |
| Tiles | Overlapping tiles rooted on river trunks, district dispatch inside them, valleys may cross tile edges at shared heights. | Author, 23 November |

## 5. How work is done

- **Roles.** Codex is the primary code writer (D-34). Claude is advisory and makes no project edits unless the author approves a scoped task. Root ruling files, this file and the state manifest are the integrator's.
- **Working law.** `consulting - claude/proposed_prompts/CEAROI_OPERATING_LAW.md` (adopted by the author, 18 October). For physical-model work, `prompts/CEAROI_MASTER_PROMPT_physical.md`.
- **Repository.** All work goes to https://github.com/twrex68/C-aroi_worldmodeling_software. Local test attestations replace hosted checks (13 November). A green suite is software evidence, not terrain acceptance.
- **Tests.** Author amendment, 30 November: default bounded tests may use approximately 30 percent aggregate CPU and RAM for up to 30 minutes. Larger allocations/longer runs need approval; GPU needs individual approval. Approved long work reports progress at least every 30 minutes. Explicit storage, scientific, attempt and layout gates remain separate. Check actual launcher enforcement and concurrent allocations. Use `ChatGPT/world_model/.venv/Scripts/python.exe` and `tools/run_contract_tests_v5.py` for the world-model suite; the solver must import or the run fails. The runner needs both `ChatGPT` and `v3_new_world/modeling/scripts` on `PYTHONPATH`; a wrong invocation is not a result.
- **Installs.** "do not install anything without surfacing it to me first" (R119-2, restating R15-11).
- **Provenance.** Every producer runs through the tracked-run mechanism and every export carries its provenance (R15, R73-1).
- **Preserve approved construction.** Keep and commit the complete code and reproducible input identities that generate approved terrain forms. Recover the full F3 construction as the quality baseline; selected helpers or a picture do not preserve it. Source: author, 29 November, `ChatGPT/world_model/obligations/records/F3_RECOVERY_ARCHITECTURE_2026-11-29.md`.
- **Keep the whole terrain goal in view.** Architecture uses interacting mechanical processes and their history, with district classes changing materials, structure and process regime. Whole landforms, realistic joins and the approved appearance guide development. Do not substitute isolated numerical proofs, brute-force iteration or inferior diagnostic exports for that goal. All specific terrain rulings survive. Same author source as above.
- **Resources.** File counts are audit information, not limits. Protect memory, CPU and disk headroom. Audit retention after each 50 GB of new payloads. Under the 30 November amendment, explain every proposed removal and obtain approval first, including duplicates, caches and originals after lossless consolidation. Do not apply the earlier routine-cleanup permission. Nondestructive compaction may be prepared within approved limits.
- **Attempts.** Never use a real attempt to find a defect that a fixture or analytical plane can show. Run every form at two or more sizes first. After two failed fixes, stop and diagnose.
- **Models.** Ask before any Opus work. Use the lowest capable model and fresh scoped agents (R118).
- **Plates.** Author plates carry a locator, scale, latitude and longitude, legend and the question (R117).
- **Style.** No em dashes anywhere (7 November).
- **Honesty.** Report failures with their output. Separate implemented, tested, scientifically validated and author-accepted.

## 6. Terrain candidates

Terrain work runs as candidates in `ChatGPT/world_model/loop/`. A candidate is
one visible defect, one change, one bounded run on the fixed review window and
one plate beside the reference. It closes with a plate whose fixed checks pass,
or as a failure with the actual output. Preparation is part of a candidate,
never a unit of its own. One run, two fixes, then close. A plate closes only through independent verification of the saved surface and claims.
Fresh visual and goal reviewers decide pass, revise, reject or unsure before the author is asked.
The author releases
candidates in batches and is the only one who accepts. Stop when the tool says
stop: two closes without a plate, or three plates in one family that are not
better. Commit at every close. The ticket harness of 4 to 6 December is
retired; its queue is a closed record.

Open `ChatGPT/world_model/loop/Open terrain review.cmd` for live author review.
During a run, report measured progress and an estimated finish with the loop's
`progress` command when known. See `BROWSER.txt` beside the launcher.

## 7. Where things are

| Need | Read |
|---|---|
| What the author has ruled about a place | The lookup in section 1 |
| All geography rulings as data | `ChatGPT/world_model/obligations/REGISTRY.csv` |
| Why rulings were being lost, and the fix | `ChatGPT/world_model/obligations/records/WHY_RULINGS_ARE_NOT_FOLLOWED.md` |
| Full history of decisions and work | `ChatGPT/world_model/obligations/records/FULL_HISTORY_AUDIT.md` |
| The 105 LP instances | `ChatGPT/world_model/obligations/records/LP_INSTANCE_LEDGER_README.md` |
| Candidates and progress | `ChatGPT/world_model/loop/CANDIDATES.json` and `BOARD.html` beside it |
| How the registry and gate work | `ChatGPT/world_model/obligations/README.md` |
| Goals, scope, outputs | `README.md` |
| Current handoff and LP architecture | Named in `README.md` |
| Latest status and the diary of rounds, newest first | `AGENTS_LOG.md` (not loaded automatically) |
| The ruling files themselves | `AUTHOR_RULINGS_*.md` in the root; R2 to R4 in `ChatGPT/` |

## 8. What is not here on purpose

Round-by-round status, resource balances, attempt counts and evidence links belong in `AGENTS_LOG.md` and the round reports. Add each new status note at the top of `AGENTS_LOG.md`, as was done at the top of this file before. They change every day and crowded out the rules. If a status note seems important enough to live here, it is probably a ruling and belongs in the registry.
