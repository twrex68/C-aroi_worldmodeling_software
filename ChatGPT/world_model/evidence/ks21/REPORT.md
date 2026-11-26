# Corprey local shoreline control

**21 November 2026, D-73.** A fixture-only control connects the Corprey outlet to Kunis at the existing C2 water transition on both chart sizes. The off/on comparison changes the sea name on 456 already-wet samples per chart. The route, water stage and bed remain exact. [Independent readback](verify_r1/out/VERIFY.json)

## Origin of the gap

The C2 route enters ocean cell (6615, 5911) diagonally. Its fixture contact is the shared corner with dry cell (6614, 5912). The source map represents Kunis as a connected fill of water-colored pixels constrained by the island shores and the author's sea cuts. At Corprey its registration uses unit scale and a crop translation of (0, 573) pixels. Both stations are outside the recorded cut bounding boxes. Adjacent source-image pixels (2049, 1908) and (2048, 1908) have RGB values (96, 169, 191) and (91, 168, 214). Only the second belongs to the registered fill. [Registered source and fill method](<../../../../Review/overlays and ai output/LP_suitability_review_20261018/P1e_kunis_boundary_registration.json>) · [Hashed inputs and sampled colors](control_r1/out/CONTROL_TILES.json)

The native corner maps to fractional world column 2049.104536 and the native receiver center to 2048.964497. At this latitude each column spans 8,062.11 m. The corner is 842.79 m east of their shared edge at column 2049. Traveling along the diagonal C2 step reaches the edge after 1,188.75 m and the receiver center after 1,592.48 m. The entire gap falls inside a single C2 ocean cell. This reproduces the offset from the registered pixel geometry without moving either chart. The two coarse inputs do not locate a physical shoreline at 50 m resolution. [Measured geometry](verify_r1/out/VERIFY.json) · [Original crossing intervals](../nj21/verify_r2/out/REGISTRATION.json)

## Local test

Without the control, a sample receives the Kunis label only where the registered fill overlaps native ocean. With it, wet samples in the terminal C2 cell may also inherit Kunis from a four-neighbor connection to that overlap inside the same source cell. This choice restricts the intervention to one named receiver. The registered fill remains available as a separate field on each saved fixture. [Fixture code](control.py) · [Output identities](control_r1/out/CONTROL_TILES.json)

| Fixture | Native ocean samples | Mapped wet seeds in receiver | Additional Kunis labels | Fixed marine stage |
|---|---:|---:|---:|---:|
| 6 km | 4,412 | 1,576 | 456 | 0 m exact |
| 12 km | 22,168 | 1,592 | 456 | 0 m exact |

All new labels lie in the same native ocean receiver. The 50 m and 100 m bed stations acquire the Kunis label with the control on. The original 11 fields are byte-identical in each saved tile and the controlled masks match throughout their common area. The original six-step, 17.256 km descent reproduces from Corprey at 215.018 m through the last dry donor at 20.178 m to the 0 m receiver. The full 116 m bed section retains its previous support and elevations. [Route and field checks](verify_r1/out/VERIFY.json)

The local label is a tested way to associate the outlet with its sea for a pilot. Selecting the actual shore geometry and extending observed bed support to the shelf remain open. Attempt 27 and the final sea polygons stay held. Two owned short tests used 4.049675 seconds. [Round close](checkpoint/CHECKPOINT.json)
