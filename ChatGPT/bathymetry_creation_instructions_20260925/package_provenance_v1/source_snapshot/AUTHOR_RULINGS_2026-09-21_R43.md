# Author rulings — 2026-09-21 (R43)

Recorded by the integrator (S9). Authority: the author's session statement of
2026-09-21, answering the stage-A reconciliation dossier
(`CEAROI_STAGE_A_RECONCILIATION_2026-09-21.md`, ADQ-20…ADQ-26).

Author verbatim:

> *"Conflicts: B1 identify where the growth came from (AKA x continent was
> bigger then assumed, new islands, islands are bigger then originally
> estimated, or artifact)
> B2 3,834 m / band 3,760–3,870m is correct for ocean depth average, update
> canon
> B3 12000m max trench is correct, update canon
> C1 will be re-created/measured with new sea and climate runs where its
> needed
> A1. CB-01 A and C, this is an old ocean closing with collision suture and
> underthrusting"*

Plus, preceding it: *"print zoomed gazetteers of the islands that need
identification by chain, name and geology. make it expanded so it shows
surrounding islands or the nearest continent."*

---

## R43-1 — CB-01 AUTHORED: readings (a) AND (c) together

**The Lishan–Palantine boundary is an OLD OCEAN CLOSING: a collision suture
with continental underthrusting.**

- `canon_final/02`'s **B1 Lishan–Palantine Suture** stands, and stays
  **non-volcanic** — the volcanism rule (*volcanoes on subduction chains
  B3/B5/B7/B10, NOT sutures B1/B2/B6*) is **not** broken.
- R35-4's *"lishan continent subducting west under palantine"* is the
  **continental underthrusting** inside that suture (the Himalaya analogue),
  which is what districts v8 / contracts v4 already implement as **D02
  collision front**. **No rebuild.**
- Reading (c) joins it: an ocean **closed here**, so the margin carries
  **relict** structure — a **dead trench scar** and a **dead arc**,
  non-volcanic today, with the **Carrand Sea as the trapped basin**
  `canon_final/02` already describes.

**(impl)** For bathymetry stage B: the LP margin gets a **relict trench
scar** — a subdued, sediment-buried lineament, NOT one of the three
canonical deeps, and **not** an active volcanic arc. All three deep trench
targets stay free for genuine ocean–continent margins (see ADQ-21, open).
The dead-arc expression is bed morphology only.

## R43-2 — B2 AUTHORED: ocean mean depth = 3,834 m (band 3,760–3,870)

The build-brief figure is correct. `canon_final/02`'s **−11,649 ft
(−3,550.6 m) is SUPERSEDED**. Canon updated in place (this ruling is the
author's confirmation required by that file's lock notice).

3,834 m = **−12,579 ft**.

## R43-3 — B3 AUTHORED: deepest trench = −12,000 m

The build-brief figure is correct; the three targets **−12,000 / −11,800 /
−11,500 m** stand. `canon_final/02`'s **−31,190 ft (−9,506.7 m) is
SUPERSEDED** — it would have put Cëaroi's deepest trench *shallower* than
Earth's, against the brief's 5–10%-deeper intent. Canon updated in place.

−12,000 m = **−39,370 ft**.

**Still open:** *where* the three trenches go. R43-1 removes the LP margin
from contention; the siting depends on ADQ-21 (which arcs survive), which
remains unanswered.

## R43-4 — C1 DEFERRED: PASS-NORTH re-measured later

> *"C1 will be re-created/measured with new sea and climate runs where its
> needed"*

The Northern Sill / Sea Wall dimensions in `canon_final/03` (ring ridges at
56°N and 75°N, crest ~2,000 ft, ~1,400 ft mouth, 10.7 Sv per sea / 32 Sv /
1.3 PW) are **not** adopted as bed geometry now, and the crest-datum
ambiguity (depth below surface vs height above seabed) is **not** resolved
now. Both are **re-created/measured during the sea and climate runs**, where
the overflow constraint can be used to pin them. **ADQ-26 is deferred, not
closed**; the L2 registry's PASS-NORTH entry stays open with this note.

## R43-5 — B1 ANSWERED (the integrator's measurement, this session)

The author asked which of four causes produced the +10.7% land gap. Measured
in `rf1/land_attribution_20260921_v1.json`
(`c1_land_attribution_v1.py`) — **it is mostly ARTIFACT, over a real
redistribution that nearly cancels:**

| | M sq mi | vs canon |
|---|---:|---:|
| Stitch as built (the headline number) | 168.95 | +10.7% |
| **Area-preserving (what the sheets actually contain)** | **154.27** | **+1.1%** |
| canon_final/02 | 152.66 | — |

- **Coastline dilation = 13.48 M sq mi = 89.3% of the gap.**
  `c1_world_stitch_v1.py` marks a world cell land when **any** native pixel
  under it is land (`if not lm.any(): continue`), inflating every coastal
  cell to a full ~64 km cell. Correct for the elevation value (a land-only
  mean); wrong for area.
- **Islands are NOT the source** — 8.46 M sq mi measured against canon's
  ~9.0 M "island arcs/isles" balance. Neither "new islands" nor "islands
  bigger than estimated" is the cause.
- **Real residual +1.6 M sq mi (+1.1%)** — inside R23's ±3% rounded-number
  variance.
- **But the DISTRIBUTION has moved a long way**, in two offsetting halves:
  the ten mapped continents are **+16.0%** over their canon figures
  (149.94 vs 129.3) while **Polnaria is −68%** (4.67 vs 14.4). See
  ADQ-27/ADQ-28 — these are new questions, not closed by this ruling.

**Consequence for B2:** with the artifact removed the ocean area is only
**−0.42%** off canon's (988.3 vs 992.4 M km²), so the 3,834 m mean needs no
re-centring — the earlier −4.25% figure was the artifact talking.

**(impl)** No correction is applied to the stitch by this ruling. The
dilation is recorded as a **known defect of `world_stitch_20260921_v1` on
its manifest row** (not the exception ledger, which governs exceptional
geography, not build defects). The stitch stays author-approved for
geography and appearance (R40); only its AREA accounting is affected, and
no downstream product has yet consumed a land-area figure from it. Whether
to re-stitch on a majority/fractional land rule is **ADQ-29**.

## R43-6 — Island identification round 2 DELIVERED

28 zoom plates published (`Review/overlays and ai output/
islands_id_{sheet}_{nn}_v2.png`; also `rf1/island_idplates_20260921_v2/`),
covering all **416 unnamed islands / 60 groupless / 451 without geology**.
Each plate is a native-resolution regional crop grown to reach the mainland
coast where one is near (and stating bearing + distance to it where not),
with round-1 names shown in grey as context. Fill-in tables (blank
chain/group · name · geology per ID) appended to
`AUTHOR_GAZETTEER_TABLES.md`. Later rounds append, as round 1 did.

---

**Still open after R43:** ADQ-21 (arc set), ADQ-22 (hotspot count, Farhold
track direction, the LP-ISL-097 CSV slip), ADQ-24 (the two unledgered
islands), ADQ-25 (Titha layout), ADQ-26 (deferred by R43-4), and the new
ADQ-27/28/29 raised by R43-5.
