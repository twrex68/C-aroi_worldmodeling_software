# Cëaroi — how to warm the seas and moderate the land

You asked whether moving the orbit in, changing the star, and adjusting greenhouse gases would
do it, and whether geography has to change. Short answer: **the orbit-and-star route works and
geography does not need to move** — but there is a second problem, unrelated to temperature, that
is actually the bigger obstacle to rich reefs, and it is a modelling gap rather than a property of
your world.

Everything below preserves: radius 1.650 R⊕ (**surface area 2.72× Earth**), gravity **1.215 g**,
the 28-hour day, the 21° tilt, and **every line of drawn geography**.

---

## Part 1 — why greenhouse alone cannot do it

I built a 1-D energy-balance model and calibrated it twice: against Earth (returns 14.90 °C mean,
24.09 °C equator, 0 °C isotherm at 65.7° — all correct) and against Cëaroi's canon profile. Then I
tested each lever separately. This is the result that decides the question:

| what you change | mean | tropics | equator | pole | 0 °C at | eq−pole |
|---|---|---|---|---|---|---|
| **Earth, for reference** | 14.90 | 22.49 | 24.09 | −3.34 | 65.7° | 27.4 |
| **Cëaroi as it stands** | 13.80 | 19.99 | 21.30 | −1.37 | 70.8° | 22.7 |
| greenhouse only → 17 °C | 17.00 | 23.15 | 24.50 | **+1.83** | **none** | 22.7 |
| greenhouse only → 19 °C | 19.00 | 25.13 | 26.50 | **+3.83** | **none** | 22.7 |
| greenhouse only → 21 °C | 21.00 | 27.11 | 28.50 | **+5.83** | **none** | 22.7 |

**Greenhouse warms every latitude by the same amount.** By the time the tropics are warm enough for
reefs, the poles are above freezing and **you have lost both ice caps** — including the 15.16 M sq mi
southern ice sheet, which is a major piece of your drawn geography. Look at the last column: the
equator-to-pole gradient never moves. Greenhouse cannot steepen the profile; it can only slide it.

The reason your world is flat in the first place is the same mechanism running backwards. Cëaroi
receives **0.754 × Earth's sunlight** and is held at 13.8 °C by a greenhouse factor of **2.187**
against Earth's 1.653 — a 32% stronger greenhouse compensating for 25% less light. Sunlight is
concentrated at the equator; greenhouse is not. Trading one for the other flattens the planet. That
is why your tropics are 2.5 °C cooler than Earth's while your poles are 2 °C *warmer*.

---

## Part 2 — the fix: more sunlight, less greenhouse

Run the trade the other way and the profile steepens on its own:

| | S/Earth | greenhouse | mean | tropics | equator | pole | 0 °C at |
|---|---|---|---|---|---|---|---|
| now | 0.754 | 2.187 | 13.80 | 19.99 | 21.30 | −1.37 | 70.8° |
| **conservative** | 1.00 | 1.712 | 16.50 | 24.72 | 26.44 | −3.61 | 67.3° |
| **recommended** | **1.00** | **1.748** | **18.00** | **26.20** | **27.94** | **−2.11** | **70.8°** |
| warm | 1.05 | 1.665 | 18.00 | 26.62 | 28.44 | −3.11 | 69.0° |
| Earth | 1.00 | 1.653 | 14.90 | 22.49 | 24.09 | −3.34 | 65.7° |

**The recommended row is the one that gives you everything.** Restore Earth-normal insolation, pull
the greenhouse back from 2.187 to 1.748, and:

- **Tropical ocean rises 6.2 °C**, from 19.99 to 26.20 °C — past the 26.5 °C cyclone threshold at the
  equator and squarely inside the 23–29 °C reef optimum across the whole tropical belt.
- **The 0 °C isotherm does not move at all** — it stays at 70.8°, exactly where it is now. Your polar
  continent rims stay habitable and both ice caps survive. The pole actually gets 0.7 °C *colder*.
- **The greenhouse becomes far easier to defend.** 1.748 is only 5.7% stronger than Earth's, against
  32% stronger today. The 965 ppm CO₂ your atmosphere is currently carrying can come down toward
  Earth-normal, which is a better story for a living world than an unexplained super-greenhouse.

The world becomes warmer overall — 18 °C against Earth's 14.9 — but that is precisely the
"idealized for life" planet you described, and the warmth sits where you want it: in the tropics and
the mid-latitudes, not at the poles.

### Getting to Earth-normal insolation — three routes

All three land on S = 1.000 and put Cëaroi 11% into the habitable zone (comfortably inside, near the
warm edge, which is appropriate for a warm world).

| | star | orbit | year | notes |
|---|---|---|---|---|
| **1. Move in** | unchanged F7.4V, 6,379 K | 1.52 → **1.320 AU** | 638.6 → **516.9** Earth days (**−19%**) | cheapest, but no more energetic sun and it breaks the calendar hard |
| **2. Brighten** ⭐ | **F3V, 1.233 M☉, 6,706 K, 2.310 L☉** | **unchanged 1.52 AU** | 638.6 → **616.5** (**−3.5%**) | best year preservation, most energetic sun |
| **3. Split** | F5V, 1.189 M☉, 6,535 K, 2.000 L☉ | 1.52 → **1.414 AU** | 638.6 → **563.3** (−12%) | middle ground |

**Route 2 is the one I recommend, and it is the one that serves your illirium premise.** Anas goes
from F7.4V to about **F3V** — hotter, bluer, and substantially richer in near-UV and XUV. That is a
real, physically-grounded reason for exotic isotope chemistry in a planetary crust, which is exactly
the justification you wanted for illirium and which the current F7.4 star does not especially provide.

It also barely touches the calendar: the year moves from 547.3 to **528.4 local days**, a 3.5%
change, against 19% if you move the orbit instead. Given how much narrative weight your calendar
carries, that matters.

**What route 2 costs:**
- The star's main-sequence lifetime drops to ~5.9 Gyr from ~7.1. At 2.7 Gyr of age that is still
  comfortable, but the "max 6.591 Gyr" figure in the reference block needs revising down.
- Every other body in the system gets 33% more light. Their listed distances do not change, but any
  habitability notes about Pora, Nairus or Reza would need re-checking.
- The habitable zone moves outward to 1.450–2.088 AU, so **Nairus at 1.26 AU falls out of the zone**
  and **Reza at 2.04 AU falls into it**. That is a change of system character worth knowing about —
  and possibly worth using.

---

## Part 3 — the bigger problem: Cëaroi has no continental shelf

This one has nothing to do with temperature, and it is why "rich corals" would not follow from
warming alone.

| | Cëaroi now | Earth |
|---|---|---|
| ocean shallower than 60 m (reef zone) | **0.07 M sq mi** | ~4 M sq mi |
| ocean shallower than 200 m (shelf) | **0.24 M sq mi** | 10.4 M sq mi |
| **tropical shelf** | **0.00** | ~3.1 M sq mi |
| ocean deeper than 1,000 m | 99.62% | ~90% |

**Effectively none.** Corals need light, which means water under about 60 metres; there is almost
nowhere on this planet that qualifies. You could put the ocean at 28 °C and still have no reefs,
because reefs do not live in the open sea.

**This is a modelling artefact, not your world.** The bathymetry model sets every coastal cell to a
flat **520 ft (158 m)** and then plunges to the abyss — there is no sloping shelf at all. Depth jumps
from zero at the shoreline to 158 m immediately, which is below the photic zone everywhere.

And the potential is enormous, because a 2.72×-Earth planet has an enormous amount of coastline:

| distance from a coast | ocean area | of which tropical |
|---|---|---|
| 0–50 mi | 21.81 M sq mi | 9.74 |
| 50–100 mi | 22.47 | 12.15 |
| 100–154 mi | 20.13 | 10.01 |
| **total shelf belt** | **64.41 M sq mi** | **31.90** |

Give that belt a real shelf profile — ramping from 0 at the shore to ~180 m at the shelf break,
which is what Earth's shelves do — and Cëaroi gains:

- **~21.5 M sq mi shallower than 60 m** — over **five times Earth's reef-suitable area**
- **~64.4 M sq mi of shelf under 200 m** — over **six times Earth's**
- **~10.6 M sq mi of tropical photic shelf** against Earth's ~3.1

That is a planet whose defining biological feature is a vast, sunlit, shallow sea rimming every
continent. Combined with 26 °C tropical water, 1.17× Earth's oxygen partial pressure, and the
illiriac ceiling on body size, **that is where your titanic sea life lives** — not in the open ocean,
which is nutrient-poor everywhere, but on shelves that are six times Earth's in extent and warm
enough to build on.

It costs one change to the bathymetry model and **no change to any drawn coastline**.

---

## Part 4 — what this does to the land

You asked for land moderated toward Earth-normal habitability. Both changes push that way, and the
shelf change matters as much as the temperature one:

- **Tropical land is currently arid, not just hot.** Moisture availability across land has a median
  of 0.25 — a dry world. A tropical ocean 6 °C warmer holds roughly 50% more water vapour
  (Clausius–Clapeyron, ~7% per °C), which means more cloud, more rain, and more evaporative cooling
  of land surfaces. The 45.8 °C tropical maximum should come down and the interiors should green.
- **Shallow seas moderate the coasts they touch.** A 154-mile shelf belt at 26 °C is a far larger
  thermal buffer than a coastline that drops straight to the abyss, and it feeds sea breezes much
  further inland.
- **The mid-latitudes stay the good ground.** 45° land is at 10.7 °C now with a 20.6 °C seasonal
  swing; the recommended case adds roughly 3–4 °C there, which turns a cool temperate belt into a
  comfortable one without touching the seasonal character.

**The honest caveat:** the direction is certain but the magnitude is not. More sunlight also means
more direct heating of tropical land, and whether the added moisture wins depends on cloud and
rainfall feedbacks that only the full Layer 5 run will settle. I would not promise you a specific
tropical land maximum until it has been re-run.

---

## Part 5 — what I recommend, in order

1. **Fix the shelf.** One change to the bathymetry model, no geography moves, unlocks 5–6× Earth's
   reef and fishery habitat. This is the single highest-value change available and it is nearly free.
2. **Brighten Anas to ~F3V (2.310 L☉) and leave the orbit at 1.52 AU.** Earth-normal insolation, a
   3.5% calendar change, and a genuinely more energetic sun to justify illirium.
3. **Pull the greenhouse back from 2.187 to ~1.748**, landing the planet at 18 °C mean with 26 °C
   tropics and the ice line exactly where it is today.
4. Optionally, **drop the Bond albedo from 0.315 toward 0.29** — defensible on a world 72% ocean with
   fewer bright deserts than currently assumed, and worth about a third of a percent of insolation.

**What does not need to change:** continent positions, coastlines, the island arc, mountain ranges,
ocean basin shapes, abyssal depth, radius, gravity, day length, or obliquity.

## What re-running costs

Layers 0, 3, 4 and 5, in that order — the planetary block, the bathymetry, the ocean, and the
climate. The masks and elevation above sea level are untouched, so Layer 1 and the land part of
Layer 3 stand. Call it one full pass of the chain we just completed, and I would want to re-derive
the habitability read-out at the end of it.

Three things I would want your ruling on before starting: the **18 °C global mean** (warmer than
Earth — is that the world you want?), the **F3V star** and its knock-on effects on the rest of the
system, and whether the **shorter year** on any route is acceptable or whether route 2's 3.5% is the
most you will take.
