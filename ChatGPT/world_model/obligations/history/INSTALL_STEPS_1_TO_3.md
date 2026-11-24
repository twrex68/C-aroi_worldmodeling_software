# Steps 1 to 3: what is ready, and what installing them changes

24 November 2026. The author said "Yes, do them first". Everything below is built and tested as a candidate in this folder. **Nothing outside this folder has been changed.** The three installs each touch a file that belongs to the integrator or affects every session, so they are laid out here for one explicit go-ahead.

## Step 1. The registry as the single record, with a name crosswalk. Ready.

| Piece | File | State |
|---|---|---|
| Registry rows | `REGISTRY.json`, `REGISTRY.csv` | 269 current obligations; all 96 on LP verified or classified |
| Name crosswalk | `CROSSWALK.json`, built by `build_crosswalk.py` | 479 names for LP: 105 instances, 13 ranges, 8 regions, 21 basins, lakes, islands, named sites. No alias collisions |
| Lookup | `lookup_place.py` | Answers "what has the author ruled about this place" by name or coordinate |
| Shared code | `registry_lib.py` | One implementation behind the lookup, the check and the gate |

To install: the author states that the registry is the record for geography rulings. Then the folder moves to a maintained location (suggested: `ChatGPT/world_model/obligations/`) and its tests join the suite.

Known gaps: locators exist for LP only. The three Carrand lobes resolve to the whole lake body, because their separate outlines are stored in a local frame whose origin is not recorded beside them.

## Step 2. The gate in front of the job launcher. Ready, not wired.

`obligations_gate.py` sits in front of the existing supervisor and changes nothing inside it. Each round's `run_job.ps1` currently ends with:

```
& $taskPython -B -m world_model.owned_process_v3 --project $taskRoot ... -- $taskInterp -B $taskWorker ...
```

Installed, that line becomes:

```
& $taskPython -B <obligations>/obligations_gate.py --project $taskRoot --declaration (Join-Path $taskRound 'OBLIGATIONS.json') --report (Join-Path $taskRound ($Job+'_owner')) -- $taskPython -B -m world_model.owned_process_v3 --project $taskRoot ... -- $taskInterp -B $taskWorker ...
```

and each round carries one `OBLIGATIONS.json` saying either which regions of the world it touches or that it touches none, with a reason.

Behaviour, each covered by a test in `test_obligations_gate.py` (13 tests, all passing on the real LP rasters):

- No declaration, or an empty one: refused.
- "Touches no part of the world": allowed only with a stated reason; recorded for the audit.
- A region overlapping a ruling the inputs do not carry: refused, naming the ruling. The job does not run.
- An exception: needs the ruling's identifier, a reason and an authority; recorded in the job's report.
- A region on a sheet without locators: refused unless that gap is accepted by name, so other sheets cannot pass silently.

What it would do today: refuse the attempt 26 window (front direction), and refuse any job on the lake lowland, the northern plain or the plain you corrected to highland.

To install: add the gate call to the `run_job.ps1` template the integrator uses for new rounds, and add the test file to the suite. Closed rounds are not touched.

A limit to be honest about: an assistant can still declare "no world region" falsely. The gate makes that a recorded statement instead of a silent omission, and the audit step checks those statements. It cannot make a false statement impossible.

## Step 3. The always-loaded instruction file. Drafted.

`AGENTS_PROPOSED.md` is the proposed replacement: about 8 KB in place of 289 KB. It leads with the lookup rule, then your precedence rule, the base rule from 23 November, the standing targets and how work is done, each with its date.

To install:

1. Copy the present `AGENTS.md` to `AGENTS_LOG.md` unchanged, so no history is lost.
2. Replace `AGENTS.md` with the proposed text.
3. New status notes go to `AGENTS_LOG.md` from then on.

This is the change with the widest effect: it alters what every Claude and Codex session reads first. It is also fully reversible, since the old file is kept whole.

Things you should check in the draft before it goes in: that no standing instruction of yours is missing, and that the wording of each rule matches what you meant. I built it from the dated author instructions in the present file and from your answers of 23 and 24 November. I did not carry the older session reading orders (S5 to S13), which now live in the log.

## Who applies them

I am in the advisory role and have not been given a scoped task that covers editing the root `AGENTS.md`, the run-job template or the production tree. Three ways to proceed:

- **I apply all three on a branch**, with one commit per step and the tests run, for you or Codex to review and merge.
- **Codex applies them** from this file, as the integrator.
- **I apply steps 1 and 2 on a branch, and you review the `AGENTS.md` text before step 3 goes in.**
