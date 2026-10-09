# Author rulings R95, R96, R97 (2026-09-25, S12): lone-cluster uplands, cliff shares, super rivers

Recorded by the integrator (S12, Opus). Chain: … R93 → R94 → **R95 → R96 → R97**.

## The author, verbatim

Extending R94 to every fjord coast:
> *"follow a similar pattern to other fjord indicated coasts and areas, a higher uplifted center, sloping away to the
> east and west (or north and south as the coast indicates) and then carving the relevant relief and detail into
> that."*
> *"this includes kethara, parts of sironia, kal torith, and maris, and the south of ulthwain/arisca"*

On lone clusters:
> *"use a similar techinque to create the right level of organic flowing detail between clusters of lone mountains,
> either between them, or with the near range. uplift a plain and then carve dramatic features in it (but less then the
> true mountains or fjords) with the lone mountains being the outlying high points"*

On cliffs:
> *"with islands up the cliff factor on coasts to 20%, for karis guran and kethara, give them 10% cliffs"*
> *"for kal ushar, give it 15%"*

On super rivers:
> *"create at least 1 super river on ela tarëm, 2 on karas guran, and 1 on LP"*

## R94 extended — every fjord-indicated coast and area

The R94 pattern applies to each fjord region: a higher uplifted centre, sloping away along the coast's own axis, then
the relief carved in.

**The regions:**
- LP's northern fjordland;
- **Kethara's** northern fjord zone (R90-3);
- **parts of Sironia**;
- **Kal Torith**;
- **Maris**;
- **the south of Arisca-Ulthwain**.

**The axis** is the long axis of the region's land, measured by `c1_fjord_regions_v1`: east-west, or north-south
"as the coast indicates".

**The heights** follow R94's profile by default (average 2,000 m with heights of 2,500 m at the centre, 1,500 m /
2,000 m a third of the way out, 700 m / 1,000 m at the ends). A different amplitude for a smaller coast is the
author's word.

*(impl)* The district loader already marks fjord coast (D15) on LP, Kethara, Kal Torith, Arisca-Ulthwain (its south,
block rows 37–47) and Maris (5 blocks). Sironia carries no D15 blocks. So "parts of Sironia", and any Maris coast
beyond its 5 blocks, will be proposed on a regions plate from the drawn fjord indentation of the coast, for the
author's confirmation before the rollout.

## R95 — Lone-cluster uplands

Between clusters of lone mountains, and between lones and a nearby range, the plain is uplifted into an organic,
flowing upland. Dramatic features are carved into it, **less than the true mountains or the fjord uplands**, and the
lone mountains stay the outlying high points.

*(impl, Stage C v9 / driver v10; every number is a candidate judged on the plates)*
- **Where:** a smooth membership field grown from the lone stamps (and from range stamps within reach of a lone), cut
  at a threshold. Only groups of at least two lones, or a lone within reach of a range, qualify. The fjord regions
  are excluded (R94 governs them) and so are the R91 range margins.
- **Heights:** the upland's mean is 25% of the way from the plain base to the nearby lone summits, and its high points
  45% of the way. The lones rise above it and keep their record summits, one summit each.
- **Carving:** foothill-class channel spacing and a seeded, organic uplift, so dissection is dramatic but below
  mountain scale.

## R96 — Coastal cliff shares

These replace R23-3's share where named; the 100–300 m drops of R23-3 are unchanged.

| coast | cliff share of the coastline |
|---|---|
| **island coasts, on every sheet** | **20%** |
| Karas Guran | **10%** |
| Kethara | **10%** |
| Kal Ushar | **15%** |
| every other coast (LP, Ela Tarëm, …) | R23-3's 3–5% (unchanged) |

*(impl)* A cliff pass in Stage F:
- It adds cliff arcs, as seeded coastal segments, to reach each coast's share.
- Behind each arc the land is raised to the drop (100–300 m, seeded) with a sharp step at the coast. Only land is
  raised; the shoreline does not move.
- The existing R23-3 arcs stay bit-exact.
- For this round that means LP's and Ela Tarëm's islands.

## R97 — Super rivers

At least **1 on Ela Tarëm, 2 on Karas Guran and 1 on LP**.

*(impl, Stage F)* The super river of a sheet is its dominant L8 river by mouth discharge. For reference, L8 p2d gives:
- LP: 149,846 m³/s (a lake-fed outlet);
- Ela Tarëm: 66,278 m³/s.

It gets super-river geomorphology:
- a great trunk valley whose floodplain widens downstream (about 4·√(Q/1,000) km, capped at 60 km), set 15–90 m below
  the surrounding ground with steep bluffs;
- a smooth, monotone long profile to the sea;
- a large meandering channel with oxbows, plus anabranches in the lower course;
- a large delta at the mouth.

The main stem, its length, its discharge and the alternatives (the next candidates) go on a plate for the author's
correction.

## R98 — Variety on islands and plains

> *"for islands make sure to add variety in height and terrain even where mountains dont exist, only a few islands
> should be 'flat' and even they should have detail. same with plains"*

*(impl; every number is a candidate judged on the plates)*

**Islands** — every land body under 150,000 km² apart from the main continent — become upland regions (Stage C v9 /
driver v10):
- Each island draws a seeded character:

  | character | share | peak height |
  |---|---|---|
  | flat | about 10% | 20–60 m, still textured |
  | rolling | about 35% | 100–400 m |
  | hilly upland | about 35% | 300–900 m |
  | rugged | about 20% | 700–2,000 m |

- The peak is capped at 55·√(area km²) m, so a small island cannot carry a huge mountain.
- Drawn stamps on an island stay its high points.
- The uplift follows the distance from the coast, with seeded noise and a ridge along the island's long axis. It is
  carved by the landscape model and then fitted to the drawn peak.

**Plains** get a structured height-variety field (Stage F v3), applied before dissection so the carving works into it:
- rolling highs and lows at 60–300 km, with occasional escarpment steps (cuesta-like);
- amplitude by district: dry plains and piedmonts the most, humid plains and shield-lake uplands moderate, lake
  lowlands and intermontane floors low, river-mouth lowlands least ("only a few flat");
- it fades to the record height at coasts and at mountain feet, so shorelines and range bases are unchanged.

The variety field is outside the 25 m mean conservation of ADQ-70. It is a deliberate height change, like R94's
uplands; climate pass 3 reads it.

## R99 — Canyon systems in Ela Tarëm's northern plains

> *"carve two random canyon systems, one medium, one large in the northern plains of ela tarëm,"*

*(impl, Stage F v3; seeded random placement; judged on the plates)*

Two canyon systems are placed at random (seeded) on plain ground in Ela Tarëm's northern third, where there is room
(no mountains or water across most of the site).

**The plateau.** A canyon needs a plateau to cut into; the Grand Canyon is about 1.6 km deep in a roughly 2 km plateau.
So each site is raised into a plateau with an organic outline and rim escarpments:

| system | plateau | trunk canyon | plateau radius |
|---|---|---|---|
| large (Grand Canyon order) | about 1,800 m | down to about 1.5 km deep, 300–450 km long, up to about 25 km rim to rim | about 170 km |
| medium | about 1,000 m | about 0.8 km deep, 120–200 km long | about 80 km |

**The canyons.**
- A meandering trunk canyon crosses the plateau to its outer edge, where the trunk river continues onto the lower
  plains.
- Dendritic side canyons of falling depth hang to the trunk.
- The walls are stepped (cliff, bench, cliff), as in horizontally layered rock, and mesas and buttes stand near the rims.

The plateau raise is a deliberate height change: it is outside the 25 m mean conservation and is read by climate
pass 3.
