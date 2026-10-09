# Cëaroi — Layer 1 (rev 2): Map Geometry & Climate Framework

**Premise:** The Inkarnate map is an **in-world artifact** — a best-available survey chart drawn by Age-of-Exploration-level cartographers. Its errors are diegetic. We derive the *true* planet using the climate guides, then decide case by case whether to redraw or keep an error as something the surveyors got wrong.

**Revision note:** rev 1 estimated the grid visually at 42 × 28. That was **wrong**. With the raster on disk I measured it properly — it is **90 × 60** — and that changes the scale. Everything else in rev 1 survived, and is now backed by measurement rather than eyeballing.

**Companion files:** `layers/CEAROI_L1_climate_framework.svg` (16384 × 10924, six named layers) · `working/L1_preview.png` (visual check)

---

## 1. GRID — MEASURED, NOT ESTIMATED

Autocorrelation on clean open-ocean strips gives an unambiguous lattice period of 182.04 px in **both** axes, with uniform line strength (no major/minor distinction — I checked, alternating lines score 5.159 vs 5.142, a ratio of 1.00).

| Property | Value |
|---|---|
| Export | 16,384 × 10,924 px (aspect 1.49982) |
| **Grid** | **90 columns × 60 rows** |
| Cell size | 182.04 px (16384/90 = 182.04, 10924/60 = 182.07 — square ✓) |

---

## 2. ⚠️ THE SCALE LEGEND IS GEOMETRICALLY IMPOSSIBLE

The legend reads **"1 Square = 400 miles."** With 60 rows, that makes the map:

> 60 × 400 = **24,000 miles** tall = **198.9° of latitude**

Cëaroi only *has* 180° of latitude from pole to pole (21,715 mi). **The chart would be taller than the planet.**

| Scale | Map size | Longitude | Latitude | Verdict |
|---|---|---|---|---|
| 400 mi/cell | 36,000 × 24,000 mi | 298.4° | **198.9°** | ❌ impossible |
| 300 mi/cell | 27,000 × 18,000 mi | 223.8° | 149.2° | ⚠️ leaves almost no room for off-map poles |
| **200 mi/cell** | **18,000 × 12,000 mi** | **149.2°** | **99.5°** | ✅ **works** |

**Recommended: 1 cell = 200 miles.** Note this is *identical geometry* to saying "the legend's square is a 2 × 2 block of grid cells" — so if you'd rather keep the number 400 on the chart, just define it against a 2×2 block and nothing else changes.

The alternative — making the planet big enough for 400 mi/cell — would need a radius near 3.5 R⊕ instead of your generator's 1.746, roughly quadrupling the mass. That contradicts the spec badly.

---

## 3. LATITUDE FRAMEWORK — CONFIRMED BY MEASUREMENT

**Equator on the horizontal centreline. Map spans 49.7°N to 49.7°S. Poles off-map.**
Scale: 109.82 px per degree · 1 cell = 1.66° · equator at y = 5,462 px.

I classified every pixel by colour and measured where each biome actually peaks. The result is a genuinely strong independent confirmation:

| Feature | Measured latitude | Theory predicts | Verdict |
|---|---|---|---|
| Northern ice peak | **41.5°N** | — | symmetric ✓ |
| Northern arid peak | **26.6°N** | 30°N subtropical high | ✅ good |
| Forest **minimum** | **8.3°S** | should be rainforest **maximum** | ❌ see §5 |
| Southern arid peak | **29.8°S** | 30°S subtropical high | ✅ excellent |
| Southern ice peak | **41.5°S** | — | symmetric ✓ |

The ice peaks landing at **exactly ±41.5°** is the strongest single piece of evidence — you drew the map intuitively symmetric about its centreline, which is precisely what the equator-centred reading predicts. And both arid belts land within 3.4° of the theoretical 30° subtropical highs. That's not coincidence.

### Latitude → pixel (full-res export)
| Lat | Y px | | Lat | Y px |
|---|---|---|---|---|
| 49.7°N | 0 | | 10°S | 6,560 |
| 40°N | 1,069 | | 20°S | 7,658 |
| 30°N | 2,167 | | 30°S | 8,757 |
| 20°N | 3,266 | | 40°S | 9,855 |
| 10°N | 4,364 | | 49.7°S | 10,924 |
| **0°** | **5,462** | | | |

---

## 4. MEASURED COMPOSITION

| Class | Share of map |
|---|---|
| Ocean | 70.1% |
| Land | 29.5% |
| Ice | 0.4% |
| — forest | 2.9% |
| — sand/arid | 1.4% |
| — mountain | 5.3% |
| — grass/mixed | 21.1% |

**Land : ocean = 29.5 : 70.5.** Earth is 29 : 71. You hit the guide's most important global constraint almost exactly, without trying. Nothing to fix.

*(Caveat: this measures the visible map area only — 41% of the planet. The global ratio depends on what's in the unmapped 59%.)*

---

## 5. WHERE THE CHART FIGHTS THE PHYSICS

### FINDING 1 — The equatorial belt is under-forested ⚠️ *revised*
Rev 1 called this the biggest problem. Measurement refines it: the 10°N–10°S band is **mostly ocean** (16–29% land vs. the 29.5% map average), so part of the "missing jungle" is simply missing *land*. That's a legitimate planetary configuration — Earth's equator is Pacific-dominated too.

But the land that *is* there still reads wrong. The measured forest **minimum** sits at 8.3°S, in the wettest zone on the planet. Specifically:
- The southern peninsula of the north-west continent (labels 11 / 12) — grassland where it should be rainforest.
- **Pale sand at roughly 8°S on that peninsula's tip** — that's arid terrain inside the ITCZ. Climatically the most wrong thing on the map.
- Islands 20 and 21, and the northern tip of the eastern continent (294 / 27), should all be dense tropical forest.

### FINDING 2 — Ice at ±41.5° needs the seasonal reading ✓ decided
Permanent ice can't sit at 41.5° at 287 K. Confirmed reading: **winter sea-ice maximum**, advancing and retreating annually. Earth's pack ice reaches ~45°N in the Sea of Okhotsk, so this is defensible as drawn — and it hands you seasonal shipping lanes that open and close.

### FINDING 3 — The great grey circle ✓ decided
~800 mi across at label 30, sitting at 22–26°N. Far too large for a crater from a 1–3 mile shard (which yields 10–40 mi). Resolved as a **Silence blight zone** with the true crater as a small feature inside it.

### FINDING 4 — West and east coasts behave identically
At 30°N/S, west coasts need cold upwelling and coastal desert to the waterline (Atacama, Namib); east coasts at the same latitude need humid subtropical forest (SE China, SE Brazil). The chart doesn't distinguish them. Corrects in Layer 4 once ocean currents exist.

Encouragingly, the southern subtropics *already* show arid and forest peaks at the same latitude (29.8°S and 31.5°S) — which is exactly the desert-west / forest-east signature. It may already be half-right by instinct.

### FINDING 5 — Rain shadows not expressed
The long spines (301/302/305 north, 306/307 south) should show a hard wet/dry split, and **the wet side flips with latitude**: windward is **east** in the trade belt (0–30°), **west** in the westerlies (30–49.7°). Ranges crossing 30° should switch sides partway along — a detail that reads as expensively researched.

### FINDING 6 — Island groups are scatters, not arcs
Groups 13, 14, 20, 21 are diffuse clusters. Real archipelagos are linear volcanic arcs parallel to a trench, or hotspot chains with a visible age gradient (largest and active at one end, progressively smaller, older, more submerged along the trail). Cheap fix, high payoff.

---

## 6. CLIMATE FLAVOUR FROM YOUR NUMBERS

- **30-hour day → weaker Coriolis.** Cyclones spin up slowly, run broader and less tightly wound than Earth's; storm tracks straighter.
- **15-hour days and nights → strong diurnal heating.** Violent late-afternoon convection, powerful land/sea breezes, big day–night swings, harsher continental interiors than Earth at the same latitude.
- **ITCZ swings ±20°** (vs Earth's ±23.5°) → tighter tropical rain belts, marginally narrower monsoon zone.

---

## 7. PIPELINE

L0 planet ✅ · **L1 geometry + climate framework ✅** · L2 plate tectonics ⬜ · L3 topography ⬜ · L4 ocean currents ⬜ · L5 seasonal wind/pressure pairs ⬜ · L6 temperature + precipitation → **rainfall overlay** ⬜ · L7 Köppen → **climate overlay** ⬜ · L8 hydrology ⬜ · L9 biomes ⬜ · L10 geology/minerals → **mineral overlay** + Illiriac rule ⬜ · L11 reconcile the 26 nations against the corrected physical map ⬜

---

*Measurements from Cearoimap.jpg (16384×10924). Framework: references/madelinejames-worldbuilding-guide.md, references/artifexian-worldbuilding-reference.md. Constants: CEAROI_PLANETARY_REFERENCE.md.*
