# The circumpolar arc — approximation for you to draw over

**Status:** proposal, not canon. Nothing downstream has been rebuilt on it yet.
**Purpose:** brake the circumpolar current from 417 Sv to Earth-like speeds without shrinking
the south polar continent and without a tuned fudge factor.

---

## 1. Why it goes exactly here (this is not invented geography)

Layer 2 already has everything needed and simply never built it.

- **B5, the Austral Trench**, is a **north-dipping subduction zone** running lon 6°–84°E.
  Its axis crosses the pinch at **lat −52.6° at lon 38°**.
- B5's volcanic arc is expressed **only at lon 18–25°E** (the Austral Coastal Range,
  12,800 ft). **East of lon 25° the trench is bare** — 45° of active subduction with no arc
  on it. That is a documented hole, not a decision.
- The channel floor at **lon 20–60°E is 6,000–11,000 ft shallower** than anywhere else in the
  southern band (median −9,300 ft vs −16,000 to −21,000 ft). It is by a wide margin the
  shallowest sector of the whole circumpolar channel. An edifice here starts from −8,000 ft,
  not −21,000 ft.
- There is already an **unclaimed rise at lat −53 to −54, lon 38, sitting at −8,000 ft**,
  almost exactly midway between the two coasts.
- The **Channel Island Ridge** (L5, suture-type, 5,000–8,000 ft, your South Georgia) already
  stands at lon 39.3–41.8, lat −58.1 to −63.8 on the polar cape's north tip.

**The mechanism:** the B5 trench has rolled back southward — the Scotia mechanism. The arc
detaches from the Santhoman margin, a **back-arc basin** opens behind it (which is why that
sector of floor is anomalously shallow), and an **intra-oceanic island arc** stands in the
channel **bowing convex south**, toward the subducting Austral plate. Its eastern limb has run
into the polar cape, and the collision is the Channel Island Ridge — which is why L5 typed that
ridge `suture` rather than `arc`.

Everything above is either recorded in the documents or is the standard consequence of them.
The only new claim is the rollback.

---

## 2. The geometry

### Main bow — 3,151 mi, west root to east root

| lon E | lat | note |
|---|---|---|
| 21.0 | −47.6 | west root, on the Santhoman shelf where the Austral Coastal Range dies |
| 25.0 | −50.2 | |
| 29.0 | −52.4 | |
| 33.0 | −53.9 | **west gate begins** |
| 37.0 | −54.7 | |
| 41.0 | −54.9 | **apex of the bow; spur junction** |
| 45.0 | −54.6 | |
| 49.0 | −53.6 | **east gate ends** |
| 52.5 | −51.9 | |
| 55.0 | −49.8 | |
| 56.5 | −47.2 | east root, back onto the Santhoman shelf |

### Southern spur — 380 mi, apex to the polar cape

| lon E | lat |
|---|---|
| 41.0 | −54.9 |
| 40.2 | −56.3 |
| 39.6 | −57.4 |
| 39.3 | −58.1 (Channel Island Ridge northern tip) |

### The ridge itself

- **Crest depth −450 ft** (~140 m) along the axis — a shoal, breaking white in any sea.
- **Crest half-width 50 mi**, flanks falling off over ~120 mi to the surrounding floor.
- Consistent with L5's arc-type belt geometry: steep seaward (south) face, long gentle
  backslope north into the back-arc basin.

### Islands — 11, each ~140 mi across, peaks to ~2,400 ft

| # | lon E | lat | note |
|---|---|---|---|
| 1 | 21.5 | −48.0 | root island, almost joined to the Santhoman shelf |
| 2 | 25.5 | −50.6 | |
| 3 | 29.5 | −52.7 | last island before the west gate |
| 4 | 37.0 | −54.7 | **keystone — draw this one largest** |
| 5 | 41.0 | −54.9 | apex, where the spur leaves |
| 6 | 45.0 | −54.6 | |
| 7 | 51.0 | −52.9 | first island east of the east gate |
| 8 | 54.0 | −50.9 | |
| 9 | 56.0 | −48.2 | east root |
| 10 | 40.2 | −56.3 | on the spur |
| 11 | 39.5 | −57.6 | on the spur, effectively an outlier of the Channel Island Ridge |

Volcanic arc islands are steep, small and clustered — think South Sandwich, not Hawaii. Several
should be active cones; two or three should be recent calderas, part-drowned.

### The two gates (deep passages)

| gate | lon span | width | sill depth | character |
|---|---|---|---|---|
| **West Gate** | 33.0–35.5°E | ~180 mi | ~2,700 m | the deep one, the main shipping passage |
| **East Gate** | 47.5–49.5°E | ~140 mi | ~2,000 m | shallower, rougher, current runs harder |

These are the only two ways through. Everything else is a shoal or an island.

---

## 3. Drawing it on the polar sheet

Most of the arc sits **poleward of the belt sheet's −51.43° edge**, so it belongs on the south
polar sheet, with the two roots crossing onto the belt sheet. South polar projection at 16,384 px
(rim 38.57° colatitude, ROT 315°):

| feature | lon | lat | x | y |
|---|---|---|---|---|
| axis | 29.0 | −52.4 | 15868 | 5990 |
| axis | 33.0 | −53.9 | 15691 | 6597 |
| axis (keystone) | 37.0 | −54.7 | 15616 | 7148 |
| axis (apex) | 41.0 | −54.9 | 15628 | 7671 |
| axis | 45.0 | −54.6 | 15710 | 8191 |
| axis | 49.0 | −53.6 | 15903 | 8731 |
| axis | 52.5 | −51.9 | 16214 | 9248 |
| spur | 40.2 | −56.3 | 15324 | 7593 |
| spur | 39.6 | −57.4 | 15084 | 7540 |
| spur tip | 39.3 | −58.1 | 14933 | 7519 |

A 140-mi island is **1.23° = 261 px** on that sheet. West of lon 29 and east of lon 52.5 the arc
runs off the rim onto the belt sheet.

---

## 4. What it does to the ocean

| | before | with the arc |
|---|---|---|
| circumpolar transport | 417 Sv | **224 Sv** |
| surface speed, circumpolar band (p50) | ~35 cm/s | **~19 cm/s** |
| p99 | ~118 cm/s | **~64 cm/s** |
| Earth ACC for comparison | 137 Sv, 20–40 cm/s | — |

224 Sv is the right target rather than Earth's 137: the channel is 1.65× wider, so the same
transport-per-unit-width — and therefore the same **sailing difficulty** — comes out at
137 × 1.65 ≈ 226 Sv. The transport is uniform around the loop (185–250 Sv at every longitude).

**One honest caveat about how this was computed.** The ocean solver is a linear barotropic
model. Linear models cannot generate topographic form drag — that needs standing meanders, which
requires nonlinear advection. So the arc's braking is not resolved by the solver; it is
represented through the channel drag term, and the arc is what makes a high value of that term
legitimate instead of a fudge. I checked the arc is actually capable of the job with a momentum
budget, independently of the solver:

- total wind momentum input over the unblocked band = **5.44 × 10¹² N**
- form drag the arc can supply at only 0.5 m of sea-surface drop = **138 × 10¹² N**

The arc is **~25× more than sufficient**. That is the useful result: it is a hard brake, not a
marginal one, so the exact crest depth and island count are not critical — you can move things
around freely without breaking the number. What *is* load-bearing is that the barrier is
continuous apart from the two gates.

---

## 5. Habitability read-out (§2b)

**On the arc islands.** Latitude −48 to −58 in the teeth of the westerlies, permanently wet,
mean temperatures a few degrees above freezing year-round with almost no seasonal range —
maritime, not continental. No trees. Tussock, moss, lichen. Enormous seabird and pinniped
colonies on every island, because the arc forces cold nutrient-rich water up over the sill and
puts a permanent upwelling right under them. This is the richest sea on the planet and the
worst place on it to live. A person could overwinter in a stone hut and eat well; nobody would
farm here. Under illiriac biochemistry, expect the colonial seabirds and the pinnipeds to be
where the megafauna envelope gets used — dense predictable food, brutal competition, and a
selection pressure that runs year-round rather than seasonally.

**The two gates.** These become the only sea routes between the southern basins, and they are
the most dangerous water on Cëaroi: the whole 224 Sv squeezes through ~320 miles of combined
width. The West Gate is the passage anyone sane uses. Expect it to carry a name, a reputation,
and a body count — and expect whoever holds the root islands at lon 21 and lon 56 to control
southern trade entirely. That is a large piece of free political geography.

**Everything north of the arc.** The back-arc basin becomes a semi-enclosed sea sheltered from
the full circumpolar flow. Warmer, calmer, and far more habitable along the Santhoman south
coast than it was — the 417 Sv current was scouring that coast. This is the biggest downstream
gain and it will show up as a real improvement when Layer 5 re-runs.

**The south polar continent.** Still cold, still ice-covered, still 15.25 M sq mi. Slowing the
current by half slightly *reduces* its thermal isolation, so the cap should warm marginally at
its margins — but the arc also blocks warm water from reaching it directly, so this is close to
a wash. I will not claim a number until the coupled loop re-runs.

**Traceable to a drawing decision:** all of it. This entire feature is optional. If you would
rather have a wild 417 Sv southern ocean that nothing crosses, that is a legitimate world and it
costs nothing to keep.

---

## 6. What is fixed and what is free

**Free — move these however the drawing wants:**
island count, sizes, individual positions along the axis, the exact bow shape, how ragged the
crest is, where the calderas are, names.

**Load-bearing — changing these changes the physics:**

1. The arc must **bow convex south**. North-dipping slab; a north-bowing arc contradicts Layer 2.
2. It must **reach both shores** — the Santhoman shelf at both roots, and the polar cape via the
   spur. A barrier that stops short in open water does much less.
3. **Only two gates**, total width under ~350 mi. Add a third and the transport climbs back.
4. The crest between the gates must stay **shallower than about −1,500 ft**. Deeper than that
   and the flow goes over the top.
5. It sits **north of the B5 trench axis** (trench at lat −52.6 at lon 38; arc at −54.7 is south
   of that, which means the trench must have rolled back past the arc — that is the mechanism,
   and it is what makes the back-arc basin. If you would rather not have the rollback, the arc
   has to move north of −52 and the gates get harder to place).

---

## 7. What re-runs once you feed the detail map back

Layer 3 elevation (bathymetry only), Layer 4 ocean (gyres, SST, velocities, validation),
Layer 5 winds and temperature via the coupled loop, and then the habitability read-out for the
whole southern hemisphere. The polar stamp work, the northern hemisphere and the equatorial
belt are all untouched.
