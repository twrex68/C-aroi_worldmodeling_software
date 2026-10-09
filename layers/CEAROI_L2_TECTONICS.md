# Cëaroi — Layer 2: Plate Tectonics

**Method:** landmasses-first, per the Madeline James guide's recommended path. Your continents and mountain chains already exist, so rather than simulating plates from scratch I extracted every mountain-classified pixel from the raster, identified the chains, and **back-derived a plate configuration that would produce them.** Where a chain has no plausible active boundary, it becomes an ancient eroded orogeny instead — which is what the guide expects anyway.

**Files:** `layers/CEAROI_L2_plates.svg` (16384 × 10924, layers `Plate_Boundaries` + `Plate_Names`) · `renders/L2_plate_boundaries.png` · `renders/L2_mountain_chains.png` (the extraction this was built from)

---

## 1. NINE PLATES

Guide target is 6–10 major plates plus roughly half that in minors. Nine sits comfortably in range, and each carries a mix of continental and oceanic crust rather than being purely one or the other.

| Plate | Type | Carries |
|---|---|---|
| **Lishan** | continental | Western half of the north-west continent (regions 6, 7, 8, 301, 302) |
| **Palantine** | continental | Eastern half of the north-west continent, the Riftlands, regions 1, 2, 303, 304 |
| **Boreal** | oceanic | Northern ocean, subducting south beneath both northern continents |
| **Median** | oceanic | The great central ocean; carries island groups 20, 21 |
| **Ostral** | oceanic | Eastern ocean, mostly off-map, subducting west under Kethara |
| **Kethara** | continental | The eastern continent (22–27, 294, 309, 3010) |
| **Santhoman** | continental | Western half of the southern continent (13, 14, 15, 16, 307) |
| **Meridian** | continental | Eastern arm of the southern continent (17, 18, 19, 306, 308) |
| **Austral** | oceanic | Southern ocean, subducting north; runs to the south polar continent |

Names drawn from your existing lore where they fit — Kethara from the Track A Dragonborn name, Santhoman from the Santhoman states Ertu invaded. Lishan and Palantine replace the old placeholder names "Northwest" and "Karo" for these two plates; Karo itself isn't retired, it survives as the Karo Region, a place within Palantine rather than the plate's name.

---

## 2. TEN BOUNDARIES, AND THE CHAIN EACH EXPLAINS

| ID | Boundary | Type | Explains |
|---|---|---|---|
| **B1** | Lishan-Palantine Suture | continental collision | The long NNW–SSE interior spine through the north-west continent (302 → 9 → 305 → 10 → 11). A continental collision produces exactly this: a high, wide, **non-volcanic** range running through a continent's middle. This is where Lishan and Palantine welded together. The Carrand Sea — the continent's large enclosed freshwater sea — sits in the uplifted basin the collision trapped between the two plates, which is what the suture is named for. |
| **B2** | Riftlands Ring | closed-basin collision | The arc wrapping the dark circle at 22–30°N — see §3, the best find in this layer. |
| **B3** | Ostral Trench | subduction (W-dipping) | The long N–S cordillera down Kethara's **east** coast (294 → 27 → 3010 → 26), running 0° to 35°S. Textbook Andean margin: ocean plate diving west under a continent, throwing up a coastal volcanic range. |
| **B4** | Median Ridge | spreading ridge | The central ocean's divergent spine. Feeds crust to B3 and B10, and explains island group 20 sitting near it. |
| **B5** | Austral Trench | subduction (N-dipping) | The E–W range along the southern continent's south coast (307 → 15). |
| **B6** | Meridian Suture | continental collision | The sharply E–W linear range at 25–32°S across the southern continent's eastern arm (18, 308). Where Meridian accreted onto Santhoman. |
| **B7** | Boreal Trench | subduction (S-dipping) | Northern coastal uplift and the volcanic terrain behind regions 292/293. |
| **B8** | Cëaran Transform | transform | Offsets the Median Ridge near the equator. |
| **B9** | Sundering Transform | transform | Accommodates differential motion between Lishan and Santhoman. |
| **B10** | Kethara Trench | subduction (E-dipping) | The E–W range on Kethara's western margin (22, 309). |

---

## 3. THE RIFTLANDS RING — the best synthesis in this layer

The arc of mountains at 22–30°N wraps almost perfectly around the dark circular feature at label 30. An arc that closed, that regular, has one natural geological reading:

> **The dark circle is a relict ocean basin** — a trapped fragment of old oceanic crust, ringed by mountains where subduction closed around it and then stopped. Earth does this: the Black Sea and several Mediterranean basins are exactly this kind of stranded deep-water remnant.

Which hands you something better than either the crater or the blight reading alone:

**The Remnant shard fell into a pre-existing deep basin.** The 10–40 mile impact crater sits on the floor of a basin that was already a thousand miles across and already anomalous — old, deep, ringed by mountains, geologically dead. The Silence blight then spread through the enclosed basin, and the ring of mountains **contained it**, which is why the blight has a hard circular edge instead of bleeding outward across the continent.

That explains, in one stroke: the circular shape, the size mismatch with a 1–3 mile shard, the mountain ring, why the chart's cartographers drew the whole basin dark, and why the Riftlands are a bounded region rather than a spreading stain. It also gives the Ertu Empire a reason to hold the ring — whoever controls the mountains controls the only ways in.

---

## 4. HIGHLANDS WITH NO ACTIVE BOUNDARY

Three large mountain masses don't sit on any boundary I can justify. Per the guide these become **past orogenies** — ancient collisions whose boundary is long dead, now eroded into broad plateaus rather than sharp peaks. Earth's Appalachians are the model.

| Mass | Location | Reading |
|---|---|---|
| **Region 5 / 301 highland** | x 0.13–0.20, 25–30°N | Eroded ancient orogen; broad, rounded, plateau-like |
| **Region 307 highland** | x 0.21–0.27, 30–38°S | Eroded ancient orogen |
| **Region 25 highland** | x 0.80–0.87, 22–32°S | Interior plateau behind the B3 cordillera — the Tibet to B3's Himalaya |

**Drawing consequence:** these should look visibly *different* from the active ranges — lower, wider, rounder, no volcanoes, deeply dissected by rivers. On a young 2.5 Gyr planet they're also your best candidates for exposed Archean craton, which matters directly for the mineral overlay: cratons are where kimberlites, greenstone-belt gold and banded iron formations live.

---

## 5. WHAT THIS PREDICTS FOR THE UNMAPPED 59%

Your decisions: far side at **~29% land**, **south polar continent**, **open Arctic**. Combined with the plate layout that gives:

- **Global land ≈ 23.5%** (Earth 29%) — a somewhat more oceanic planet. Fine, and it suits a high-gravity world with strong maritime climate moderation.
- The **Median Ridge (B4) must continue** around the planet, so the far side needs a matching subduction system to consume that crust — meaning **a far-side continent with an active west-facing or east-facing cordillera.**
- The **Austral plate runs south to the polar continent.** Since the south polar landmass must not connect northward to Santhoman or Meridian, an open seaway rings it — which gives you the **circumpolar current**, and with it a rigorous explanation for sea ice reaching 41.5°S on only 66% of Earth's insolation.
- The **Ostral plate is mostly off-map to the east**, so the far side's western edge is a subduction margin.

---

## 6. CORRECTIONS THIS LAYER CALLS FOR

1. **Island groups 13, 14, 20, 21 should be linear, not scattered.** Group 20 sits near the Median Ridge — make it a ridge-parallel chain. Groups 13 and 14 are far from any boundary, so make them **hotspot trails** with a visible age gradient: one large active volcanic island at one end, then progressively smaller, older, more eroded islands, ending in atolls and seamounts.
2. **Volcanoes belong on the subduction chains (B3, B5, B7, B10), not the sutures (B1, B2, B6).** Continental collisions don't produce volcanic arcs. If the chart shows volcanoes along the Lishan-Palantine Suture, they should move.
3. **The three ancient highlands should be redrawn lower and rounder** than the active ranges.

---

## 7. PIPELINE

L0 planet ✅ · L1 geometry + climate ✅ · **L2 tectonics ✅ (proposal — awaiting your sign-off)** · L3 topography ⬜ · L4 ocean currents ⬜ · L5 seasonal winds ⬜ · L6 temperature + precipitation ⬜ · L7 Köppen ⬜ · L8 hydrology ⬜ · L9 biomes ⬜ · L10 minerals + Illiriac ⬜ · L11 nations ⬜

---

*Derived from mountain extraction on Cearoimap.jpg. Framework: references/madelinejames-worldbuilding-guide.md §1. Constants: CEAROI_PLANETARY_REFERENCE.md.*
