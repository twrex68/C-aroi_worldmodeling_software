# D-107 regional geology registration

The [author's map and ruling](../../obligations/records/lp_geology_20261127/RULING.md) supersede the prior LP-E021 boundary proposal. Four map layers and their northern overlap now appear in the registry as staged controls. The lookup returns both uplifted sea bed and surrounding high plains in LP-E021, the trapped depressed bed in the Riftlands, and the joint fjord/sea-bed control at Wuran and Osul.

The [location readback](../../obligations/records/lp_geology_20261127/READBACK.json) checks ten independent map positions against the lookup, reconstructs the joint layer, compares the saved proposal to the drawing, and verifies the CSV source and decision fields for every registry row. The two lake-water positions and the unmarked land position return none of the new controls. The two joint land positions each return both underlying classes and the joint control.

The [image registration](../../obligations/records/lp_geology_20261127/registration.json) uses the original LP illustration as its reference. The search expansion of 20 native pixels accommodates registration error and the source pixel size. The lookup boxes are conservative at map boundaries and near shores. Numerical bed levels, relief, drainage and production terrain were outside this map ruling.

The [first suite run](tests_r1/out/TESTS.json) found a missing historical source snapshot for the 26 November geometry probe. The original worker was recovered byte for byte against the SHA-256 already present in that round's control record. Its previous failure and successful retry are preserved. The focused provenance test passed with the recovered snapshot.

The full rerun passed **565 tests with zero skips**. All **13 native gate checks** also passed. [Full suite rerun](tests_r2/out/TESTS.json) · [Native gate checks](RASTER_CHECKS.txt) · [119 LP obligations awaiting production verification](../../obligations/records/lp_geology_20261127/CARRY_OVER_LP.json)
