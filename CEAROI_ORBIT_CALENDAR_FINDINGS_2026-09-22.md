# Cëaroi — orbit, calendar and world-resolution findings (2026-09-22)

**Integrator-maintained. Status: REPORTED FOR CONFIRMATION. Canon not
edited.** Covers Q1 (orbit/moon under 620 Ed + 24°), Q4 (derived
days/months/years) and Q5 (world map resolution).

Derivation: `c1_orbit_calendar_derivation_v1.py` →
`rf1/orbit_calendar_20260922_v1.json`.

---

## 1. The orbit — and good news about the 620-day change

Kepler's third law on the star block, **M★ = 1.233 M☉, a = 1.52 AU**:

> **P = √(a³/M★) = 1.6877 yr = 616.43 Earth days**

**Canon's 616.5 Ed was exactly right for its stated orbit.** It was not a
stale figure — it was the correct consequence of the star mass and orbital
distance.

So the 620-day change is a change to the *orbit*, not a correction of an
error. Working backwards:

| | value |
|---|---|
| period 620 Ed requires | **a = 1.52587 AU** |
| shift from canon's 1.52 AU | **+0.386%** |
| habitable zone | 1.450 – 2.088 AU — **still comfortably inside** |

**Finding: 620 Ed and a = 1.52 AU are reconcilable at the level of
rounding.** Either state the orbit as **1.526 AU** and the year follows
exactly, or keep "1.52 AU" as a rounded figure and note the year is
620 Ed. There is no physics objection either way — I recommend recording
**a = 1.526 AU** so the two numbers derive from each other cleanly.

---

## 2. The day

| quantity | value | note |
|---|---|---|
| **solar day** | **28.0 Earth hours** | the canon figure; this is what "a day" means in-world |
| **sidereal day** | **27.947 Earth hours** | 3.16 minutes shorter — the planet must turn slightly further each day to face Anas again |
| **local days per year** | **531.43** | was 528.4 at 616.5 Ed |

---

## 3. The moon — reproduces exactly, and tides are untouched

Newtonian two-body on the moon's own semi-major axis (508,748 km) and the
planet mass (3.306 M⊕ + 3.2096 lunar masses):

| | derived | canon | verdict |
|---|---:|---:|---|
| sidereal month | **22.852 Ed** | 22.85 | ✓ |
| synodic month | **23.726 Ed** | 23.73 | ✓ |
| synodic month, local days | **20.337** | 20.34 | ✓ |
| lunar months per year | **26.131** | ~26.0 | ✓ |

**The moon block is sound and self-consistent.** Moving the year from 616.5
to 620 Ed changes the synodic month by under 0.02%, so **the tide figures
(spring 1.84 m / neap 1.48 m, distance-driven not phase-driven) are
unaffected and need no re-derivation.**

The intercalation problem canon already notes gets very slightly worse:
**26.131 months per year** divides no better than 26.0 did.

---

## 4. Obliquity 21° → 24°: what actually moves

| | was (21°) | now (24°) |
|---|---|---|
| tropics | 0 – 21° | **0 – 24°** |
| polar circles | 69 – 90° | **66 – 90°** |

Consequences worth flagging:

- **The midnight-sun and polar-night bands grow** — the polar circle moves
  3° equatorward, so more of each hemisphere sees a true polar night.
- **Seasonality strengthens everywhere**, and the perihelion asymmetry that
  sustains the southern ice dome (perihelion at solar longitude 337.5°,
  biased to northern winter) gets **sharper**, not milder.
- **L5 debt created:** my wind model set the ITCZ migration to ±13° as a
  damped version of a ±21° subsolar swing. At 24° that should be re-derived
  — roughly **±15°** on the same damping. The winds need a re-run.
- **The derived Hadley terminus (20.8°) now sits INSIDE the tropics**
  rather than at their edge. That is not a contradiction — the Hadley cell
  edge and the tropic circle are different things — but it is a change in
  the world's character worth noticing.

### Seasons rescaled to 620 Ed

| season | Earth days |
|---|---:|
| N spring | 153.2 |
| **N summer** | **159.3** (longest, coolest) |
| N autumn | 156.8 |
| **N winter** | **150.8** (shortest, mildest) |

Ordering and cause unchanged; only the total stretches.

---

## 5. Q4 — the derived calendar, and its Earth translation

### Cëaroi's own units

| unit | Earth days | local days | note |
|---|---:|---:|---|
| **day** (solar) | 1.1667 | 1 | 28 Earth hours |
| **lunar month** (synodic) | **23.726** | **20.337** | the natural in-world month |
| **year** | **620.0** | **531.43** | = **1.6974 Earth years** |

**Months per year: 26.131.** It does not divide — which is exactly the
almanac/intercalation story beat canon already carries.

### Translation for calculation

- 1 Cëaroi local day = **1.1667 Earth days** (28 Earth hours)
- 1 Cëaroi year = **620 Earth days = 1.6974 Earth years**
- 1 lunar month = **23.726 Earth days**

**Rate warning:** a Cëaroi year is 1.6974 Earth years, so the *same* climate
in mm/Cëaroi-year is a *smaller* number in mm/Earth-year. Every rainfall and
discharge figure must state its basis. (This is the error class the legacy
L6 already tripped on.)

### The model axis — and the Köppen problem (audit F11)

The build plan's seasonal axis is **16 phases**:

> **620 / 16 = 38.75 Earth days = 33.21 local days per phase**

A 38.75-Earth-day phase is **29% longer than an Earth month**, so it cannot
be fed to Köppen thresholds that were defined on Earth months. Three honest
bases, for you to pick:

| option | intervals | each | for |
|---|---:|---|---|
| **A — twenty 30-Ed months + a 20-Ed remainder** | 20 + rem | 30.0 Ed | **recommended for Köppen** — keeps the duration the thresholds assume; the remainder is weighted |
| **B — lunar** | 26.131 | 23.726 Ed | in-world natural; wrong basis for Köppen thresholds |
| **C — sixteenths** | 16 | 38.75 Ed | matches the model axis; each "month" is 29% long |

My recommendation: **run the model on 16 phases (C) and classify on basis A**,
deriving A's windows from the same seasonal solution. They are different
jobs and do not need the same axis.

---

## 6. Q5 — world map resolution

The sheets are all roughly 8k, but they cover **very different angular
spans**, so their native densities differ by 4×:

| sheet | native | lon span | px/deg |
|---|---|---:|---:|
| Maris | 8192×8192 | 31.6° | **259.4** (densest) |
| Sironia | 8192×8192 | 45.5° | 180.2 |
| Kal Torith | 6790×8192 | 54.3° | 151.0 |
| Kal Ushar | 5462×8192 | 63.7° | 128.7 |
| Ela Tarëm | 8192×4914 | 51.6° | 95.2 |
| Alturasia | 8192×8088 | 88.2° | 91.7 |
| LP | 7572×8192 | 100.8° | 81.3 |
| Arisca Ulthwain | 4722×8192 | 107.8° | 76.0 |
| Kethara | 8192×8156 | 110.1° | 74.1 |
| Karas Guran | 8192×6768 | 105.4° | **64.2** (sparsest) |

### What "every continent still 8k on the stitched map" costs

| target | px/deg | world size | ground scale | one float32 field |
|---|---:|---|---:|---:|
| **preserve the densest (Maris)** | 259.4 | **93,368 × 43,766** (4.09 Gpx) | 707 m/px | **16.3 GB** |
| preserve the median sheet | 93.9 | 33,789 × 15,839 (0.54 Gpx) | 1,954 m/px | 2.1 GB |
| preserve the seven large continents | ~82 | ~29,500 × 13,800 | 2,230 m/px | 1.6 GB |
| the drawn world art (today's source) | 22.8 | 8,192 × 3,848 | 8,060 m/px | 0.13 GB |
| **the current stitch** | 2.8 | 1,024 × 481 | 64,500 m/px | 0.002 GB |

**Finding: the literal answer is 93,368 × 43,766, and it is feasible — but
not as a monolithic array.** 16.3 GB for *one* float32 field, before bed,
land, owner, and every climate layer across 16 phases. That is a tiled
pyramid, not a raster.

**What I would propose (your call):**

1. **Keep the native sheets as the detail source** — they already hold the
   8k detail; nothing is gained by copying it into one giant array.
2. **Build the world as a tiled pyramid** at 259 px/deg with an overview
   chain, so any region can be served at native density without ever
   loading the whole thing.
3. **Physics stays on the coarse plane regardless.** A 707 m/px climate
   solve is not meaningful — the atmosphere and ocean are solved coarse and
   *downscaled*. This is what the build plan's "native detail + coarse
   physics + shared downscaler" already says.
4. **One intermediate deliverable worth having now:** a **32,768 × 15,360**
   (~91 px/deg, ~2 km/px) world for flat overlays and the globe. It
   preserves the seven large continents at native density, is 2 GB per
   field, and is something a viewer can actually open.

---

## 7. What I need confirmed before editing canon

1. **Record a = 1.526 AU** (so 620 Ed derives cleanly), or keep 1.52 as
   rounded?
2. **Obliquity 24°** — confirm, and accept that the L5 winds need a re-run
   at ±15° ITCZ migration.
3. **Seasons** rescaled as in §4 — confirm.
4. **Calendar bases** — model on 16 phases, classify on twenty 30-Ed months
   plus a weighted remainder?
5. **World resolution target** — full 93k tiled pyramid, the 32,768
   intermediate, or both?

On your word I update `canon_final/01` (year, orbit, obliquity, seasons,
local days, months per year) and re-run L5 on the new obliquity.
