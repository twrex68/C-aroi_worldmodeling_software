# Native river and shore controls for LP-E025 block 24/74

The accepted level-plain footprint joins the second sea outlet of the northeastern split-outlet lake. The fixed marine water surface is 0 m above planetary mean sea level. The outlet reaches it at native row 2336, column 7136. Each contact record identifies a plain cell, the cell sharing its face, and the geographic centres of both. This gives the terrain builder native positions for the shore or river handoff. A shared face alone does not establish which way an individual plain cell drains. The exact 50 m shoreline position, adjoining land heights and final hydraulic grade still need construction. [Contact records](contact_r1/out/CONTACTS.json)

| Direct contact | In the 96 × 96 block | In the nested 33 × 33 crop | Vertical control |
|---|---:|---:|---|
| Ocean connected by shared faces to the known mouth | 204 faces, 140 water cells | 57 faces, 43 water cells | Marine water surface at 0 m |
| Documented split-outlet river branch | 126 faces, 45 river stations | 63 faces, 17 river stations | Chainage, trial water-surface height and trial bed from both retained profiles |
| Other mapped channel water | 86 faces, 55 water cells | 11 faces, 7 water cells | Position available, water-surface height unresolved |

The 416 contacts touch 255 eligible plain cells. The 131 contacts in the smaller crop reproduced the corresponding records from the full block exactly. At river stations touching eligible land, the water surface ranges from 0.0525 to 3.7340 m in the 35 m trial, and from 0.1575 to 11.2021 m in the 105 m trial. The trials share the marked river and its 0 m terminal water stage. The lake elevation depends on the rebuilt surrounding plain under R12-2. The trial beds do not establish surveyed bathymetry at the mouth.

Previous valley construction supplies trial land heights on 921 of the 4,507 eligible plain cells. The other 3,586 have no land height from that source. No version of those trial land elevations has been accepted as the final plain. This round produced the geometry and vertical-control handoff without generating elevations. [Measurements and source identities](contact_r1/out/CHECK.json) · [Earlier split-outlet valley trials](../mr27/REPORT.md)

The lookup at native (2336,7136) found 25 current controls, including D-112's required river and descending outlet grades, D-115's accepted placement, and the R12-2 lake-stage relationship. Eleven LP rows have no locator, and several other basin routes have unresolved corridor extents. The gate covers the reviewed block plus its one-cell contact margin. [Local obligations receipt](contact_r1_owner.obligations.json)
