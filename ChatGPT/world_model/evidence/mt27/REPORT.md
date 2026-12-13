# Software verification for the marked rivers and their catchments

The full terrain software suite passed **611 tests** with zero failures, errors or skips after the district builder gained terrain-derived tributaries. All 74 recorded test-source identities match the local checkout of implementation commit `3f1d25e64`. The added coverage includes branch joins, first contact with a main river, accumulation of dry land area on the native sphere, separate coastal outlets and invalid initiation thresholds. [Full suite](tests_r2/out/TESTS.json) · [Native catchments and district entry-point readback](../tf27/REPORT.md)

Before the tributary change, the full suite passed 607 tests with zero failures, errors or skips. All 73 recorded test-source identities matched the tests used for the divergent valleys and the terrain-aware LP meanders. Both suites passed their dependency checks. [Earlier suite](tests_r1/out/TESTS.json) · [Divergent terrain and fine river course](../mr27/REPORT.md)
