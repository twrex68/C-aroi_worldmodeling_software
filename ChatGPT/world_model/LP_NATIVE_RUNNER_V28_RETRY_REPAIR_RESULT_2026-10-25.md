# Held native runner v28 retry repair — 25 October 2026

**Result: bounded code repair passed; full LP source and terrain remain held.** The author answered “proceed with repair” after the [runner reassessment](LP_FULL_NATIVE_RUNNER_REASSESSMENT_2026-10-25.md) and its explicit operating-law §2.3 question. This authorizes the scoped code cycle only. No Carry tile, source field, erosion run, hydrology or GIS generation changed.

## Same-line change and REUSE CHECK

The existing `c1_s12_medium_chain_v27.py` (parent SHA-256 `5128b6a3bf3adfb5487a442c05f595c9f613567beb7415ec3341d457ae1b3e96`) was extended through `_s12_patchers/make_medium_chain_v28.py`, SHA-256 `e332c74ba846e446466cf24502b5dae763e002e1da43817e944ad7a427738258`. Generated `c1_s12_medium_chain_v28.py` SHA-256 is `d506e44476418a28e38b2d090601e932db5211409e65cfd73cea89ce465890b0`. The REUSE CHECK in the patcher and generated header names v27, the existing v9 retained-source retry, tracked-run v3 and `world_model.owned_process_v1`. No second importer or runner tree was made.

Only the verified-native Stage C branch gets the new guard. One `--native-job-report` **base** now yields a fresh numbered report stem per attempt while the runner command and scientific tracked command remain identical. Before v9 may archive partial work, the guard checks the complete prior owner start/result/lock set, exact command and generation paths, unchanged resource limits, a completed owner result with zero active processes, ordered report names, and any existing recovery manifest's source/profile identity. Missing, mismatched, live, resource-stopped or host-ambiguous prior attempts are refused. The global `RUN_ENABLED=False` remains in place; the code cannot launch any source or terrain producer yet.

## Bounded qualification

The parameterized `_scratch/native_runner_retry_fixture_v28.py`, SHA-256 `a0d73cbc96d5f056e60ad8edbf27a599b47f926083376c7cf02d175e1f5ff65c`, passed its eleven named checks in 4.789 s, then again in 4.344 s after the fixture accepted sheet/profile arguments. It tested fresh identity, refusal of unowned partials and incomplete owner reports, a stopped nonzero worker failure selecting the next report, refusal of active workers and resource stops, changed scientific command and foreign profile, a matching retention manifest, and a report-number gap. The ordinary and native v27/v28 dry plans were byte-equal. A separate non-dry v28 invocation returned the intended **`HOLD before stageC`** at `RUN_ENABLED=False`, before source hashing or owner launch. The temporary fixture tree was removed after each passing run; its resolved path was checked inside the project first. No dependency installation was needed.

Two maintainer corrections are recorded. The patcher first failed AST parsing on a generated line break, **before writing v28**; it was corrected. A generated-code review then found its worker-failure check accepted only exit code 1; the patcher was corrected to accept any nonzero integer exit code before qualification. The first generated v28 file was removed and regenerated from the unchanged pinned v27 parent. No producer attempt or accepted artifact was invalidated.

**Preflight path-count miss:** the [reassessment](LP_FULL_NATIVE_RUNNER_REASSESSMENT_2026-10-25.md) proposed at most 15 created paths. Repeating the tiny fixture created its approximately eleven temporary directory/file paths twice; the first and final v28 publications add four temporary/final path events, before the patcher, fixture and this record. This exceeded that planning cap despite leaving only the intended code and record files. The temporary tree is absent and no scientific data was touched. This is a G4 estimation defect; future fixture preflights must count repeated temporary creation and patcher regeneration, not only persistent files. No further fixture or producer run is being added in this cycle.

## What is still unqualified

v28's **actual owned full-source command has not run**. The fixture qualifies its local retry decisions, while the October 25 384-tile proof separately qualifies bounded v9/tracker/owner recovery. Full 1,920-tile memory and I/O, real v28 source execution, a host-event relaunch, independent whole-field acceptance and G6 publication semantics remain open. A source-only narrow release and its resource limits need their own preflight and §2.3 confirmation; global enablement is not authorized. Stage D, LP terrain, shoreline/hydrology and GIS remain held.

**§7 wall-clock spent:** approximately 18:53–19:07 MDT for patching, two tiny fixture runs, non-dry hold check and record; the tool outputs measured 4.789 s and 4.344 s for the fixtures.

**§7 compute and disk consumed:** Python parse/import and two tiny temporary fixture trees, both cleaned; no source tiles read for generation, no terrain computed, no large output retained.

**§7 files added:** three persistent code files and this result record; the author queue is updated. Approximately 22 temporary fixture path events plus four patcher-publication path events exceeded the proposed 15-path budget; exact cache-file events were not counted.

**§7 product value:** the installed runner line now has a fail-closed same-command retry decision for native source import, preserving the verified Carry and removing one concrete blocker before the full LP source build.
