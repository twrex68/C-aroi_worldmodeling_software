# Stage S0 branch verification, 25 November 2026

Stage S0 reached its branch stop. Publication and the independent v6 audit remain open. The first integration target is the evidence launcher used by district workers. Attempt 27, the LP plate and final sea polygons remain held.

## Input review

The PR worktree started at `8b45b69d2`. Its only changes since the handoff's `17a383526` were the handoff and its README pointer. Review covered the gate, worker window checks, closed launcher list, registry and answer changes from `40b6bb8ea` through `17a383526`, including the audit commit itself.

- The LP-8 lookup, using the branch registry and the main checkout's rasters, returned 30 applicable rulings. Thirteen lack input carriers and eleven other current LP rows have no locator. R89-1 governs the range fronts, and the 25 November controls govern the inter-range sea bed. This software round used a fixture declaration. It changed zero geography carriers and took zero overlap exceptions.
- The row data give 334 records, 289 current, 115 current on LP and 85 uncarried on LP. The uncarried rows comprise 47 staged controls, 19 design payloads, ten ruling-only rows, six marked uncarried and three hydrology rows. All exposed CSV fields match their JSON projections. The earlier test compared IDs alone.
- The audit fixed the original launcher declarations. The owner could still start a new evidence job directly, and the suite skipped workers recorded only in a control file. In the window proof, an out-of-bounds instance slice could be clipped or empty before `all()`. Checking fractional dimensions only after rounding could also turn an invalid interval into a one-cell window.

## Changes and verification

The v4 maker pins v3 by SHA-256. Removing its single inserted check reconstructs every v3 source byte. Existing launchers retain their original owner. In a new evidence round, v4 verifies an affirmative receipt at the report stem and its matching gate environment before it creates a lock, work directory or process. Direct CLI fixtures cover missing, malformed, negative and unbound receipts. The successful owned suite exercises the ordinary launcher.

The worker and gate now use the same window validation before instance-mask slicing. The suite reads every new control manifest, verifies the recorded worker against its hash, and checks recognizable world-data paths against the declaration and an actual call to the window guard. Imported aliases are supported. Static source inspection cannot establish which dynamically constructed path a worker opens. Real workers must still call the guard on the actual window before reading cells.

The inventory found 99 historical launchers and one new gated S0 launcher. There were no launcher additions between `085767774` and the incoming branch head. The historical list and v3 are byte-identical to the incoming branch.

| Check | Result |
|---|---|
| Original obligations modules | 38 passed |
| Final obligations modules | 43 passed |
| Real LP raster checks | 13 passed on the incoming checks and 13 on final readback. The eastern contact reports both R43-1 and R89-1. |
| First owned suite | 542 discovered. One failure and 31 errors traced to Numba cache filenames exceeding the Windows path limit. [Failed run](tests_r1/out/TESTS.json) |
| Corrected cache path | 542 passed, zero skips. The job used extended Windows path syntax inside the same owned directory. [Suite](tests_r2/out/TESTS.json) |
| Final owned suite | 542 passed, zero skips. All 62 test-module hashes match the final working tree. [Full result](tests_r3/out/TESTS.json) · [Stopped owner](tests_r3_owner.result.json) |

The D09 receipt and the original PNG match SHA-256 `adbb4c90b2c2504316d7178d26dbc12e4fc2757e7e61a59453646790c6228465`. The shared ledger moves from 205 used against 165 allowed to 206 against 166. The original 40-layout overrun persists, with zero layouts available. The three stopped owners and retained files draw on the existing short-test and storage allowances. [Checkpoint](checkpoint/CHECKPOINT.json) · [File inventory](checkpoint/RETENTION.json)

## Decisions and planning denominator

Decisions D-91 through D-104 enter the 23 to 25 November answers and their scope. The README and architecture give the current production route. Dated reports carry annotations above their original bodies. The pilot's 43 sinks and 481,008 fixed elevations describe its drainage experiment. R89-1 and the author's hinterland answer stop the frontal-thrust fitting at 5064. R117-3 requires fresh marine geometry. [Decision log](../../AUTHOR_DECISION_LOG_2026-11-15.md) · [Architecture](../../LP_DISTRICT_CARVER_ARCHITECTURE_2026-11-20.md)

The planning ledger contains 105 distinct instances, 111 land contacts and 93,109,908.5 km² of instanced land. The 23 November block proposals retain their review status. Readback reproduced all original JSON fields and every projected CSV cell. The eastern contact uses hinterland in the planning note. The 25 November shoreline-distance rule supersedes the seven-instance lake-country proposal. The source ledger's approximately 6% area discrepancy against the canon-derived figure remains open. [Ledger and limitations](../../obligations/records/LP_INSTANCE_LEDGER_README.md)

## Remaining work

S1 should regenerate the 81-row carry-over list from the 85 live uncarried rows, narrow the island and lake-country locators and resolve the tile-edge row against D-95. The registry metadata still reports its earlier 269 current rows and 97 on LP. Consumers should count the row data. The core-dominance verbatim field joins two genuine author quotes with editorial text. Lines 292 and 334 of the answer record preserve each quote separately. Include both source lines in S1's quotation audit. [Answer record](../../obligations/records/AUTHOR_ANSWERS_2026-11-23.md)

S2 must detect the attempt 26 flank error in saved terrain. A session independent of the stage still owes the v6 audit. The author retains the publication and plan-adoption decisions. This work supplies software and planning evidence. Scientific qualification and terrain acceptance remain open.
