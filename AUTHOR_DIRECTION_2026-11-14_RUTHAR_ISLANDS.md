# Author direction (2026-11-14): Ruthar Island and its islets join Lishan & Palantine

Recorded during the wiki review of the Mercantile States of Fellorin (wiki ruling MF-11). No R-number assigned here, to avoid colliding with the terrain workstream's numbering; renumber if the ledger needs one.

## The author, verbatim

> Ruthar is marked in the attached map, I've added new islands, add them to the relevant gazetteer. they will need to become part of the terrain build. Ruthar has two natural harbors with barrier islands.

Map: `maps/Lishan_and_Palantine_Ruthar_and_new_islands_2026-11-14.jpg` (8000 x 7394; Ruthar circled in red). The author's earlier sketch of the same map style, from the same day, is `wiki articles/_reference/lishan-palantine-sketch-map-2026-11-14.png`.

## What was added

A land-mask comparison of the two sketches (registered at 0.987 agreement; earlier sketch = 0.76 x the new map at 2000 px width, offset -4, -36) finds new land **only** in the Ruthar group, off Lishan's west coast. The earlier sketch covers only the northern ~75% of the new map (down to y ≈ 5590 of 7394 at full resolution), so islands added in the southern quarter could not be detected this way; none have been reported.

| Gazetteer ID | Name | Rough size (sq mi) | Bounding box in the 8000 px map (x0, y0, x1, y1) | Approx. position (sketch frame) |
|---|---|---:|---|---|
| LP-ISL-166 | Ruthar Island | 68,000 | 776, 2072, 1096, 2360 | ~34°N, ~10.5°E |
| LP-ISL-167 | (unnamed) | 8,600 | 828, 1904, 932, 2012 | ~36°N, ~10°E |
| LP-ISL-168 | (unnamed) | 5,500 | 1176, 2232, 1256, 2308 | ~33.5°N, ~14°E |
| LP-ISL-169 | (unnamed) | 2,100 | 868, 2348, 908, 2404 | ~32.5°N, ~10°E |
| LP-ISL-170 | (unnamed) | 1,000 | 864, 2316, 916, 2340 | ~33°N, ~10°E |

All five are in chain **CH-158 "Ruthar"** in `AUTHOR_ISLAND_GAZETTEER_v2.csv`. Ruthar's two natural harbors with barrier islands are an author requirement for the coast; the barrier islands themselves may be finer than the sketch draws.

**Sizes are rough.** Pixel counts at 2000 px width, weighted by cos(latitude) with latitude taken linearly from the north coast (~52°N) to the southern tip (~9.5°S) per the L7 Köppen frame, and calibrated so the drawn mainland (with its lakes) equals the canon 35.073 M sq mi. Expect perhaps ±25%; the terrain build should measure them properly. The narrowest water between Ruthar and the mainland measures roughly 150 miles on this sketch (the old wiki text gave the Ruthan Strait as "about 200 miles"; the build decides).

## Needed in the terrain build

- Add the Ruthar group to the Lishan & Palantine land mask, island inventory and island contract like any other authored island.
- Give Ruthar its two natural harbors sheltered by barrier islands.
- Climate note from the wiki (not a terrain requirement): Ruthar is described as unusually mild year round by a local pattern of current and wind; the sphere city Kal Ruthar stands on it, with Jora's Landing on its northern shore.

## Gazetteer repair made at the same time

The device copy of `AUTHOR_ISLAND_GAZETTEER_v2.csv` (saved 2026-11-04) had its ID column detached from the rows: after a sort by size, only 2 of 462 rows kept their correct ID (for example Vanter Island carried ALTURASIA-ISL-013 instead of LP-ISL-001), and 27 rows had double-encoded text ("Ela TarÃ«m", "Usharâ€™s Horns"). Every other cell was unchanged. The 2026-10-30 copy still had correct IDs, so each row was matched back to it by content and given its original ID and spelling. The size-sorted row order from 2026-11-04 is kept. The five Ruthar rows are appended at the end.

## Also named the same day: two Carrand lake islands

From the wiki review of Isendir (wiki rulings IS-10, IS-10a), the author named **the two large islands of the south-eastern Carrand Sea**: **Ostrandhof** and **Saarenmond**. Each is a duchy of Isendir. These are two of the four Carrand lake islands whose names were owed (Compendium "names still owed"; AUTHOR_DECISION_QUEUE). Which gazetteer or plate IDs they correspond to has not been checked here: the two larger islands in the south-east of the Carrand.
