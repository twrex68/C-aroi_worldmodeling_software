# Summary of the 23 and 24 November session

**Later the same day** the prescribed audit was run. It found the registry incomplete and the gate passable, repaired both as far as it reached, and produced the plan update and the prompt series. Its report is `ChatGPT/terrain_progress_audit_20261124/REPORT.md`; where its numbers differ from those below, the report holds.

For the author. One page. The detail is in the [handoff to Codex](CEAROI_CLAUDE_TO_CODEX_HANDOFF_2026-11-24.md).

## What you asked for and what was done

| You asked | Result |
|---|---|
| Audit readiness for LP and world terrain | Verdict: measurable engineering progress, terrain unproven. About 0.04% of LP land generated at 50 m, none accepted. Zero of eleven required reference banks qualified |
| Build the instance ledger | 105 LP instances in one table. Plains are 54.8% of the land; one instance of 105 has a bound subtype |
| Draft plains subtypes, one plate | Proposals by block. You corrected three things: purple high plains on the north coast are fjordland, LP-E021 is highland plains, the interior lake area is high lake and valley country |
| Collect the four-lake definitions | Carrand 645 m, Wuran 605 m, Osul 550 m, Saral 1,045 m, with the connector, the falls and the beds. The surface in use holds the lakes at 84.5 m. None of your October decisions is in it |
| Audit all work from the beginning | 1,162 decisions on record, 314 of them fixing geography. Your answers settled the base, the method and twelve stale questions |
| Find out why rulings are not followed | Rulings were prose that had to be remembered. Nothing in the tools knew one existed. Of 314 geography rulings, 23 were cited in the documents a new session reads, and no test cited any |
| Fix it before more terrain work | Done as three steps on pull request 104, which is open and not merged |

## What now exists

- **A registry of your geography rulings by place.** 269 current rows. Ask it about any LP place by name or coordinates and it answers with your words and whether the data carries them.
- **A gate in front of the job launcher.** A job on a region that overlaps a ruling the inputs do not carry is refused. An exception has to name the ruling, a reason and an authority, and is recorded.
- **A short `AGENTS.md`.** Your standing rules in 10 KB, with the lookup as rule one. The old file is kept whole as `AGENTS_LOG.md`.

## What it showed straight away

- The mountain front built in attempts 24 to 26 was on the wrong side of LP-E008. You ruled on 24 September that the front faces west. The pilot passed 29 checks, and none of them asked.
- Seven rounds of valley fitting at one station fitted a front valley to hinterland ground.
- On LP, 80 of your 97 current rulings are carried by no input. Only 13 are verified in the base.

## What it does not do

- It does not check that terrain honours a ruling, only that work on a place has the ruling in its inputs. Tests of the rulings themselves are the next step and are not written.
- It covers LP. The other sheets have 141 rows expected in the base and not checked. On LP three quarters of such rows were not where assumed.
- The registry was extracted by assistants. It may be missing rulings.
- A job can still state falsely that it touches no place. That is recorded and the audit checks it.

## Waiting on you

1. Your word on merging pull request 104, after you have read the new `AGENTS.md` for anything of yours that is missing.
2. LP-ISL-097: Isles of Fain or Farhold.
3. Basins P1 and P4: kept closed, as you said on 27 September and 24 November, or drained as you routed them on 4 October.
4. LP-8: whether "western back edge" means the outer western edge.
5. LP-E021: enclosed mountain plain or open highland tableland.
6. The extent of the high lake and valley country.

## What Codex does next

1. Runs the new audit, which tests this session's work and its own work of 21 to 24 November against the registry.
2. Integrates: the merge on your word, the decision log, the live pointers, the one layout charged.
3. Lists every uncarried LP ruling against the step that will carry it, and brings you the ones it cannot place.
4. Writes tests for your rulings.
5. Builds toward the LP plate with every job passing the gate: reference banks in order of area, the join in the production route, the lake country, the sea floor from a province registry.

No terrain was generated, accepted or changed in this session. One review layout was used, on your release.
