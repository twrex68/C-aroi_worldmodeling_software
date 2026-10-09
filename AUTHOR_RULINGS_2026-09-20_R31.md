# Author ruling R31 — district correction round 1 + subdivision/variety directive

**Given 2026-09-20** (reply-by-ID on the v1 district plates).
Chain: ... R29 -> R30 -> R31.

- **Instance corrections (canon):** LP D35 = glacial lake region; Alturasia
  D24 = glacial lake region and Alturasia D05 = rounded dissected uplands;
  Kethara's northern fringe coastal areas are FJORD country (a coastal band
  from near v1 D34 through D36, D12 and D29/D30) with Kethara D30 = glacial
  lake country inside the fjordland; Karas Guran D24 = a HIGHLAND LAKE SYSTEM
  enclosed by the ranges of KG D05/D04, draining down to KG D17; Kal Torith
  gets a LIGHT fjord coast on the mainland between v1 D08 and D06; Arisca
  Ulthwain D01 is entirely alpine/branching massif, and AU's center lower part
  is RIFT HIGHLANDS + ELONGATED LAKE CORRIDOR (D07) transitioning into the
  plateau/escarpment country. Recorded verbatim in
  `rf1/district_author_corrections_v1.json`.
- **R31-2 — Mountain variety directive.** Not every mountain district is
  D01: vary by location and the established rough tectonics (L2: dominantly
  collisional; the two Kethara north-coast volcanic arcs; the rift corridors;
  hotspot placement reserved). Collision fronts, marginal cordilleras,
  trellis candidates and arc-flavored belts are distinct.
- **R31-3 — Subdivision directive.** The landmasses exceed 2× Earth's land
  surface; v1 over-merged. Divide districts further and vary them.
- **R31-4 — Transitional elements.** On districts standing as approved, add
  logically appropriate transitional districts (piedmont/apron, intermontane
  floors, river-mouth/lake-margin lowlands, coastal strips) consistent with
  the art, prior geography confirmations and the v13 topography.
- **R31-5 — Standing interpretation:** the author NOT correcting an instance
  counts as largely approving it for now. Clarification questions are
  welcome where the derivation is genuinely unsure.

**Addendum 4 (author, same day — round 5, LP interior range + basin-and-range
relocation):** the long interior range (v5 E062) is NOT basin-and-range — it is
MOUNTAINS, **made of three different ranges** (split into three segments with
varying candidate types, correct-by-ID). **The basin-and-range area sits to the
WEST of that range, EAST of v5 E048, and SOUTH of v5 E051.** The round-3 D06
override on the v3-57 footprint is superseded (flagged in the corrections
JSON). Applied in districts v6.

**Addendum 3 (author, same day — round 4, LP northern fjordland):** LP E032 is
fjordland, as is the northern fringe of E020 connecting E049 to E053 —
**essentially the ENTIRE northern coast of the LP continent is fjordland**:
~300–500 miles inland on the west and east sides, up to ~900 miles in the
center near the two northern great lakes of the Carrand system. Encoded as a
per-column depth band (3 blocks at the flanks → 7 at the center, centered on
the northern Carrand lakes) in the corrections JSON; lake districts inside the
band keep their class with fjordland context. Applied in districts v5.

**Addendum 2 (author, same day — round 3):** the AU E001/E003 interaction is
**COLLISION FRONT geometry with E003 as the HIGH PLAIN HINTERLAND** (superseding
the round-2 riftlands reading of the triangle); **the rift-district designation moves to Karas Guran E020** (v3 IDs) = D07
("Make E20 of Karas Guran Riftlands instead" — read as the D07 rift-district
class; LP's canonical Riftlands corruption basin, R16-2, is a separate
protected feature and is untouched). Basin-and-range (D06) locations
named: LP between E058 and E059 (= the E057 footprint, whose label was unclear
on the plate), most of NW Kal Ushar (E002 + northern E011), and SW Kethara's
coast (E017). **Glacial default: ~50% of cold-latitude lake area reads as
glacial** (stable-seeded selection; author-designated instances count first).
Applied in districts v4.

**Addendum (author, same day — the AU riftlands location, MARKED):** on
`Review/overlays and ai output/arisca_ulthwain_districts_v2_plate, riftlands
locatation marked.png` the author drew the riftlands as a red triangle and
stated the geometry: **AU's central system is a Y-SHAPED MOUNTAIN SYSTEM** —
one range curving NW→SE, with a branch starting a third of the way down
running SW (an inverted Y; see `Arisca and ulthwain flat hill extent - ranges
circled.png`) — **with a TRIANGULAR RIFT SYSTEM inside the arms of the Y.**
The marked triangle is encoded exactly in
`rf1/district_author_corrections_v1.json` (`triangle_rc`, v2-plate block
coords) and realized in districts v3 (AU E003 = D07). The earlier
lake-proximity D07 placement (v2 E004/E003) was wrong and is reverted.
