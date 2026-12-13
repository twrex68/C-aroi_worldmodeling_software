# LP production controls and ruling tests, 25 November 2026

PR 104 merged at `f50416349756c17e74cc56140642f144ae29046f` under D-105. The committed S0 suite passed 542 tests with zero skips. The merge tree is identical to the verified PR head. The next local branch, `codex/lp-ruling-validation`, starts at that merge. Its registry and output-verifier revision is `ae80c45c997b1f73eda63039ebec3407e606b3c6`. [PR 104](https://github.com/twrex68/C-aroi_worldmodeling_software/pull/104) · [S0 verification](../ap25/REPORT.md)

## Drainage and water

The 21 LP basin records identify 16 immediate routing legs for 15 basins, one closed basin and five Riftlands exemptions. P1 drains east to lake 4. P4 drains north to Carrand. P2 stays closed. L2 drains through L3 to the closest western shore. L4 has separate southern and western outlets. P7's October endpoint is a proxy for the bay. The ledger and native labels locate the sources and receivers. They leave each intervening valley and the L4 divide unresolved. Both lookup commands now report this gap, including on a query outside every mapped endpoint. [Routing sources and native readback](../../../terrain_registry_review_20261125/ROUTING_SOURCES.md)

The named lake masks match all 1,296,128 cells in an independent retained footprint raster. The verifier checks that the stage field covers the complete registered body, that every stage on that body is equal and that its level is within the ruled 3% of its design elevation. The four targets use the unrounded values from the approved middle family. Supplying a bed, a partial body or a different lake's mask cannot pass this check. [Lake approval](../../profiles/carrand_middle_elevation_approval_v1.json) · [Verifier](../../ruling_tests.py)

## Mountain fronts and the saved pilot

The front test measures both crest-to-toe grades on a registered west/east profile. It can also detect a front operator applied on the opposite side of its mountain. LP-R04 and LP-R05 require the west side, LP-R03 the east. The historical attempt 26 receipts put the LP-E008 operator on its eastern boundary. Its saved crop lacks a cross-range section covering both sides. Placement and physical slope have separate results in the verifier. [Pilot inputs and limitations](../../../terrain_registry_review_20261125/PILOT_INPUTS.md)

The full archive readback has its own declaration for native rows 4048 through 4112 and columns 3734 through 3763. The ordinary gate refused that exact 1,950-cell window on R43-1 and R89-1. Its receipt records both blockers. The archived terrain remains unopened by this verifier pending a scoped read-only exception. [Committed gate receipt](../ar25/committed.obligations.json)

## Registry coverage

The registry has 364 rows, 319 current, including 144 current LP rows. All 270 populated quotations and all 14 supplemental passages match their sources. The LP carry-over inventory includes all 110 uncarried rows. Six rows have executable output tests, covering the front bearings and the four individual lake stages. Eleven current LP rows still lack a machine locator. [Current carry-over](../../../terrain_registry_review_20261125/CARRY_OVER_LP.md) · [Quote checker](../../../terrain_registry_review_20261125/checks/quote_review.py)

The independent interim check confirmed the 21 basin decisions and four water levels. In ten previously unswept files, six of 13 current geographic decisions were missing, with two more partly covered. This purposive sample exceeded the 3% stop threshold. A new two-file trial inventoried every source section before matching its clauses to existing rows. It distinguishes the 40 km crest statistic used for mountain floor height from the 30 km mountain share used to determine where the floor applies. Other repairs include the 1,100 m sea-cliff collapse rule, the native land-area convention, the R35 lake outlet rule, and obsolete polarity, shield, route and lake-level fields. A fresh independent sweep and S2 verification on produced terrain remain open. [Interim check](../../../terrain_registry_review_20261125/INTERIM_SOURCE_AUDIT.md) · [Source-first trial and readback](../../../terrain_registry_review_20261125/SOURCE_FIRST_BATCH.md)

## Verification

The working suite passed 560 tests. The committed revision passed 561 with zero skips. All 64 final test-module hashes match the commit, and all 13 native-raster registry and gate checks passed. Both suite owners stopped with zero active processes after 307.110 seconds in total. The real terrain attempt count remains 26 and the layout count remains 206. [First suite](tests_r1/out/TESTS.json) · [Final suite](tests_r2/out/TESTS.json) · [Committed native-raster checks](COMMITTED_RASTER_CHECKS.log) · [Receipt verifier](verify.py) · [Resource checkpoint](checkpoint/CHECKPOINT.json)

The production dependencies still include S1 source coverage, S2 output checks and the S4 physical drainage skeleton. The full LP plate, attempt 27 and final sea polygons retain their release conditions.
