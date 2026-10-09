# Author rulings R80 (2026-09-23): Riftlands hydrology

**R80-1 (ADQ-50): Riftlands drainage.** The author, verbatim:

> *"the majority of the rivers and streams coming out of the surrounding mountains should route around the riftlands
> due to the rim around it, a few penetrate in stunning falls near areas where the rim is lower/eroded, these are also
> the usual locations where there are passes allowing descent and ascent into and out of the riftlands without climbing
> gear needed, within the riftlands their should be two aquifer systems, and underground river/lake systems each
> penetrated by one of the sil crater canyons."*

**R80-2 (ADQ-51): the aquifer windows.**
- **Primary windows:** Sil Eterna and Sil Noxa (answer: "Eterna + Noxa").
- **Secondary windows:** Sil Inferma and Sil Arctinis open into the same two systems (answer: "Secondary windows").
- **Pairing, by position:**
  - **west system:** Noxa + Inferma;
  - **centre-east system:** Eterna + Arctinis.

  The pairing is one parameter; the author may re-pair.

**Implementation** (`c1_l8_route_sheet_v12.py`, LP only):
- The rim is a DIVIDE. A 2-px wall just outside the rift interior is removed from both floods, so outside water routes
  AROUND the Riftlands.
- The rim's authored pass corridors (classes 7/9) touching the interior are the only openings, the FALLS. Their local
  catchments fall onto the floor. These are also the passes in and out without climbing gear.
- The interior drains only to the four crater windows, split between the two systems. Window terminals are aquifer
  export, reported per system, not salt basins.
- R15-6's earlier "pools into marsh or salt flats" is superseded for the Riftlands floor. Every floor pixel drains to an
  aquifer window.

**R80-3 (ADQ-52): falls sites and size.** No authored pass touches the rim, so candidates were computed from the low
rim saddles (`l8_rift_falls_candidates_20260923_v1`, numbered plate).
- **Sites chosen by the author:** 1 (WSW, crest 358 m), 2 (W, 542 m) and the eastern pair 4/5, taken at site 4
  (E, 619 m).
- **Size:** "Capture a river".
- **Implementation:** driver v15.
  - Each falls captures a distinct nearby river at a point ≥ 20 m above its saddle.
  - A least-cost course is burned in the routing copy, and the capture is binding.
- **Result:**
  - E 2,598 m³/s (~995 m drop);
  - W 394 m³/s (~918 m);
  - WSW 117 m³/s (~734 m).
- These three saddles are also the Riftlands' descent passes (no climbing gear).
