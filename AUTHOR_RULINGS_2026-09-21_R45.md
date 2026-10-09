# Author rulings — 2026-09-21 (R45)

Recorded by the integrator (S9). Authority: the author's session answers of
2026-09-21 to the Q1–Q7 round following R44.

Author verbatim:

> *"q1 - not critical, assign randomly, or where later steps could use the
> feature in a particular place to support currents/climate/rain/etc.
> Q2 - assign as geology dictates.
> Q3 - W-ISL-04 and 03 are the same, the rest are all part of the Farhold
> Islands. Unledgered-A is Mon Alar, the rest to name later, rescan
> AUTHOR_ISLAND_GAZETTEER_v2.csv for names of many of the larger islands.
> Q4/5 We will modify if needed, inform me how this impacts later stages
> according to the recorded guidelines for habitability.
> Q6 a
> Q7. Peak sits in the southern center, single shield, broad with shallow
> flanks, it rises sharply above moderate hills, the hills and volcano sit on
> a 500m high plateau, the southern tip of the island is sheer cliffs on the
> plateau the north and west of the plateau eases into broad plains and
> tropic jungles. moderately active. Black sand beaches, fringe reef along
> north western bay"*

---

## R45-1 — ADQ-30 DELEGATED: trench siting to serve the later layers

> *"not critical, assign randomly, or where later steps could use the feature
> in a particular place to support currents/climate/rain/etc."*

Delegated to the integrator with a stated preference for **downstream
usefulness over randomness**. Assigned, and reversible:

| depth | margin | why here |
|---|---|---|
| **−12,000 m** | **B3 Ostral** (Kethara east) | canon's Andean-type cordillera, facing the widest open ocean. A deep trench with a narrow shelf sustains the **eastern-boundary cold upwelling** canon already carries — fisheries and fog-water coasts, placed where canon put them rather than somewhere new |
| **−11,800 m** | **B5 Austral** (southern continent south coast) | deepens the southern margin and helps **steer and strengthen the circumpolar current** — which matters more now that Polnaria is measured at a third of its canon size (R44-5) and the southern ocean geometry carries more of the isolation |
| **−11,500 m** | **B10 Kethara** (west margin) | the back-side margin; completes the set without touching a designed feature |
| *(no canonical deep)* | **B7 Boreal** (northern margin) | **deliberately left out.** The northern sill/overflow is a **designed habitability feature** (R30-2: the Sea Walls gating 32 Sv, which is what makes the north coasts Bergen-to-Dublin). Master prompt §2c treats physics that removes a designed effect as a negative-drift flag, so a 12 km deep adjacent to it is not something to add casually. B7 carries an **ordinary** trench |

The three island-bearing arcs (Deep Channel, **Sana Ger**, Isles of Fain)
also take trenches, but **ordinary** ones — only the three canon depths are
constrained. **ADQ-30 closed**; reopen with one line if any of this fights
the L4 result.

## R45-2 — ADQ-22 CLOSED: the Farhold track runs as the geology dictates

> *"assign as geology dictates."*

The stationary-plume reading is applied: **Titha is the young, active end;
age increases NORTH-EAST along bearing 041.9°; plate motion is NE.** The
principal limb is 14 members over 1,152–5,004 km with max cross-track
604 km.

The recorded caveat is **kept, not smoothed away**: island size correlates
only **−0.364** with along-track distance. That is not evidence against the
track — edifice volume and subsequent erosion both vary independently of age
— but it means **the age order is a geological inference, not a measurement**,
and any later work that depends on relative ages should cite it as such.

Realized in `l2_marine_registry_v2.json`.

## R45-3 — ADQ-24 CLOSED: the world islands are real, and Farhold's

- **UNLEDGERED-A = "Mon Alar"**, entered as **W-ISL-05** (192 cells,
  ~307,000 sq mi) — the world's second-largest standalone island.
- **UNLEDGERED-B** entered as **W-ISL-06** (13 cells, ~20,800 sq mi),
  unnamed, to name later.
- **W-ISL-02, W-ISL-03, W-ISL-04, W-ISL-05, W-ISL-06 are all Farhold
  Islands**, with Titha (W-ISL-01).
- **W-ISL-03 and W-ISL-04: "are the same."** Recorded as a **PAIR under one
  identity**, *not merged*, with the measurement attached: they are **two
  distinct drawn bodies 345 km apart**, each 11 cells in a 4×3 bounding box,
  with near-identical footprints (the masks differ only in which corner is
  notched) and identical elevation ranges. That is consistent with **one
  stamp used twice**. A one-line confirm decides whether they are one island
  recorded twice (drop one) or twins that share a name (keep both) →
  carried as the sole remaining item on this thread.

## R45-4 — Gazetteer round 2 INGESTED

> *"rescan AUTHOR_ISLAND_GAZETTEER_v2.csv for names of many of the larger
> islands"*

`c1_gazetteer_round2_ingest_v1.py` → **`island_gazetteer_authored_v3.json`**
(append-only; every changed field keeps its prior value in a `*_history`
entry with the authority). From the author's updated CSV:

- **71 islands newly named**, 9 renamed, **19 regrouped**.
- **Consequence the CSV implies but does not state: LP-ISL-004 "Anasura" is
  renamed "Sana Ger", and its chain with it — so ARC-02 is RENAMED** in the
  L2 registry. Flagged rather than applied silently anywhere else; if the arc
  should keep the old name while the island changes, say so.
- Also regrouped: KETHARA-ISL-013/019 → Heria; LP-ISL-007 → Shrun Tera.

## R45-5 — ADQ-25 CLOSED: Titha AUTHORED (R15-5 discharged)

Author verbatim, as canon:

> *"Peak sits in the southern center, single shield, broad with shallow
> flanks, it rises sharply above moderate hills, the hills and volcano sit on
> a 500m high plateau, the southern tip of the island is sheer cliffs on the
> plateau the north and west of the plateau eases into broad plains and
> tropic jungles. moderately active. Black sand beaches, fringe reef along
> north western bay"*

**(impl)** For the stage-B build of Titha (W-ISL-01, −5.44°, 13.33°E,
237 cells, ~378,000 sq mi):

1. **A 500 m plateau** is the island's structural base, carrying the hills
   and the volcano.
2. **One broad shield**, shallow flanks, summit at the canon **6,500 m**
   (R15-5), sited in the **southern centre** of the island, **rising sharply
   above moderate hills** — so a break in slope at the hill/shield contact,
   not a smooth ramp from the shore.
3. **Moderate hills** on the plateau around the shield (R19 variance
   treatment: hills are variance on the local mean, here on the 500 m base).
4. **Southern tip: sheer cliffs** dropping from the plateau to the sea — the
   plateau edge IS the coast there.
5. **North and west: the plateau eases down** into broad plains, tropical
   jungle country (L7 will classify; L3 supplies the low gradient).
6. **Moderately active** volcano — a live summit, so no deeply eroded
   caldera; flank drainage young and radial.
7. **Coast:** black-sand beaches; **fringing reef along the north-western
   bay** only (consistent with canon's 23–29 °C reef band — Titha sits at
   5.4°S).

**(impl) resolution note, raised not buried:** Titha is **~15 world cells
across** at 481×1024, so *none* of this detail survives on the world frame —
a 500 m plateau, a cliffed southern tip and a north-western bay reef need a
**regional tier** (the annex's 0.5–2 km band). Titha therefore becomes the
first **named regional-detail target**, built at its own resolution and
carried as a feature record on the world grid. The canon 6,500 m peak datum
already sits at the island's high cell.

## R45-6 — ADQ-29 AUTHORED: option (a), leave the stitch as it is

> *"Q6 a"*

`world_stitch_20260921_v1` **stands unchanged**. The land mask keeps its
generous coastline (the ANY rule); **area is quoted from the
area-preserving measurement** whenever area is quoted. R40's appearance
sign-off is undisturbed and nothing downstream is invalidated.

**(impl)** The manifest's stitch row already carries the defect note. Every
future consumer of that raster must be told which number to use: the **mask**
for geometry and coastline continuity (which is what a ~64 km climate grid
wants), the **155.13 M sq mi / 28.9%** figures for area. No re-stitch.

## R45-7 — Q4/Q5 habitability impact REPORTED (master prompt §2b/§2c)

Delivered in session and summarized here; the two drift flags are the
operative part.

- **Positive drift — just inform (§2c):** the polar share of world land falls
  from **9.43% → 2.79%** (−70% relative) with Polnaria at 4.33 M sq mi. Less
  ice, more ocean, a warmer southern boundary condition.
- **NEGATIVE drift — flagged, awaiting decision (§2c):** the arid share
  rises **8.58% → 10.94%** (+27.5% relative) as Alturëasia (33% desert) grows
  while Kethara (wettest) falls **13.63% → 8.39%**. The wet bucket is only
  −1.5 pt net because Ela Tarëm's monsoon land grew, but the mix has moved
  toward arid. **Diagnosis: this is the redraw, not physics** — no constant
  changed. **The real test is the L6/L7 re-run**, and the lever, if it comes
  back drier than canon's B 41.8%, is at L2/L3 while elevation is still cheap
  to change (guidelines L3 read-out).
- **Must be RE-DERIVED, not rescaled:** the Köppen split (A 24.4 / B 41.8 /
  C 17.4 / D 5.6 / E 10.8 — computed on the old geography), the habitable
  fraction (68.7% ≈ 105 M sq mi), the ice cap (15.10), and every
  percent-of-land in the Relief set.
- **L4 specifically:** the circumpolar current (canon ~232 Sv through a
  939-mi strait at lon 38.5°) and the southern sea-ice limit (41–48°S) were
  both keyed to a 14.4 M sq mi Polnaria and must be re-solved on the measured
  one.

---

**Still open after R45:** the W-ISL-03/04 pair confirm (R45-3); gazetteer
rounds 3+ (28 plates out, R43-6); ADQ-26 (deferred, R43-4); and the L6/L7
re-run that decides the R45-7 arid flag.
