# Cëaroi v3 — L2 Tectonic Interpretation

**2026-09-16.** Plate/orogeny interpretation from the assembled mountain belts.

## Canon basis (corrected 2026-09-16, Tyler)
Cëaroi's orogeny is **dominantly collisional/compressional**. Volcanoes and
hotspots **exist in LOW amounts** (the old "no volcanoes" reading is retired) —
a few subduction volcanic arcs and a few hotspot chains, not excessive.

## Method
Belts = connected mountain-range components on the faithful hires composite (1024×481).
For each: size, centroid lat/lon, median distance to coast, elongation. Classification:
- **Collision / compressional (default, tall):** the dominant class — all substantial
  belts. These are the tallest ranges (up to the 8,011 m ceiling for the biggest, e.g.
  the Lishan–Palantine colliding heartland).
- **Volcanic subduction arc (few):** coastal (coast <4.5 px), linear (elongation >1.7),
  sizable belts. First pass found **2** (Kethara's north coast, ~lat 58–73°N / lon 251–264°E).
- **Hotspot chains (few):** isolated volcanic centers — **placement is a creative canon
  call, NOT reliably automatable.** The auto-picker grabbed interior collision fragments
  (near the Riftlands, on Karas Guran) which are NOT valid hotspots. AWAITING Tyler's
  hotspot locations (or approval of proposed ocean/island sites).

## Result (first pass)
35 significant belts: 30 collision, 2 volcanic arcs, 3 (invalid) hotspot auto-picks.
Full belt list in `l2_tectonics.json`; type raster in `l2_type.npy` (1 collision / 2 arc / 3 hotspot).

## For L3 heights
Height = relative stamp-intensity (magnitude) scaled to the 8,011 m ceiling, with:
- collision sutures highest (heartland belts near ceiling),
- northern fjord/dissected ranges LOW (Tyler's stamp-size ordering),
- volcanic arcs high with volcanic character; hotspots isolated moderate peaks.

## Open (Tyler)
- Confirm/adjust the 2 volcanic arcs (want more? different coasts?).
- Place the few hotspots (creative call).
