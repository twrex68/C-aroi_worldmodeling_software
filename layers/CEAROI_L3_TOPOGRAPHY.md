# Cëaroi — Layer 3: Global Topography (rev 6)

**Rev 6:** planet resized to the corrected 1.650 R⊕ radius (5.5% smaller linear, 10.8% smaller area throughout — vertical scale untouched), the Carrand Sea's identity, drainage and area confirmed, and the Lishan/Palantine plate names adopted from Layer 2.

Rebuilt from `cearoifrontgeoupdated.jpg` (front) and `Cëaroi back sidewithorogeny.jpg` (back), stitched into one planet-wide topographic layer.

**Deliverable:** 10,500 × 3,000 px, 50 px per grid cell, equirectangular, lon 0–360° / lat ±51.43°. Hypsometric tint + hillshade + contours (1,500 ft land / 3,000 ft sea). Gold line marks the sheet join.

---

## 1. What the clean geo-only sheet changed

The earlier front map carried villages, roads and forest stamps, and they were corrupting the classification badly enough that the mountains I derived sat 4–7° off the ranges you drew. The clean sheet fixed that, and one technique made the difference:

**De-gridding.** The drawn 200-mile grid is strictly periodic, so its exact period and phase can be detected and the lines inpainted away before anything else runs. Without that step every texture measure reads the lattice as mountain hatching and the mountain mask comes out as a crosshatch. With it removed, mountain, desert, ice, river and blight all separate cleanly.

That, in turn, let me change the method: **mountains are now driven by the drawn mask itself**, not by polylines fitted to it. Each drawn belt gets a crest height from its tectonic setting (nearest plate boundary) and from its own drawn width; the crest follows the belt's medial axis and foothills skirt outside it. Ranges land exactly where you paint them, at the width you paint them.

Five signal layers are now read off the artwork and used:

| Layer | How it is used |
|---|---|
| Mountains | orogen footprint, crest height, and the gaps between belts |
| Deserts / arid plains | suppress fluvial incision by 65%; attract endorheic basins |
| Winter ice maximum | sets the glacial belt and where fjords are carved |
| Major rivers | carved as real valleys, up to ~900 ft |
| Blight (the grey disc) | the Riftlands footprint |

**Ice is treated as an overlay, not as terrain.** It is drawn *over* both land and sea, so what lies beneath each ice pixel is reconstructed from the nearest unobscured evidence. Doing this properly also caught a bug worth recording: Inkarnate's pale coastal glow rings look exactly like ice to a colour test, so "ice" was being detected at the equator. Once restricted to a polar belt and to large components, the drawn ice resolves to **39.9–46.3°N and 41.0–48.3°S** — which independently confirms the ±42.9° winter sea-ice line the Layer 1 climate analysis predicted from insolation alone. That is a genuine cross-check, arrived at from two unrelated directions.

---

## 2. Your specific instructions, and how each is implemented

**Fjords north and south.** Fjord carving now runs wherever the drawn ice reaches, on both sheets — deep narrow troughs cut into the coastal uplands, dissected interfluves, glacial lakes behind them. (This supersedes my earlier lore-based restriction; the archive never mentions fjords, but you have drawn them, and the author outranks the encyclopedia.)

**Shallow sea west of the isthmus.** Mean floor **−632 ft**, median −452 ft. An ice-age lowstand of 300–400 ft exposes most of it and walks its island groups onto the mainland, exactly as you specified.

**Deep basin east of the isthmus.** Mean floor **−11,115 ft**, with the shelf pinned tight to the shore — the margin drops away within about half a degree instead of the 2.5° passive-margin apron used elsewhere.

**Deep ocean between the western and eastern continents, with no shallow corridor.** Enforced and then *verified* computationally, at both model and render resolution: taking every sea pixel shallower than 1,000 ft and testing 8-connected paths, **no route links the eastern continent to any western land**. Only 0.24% of that longitude band is shallower than 1,000 ft — the "limited number of points" you asked for, and they are isolated.

**Mountains on island chains, and the river split.** Taken directly from the drawn mask, so the island-chain ranges and the divide that splits the north-western river between the inland freshwater sea and the true ocean are all reproduced as drawn.

**Gaps in ranges are passes, not breaks.** The mountain mask is morphologically closed over gaps up to ~142 miles, and whatever the closing adds is raised to a high col. Measured result: passes average **3,362 ft**, ordinary land **852 ft**, mountains **7,387 ft** — so a pass is a high saddle plateau standing well above the country on either side, which is how a real pass reads. About 566,000 sq mi of the world is now pass country.

**The Riftlands as a sunken basin.** The basin floor is the flat cracked plain, sitting below sea level, with a rim scarp around it, the Num Ri range on its northern and eastern rim as drawn, and the four canon craters — Sil Eterna 2.10 mi deep, Sil Noxa 1.40, Sil Inferma 1.25, Sil Arctinis 1.20 — cut into that floor. Their true widths (5–8.5 miles) are well under one pixel at this scale, so they are drawn at the smallest legible size; the depths are canon.

**Fractal coastlines.** The drawn shore is now held firmly only *away* from the coast; within about 61 miles of it the detailed field decides. That produces rias at river mouths, fjord inlets in the glaciated belts, and a shoreline that is fractal at survey scale while still matching your chart at 200-miles-per-square. About 0.16% of drawn land became inlet and 0.09% of drawn shelf became land — visible up close, invisible at map scale, which is the right amount for a chart drawn without survey instruments.

**The Carrand Sea, confirmed.** This is the Carrand Sea: the inland freshwater sea sitting in the uplifted basin trapped between the colliding Lishan and Palantine plates. It drains north, emptying into the northern ocean through a river-and-fjord system at the continent's north coast, the outflow descending a series of step drops that form waterfalls miles wide — a major landmark in its own right. The sea sits in balance, its outflow matched by rainfall over the surrounding basins and by glacial meltwater off the several large ranges that ring it. Measured off the raster, the sea itself (the largest component of the drawn inland-water mask) covers **about 1.52 million sq mi** — larger than the Caribbean Sea, close to the South China Sea — and spans roughly **18.3°–34.2°N by 34.5°–49.2°E**. The step-drop drainage descends through a real chain: two Caspian-scale lakes sit immediately north of it (one at 34.5–38.2°N, 37.8–43.0°E; a second, smaller, at 39.1–42.9°N, 41.3–48.7°E), with several yet-smaller lakes strung between and beyond them out to about 45°N, all within a few degrees of longitude of the sea itself.

---

## 2b. Rescaled to the Worldsmith sheet (rev 5)

Three author decisions taken from the tracking sheet now govern this layer:

- **Star Anas is brighter than I had it** — 1.743 L☉, insolation 0.754 × Earth. Tuned with albedo 0.308 and greenhouse 2.18 to a **14.3 °C global mean** (0.6 °C cooler than Earth) and a **21.2 °C equator**. Tropical daily maxima ~37 °C touching 40; desert peaks 47–50 °C, driven by dry ground, subtropical subsidence and 15-hour daylight rather than by a warm mean. The 0 °C isotherm sits at 73°, which puts winter sea ice in semi-enclosed basins right where you drew it.
- **Radius revised to 1.650 R⊕** — the sheet's Moon-tab block, superseding the earlier 1.746 figure. Circumference **41,042 mi**, one degree of latitude **114.01 mi**, one grid cell (90 + 120 = 210 cells around the globe) **195.4 mi**, planet surface area **~536.2 M sq mi**, surface gravity **1.215 g**. Tropics run **2,394 mi** either side of the equator against Earth's 1,619 — every other horizontal distance in this document is rescaled the same way, 5.5% smaller linear, 10.8% smaller in area. This also settles the 200-vs-206.8 question from earlier drafts: the frame-derived value is canon, and your legend's printed 200 miles per square is the in-world cartographers' approximation — at this radius that legend is only 2.4% optimistic against the true 195.4 mi per square, closer than it was before.
- **Vertical scale rescaled to the Tectonics tab.** Maximum sustainable peak **25,128 ft** (correctly lower than Everest, for 1.215 g) — my ranges had been capped at 17,700 ft and were therefore too *low*. Abyssal plain deepened from 14,500 to **21,000 ft**, ridge crests set 2,150 m above the floor, trenches to −33,000/−34,500 ft. Rendered extremes now run **−31,281 ft to +25,199 ft**.

**The moon is finally specified**, which unblocks Layer 8: 3.21 lunar masses at 384,748 km, spring tides ±3.157 m and neap ±2.873 m — a 6.3 m spring range, about 2.7× Earth's.

---

## 3. Validated numbers

| Check | Result |
|---|---|
| Land fraction, cos-weighted | **29.8%** (Earth 29%) — front sheet 32.9%, back 27.5% |
| Shallow corridor east↔west | **none** — 0.24% of the strait band is above −1,000 ft |
| West shelf sea vs east inner basin | **−632 ft** vs **−11,115 ft** mean |
| Pass / plain / mountain elevation | **3,362 / 852 / 7,387 ft** — correct ordering |
| Hypsometry: land below 500 ft | **49.9%** (Earth 50–60%) — not over-mountainous |
| Deserts vs other land | 3,585 ft vs 1,676 ft — arid uplands, as expected |
| Drawn rivers on land | **99.94%**, mean 908 ft against 1,732 ft for land overall |
| Drawn ice belt | 39.9–46.3°N, 41.0–48.3°S |

---

## 4. Notes and open items

- The **Carrand Sea** identification, drainage and area are now confirmed — see §2. Palantine and Lishan are no longer placeholder names; Layer 2 carries the full plate write-up.
- Still outstanding: the moon (mass, distance, period) — it drives tides for Layer 8.
- Not yet expressed: rain-shadow asymmetry (needs Layer 5 winds), deltas and alluvial fans (Layer 8), flood basalts and hotspot calderas.

---

## 5. Pipeline

L0 ✅ · L1 ✅ · L1b ✅ · L2 ✅ · L2b ✅ · **L3 global topography ✅ (this)** · L4 ocean currents ⬜ · L5 winds ⬜ · L6 temp+precip ⬜ · L7 Köppen ⬜ · L8 hydrology ⬜ · L9 biomes ⬜ · L10 minerals ⬜ · L11 nations ⬜
