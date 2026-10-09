# v14 Northern Seas — Result

**Scripts**: `build_north_v14.py`, `build_north_v14b.py`, `build_bathy_v14_full.py`, `l4_ocean_v14_islands.py`, `l4_thermocline_v14.py`, `sst_overturning_v14.py`, `render_v14.py`
**Date**: 2026-09-14

---

## 1. Headline

**P1+P2 works. P3 is not needed.** Adding the island arcs bought +0.1 to +0.3 °C and nothing more, because the binding constraint is the *overflow* (rotating hydraulic control caps one channel near 4.2 Sv whatever the sill depth), not the trapping.

What did boost was **giving each coast group its own compact sea** — warming goes as Q/A, so each new sea adds an overflow channel *and* shrinks the area it has to warm.

The four northern coasts move from Labrador-like to Norway-like. Nothing breaks the surface: the shallowest new crest is 427 m down and the drawn map is unchanged.

## 2. What was built — `g9_bathy_v14`

| element | geometry | crest |
|---|---|---|
| polar ring | right around the ocean at 56°N | −600 m |
| Marisian Sea | 35–115°E, mouth 45–75°E | mouth −427 m |
| Torithic Sea | 180–250°E, mouth 200–230°E | mouth −427 m |
| Sironian Sea | 310–30°E, mouth 330–355°E | mouth −427 m |
| meridional walls | 56°N to the pole at each sea's edges | −600 m |

743,771 ocean cells changed (7.8% of ocean). Deepest point unchanged at −10,611 m.

The two basins run in **parallel**, not in series: each sea opens directly to the world ocean over its own mouth, so each draws undiluted 8.1 °C inflow. Building the P2 sea *inside* the P1 ring would have fed it water the outer basin had already cooled.

## 3. The variant scan

| variant | Marisian | outer | worst coast |
|---|---|---|---|
| P1+P2, ring 54°N, walls 25/125°E | 9.5 M sq mi, +5.4 | 30.2 M sq mi, +1.7 | +1.5 |
| P1+P2, ring 58°N, walls 35/115°E | 6.6 M sq mi, +8.0 | 26.7 M sq mi, +2.0 | +1.6 |
| P1+P2, ring 60°N (tightest) | 5.9 M sq mi, +9.0 | 24.2 M sq mi, +2.2 | +1.6 |
| **three seas, ring 56°N** | **6.9 / 6.2 / 6.7 M sq mi** | 15.7 M sq mi, +3.3 | **+6.7** |
| three seas + island arcs | 6.9 / 5.6 / 6.3 | 13.9, +3.8 | +6.9 |

Note the trap in row 3: tightening the basin raises the *basin-mean* warming to +9.0 but **lowers** the coastal figures, because a ring at 60°N cuts L/P's north fjord coast (which tops out at 59.3°N) outside the sea entirely. Basin-mean and coastal warming are not the same objective.

## 4. Results at the four coasts

| coast | v13 SST | **v14 SST** | change | v14 winter |
|---|---|---|---|---|
| L/P north fjord | +3.99 | **+6.71** | +2.71 | +1.85 |
| Maris | −0.27 | **+4.87** | +5.14 | +0.01 |
| Sironia | +1.33 | **+6.16** | +4.83 | +1.30 |
| Kal Torith | −1.20 | **+4.35** | +5.55 | −0.51 |

**Earth reference**: Norwegian Sea coast 60–70°N runs 5–8 °C annual, 3–6 °C winter. Labrador coast at the same latitude with no drift runs 0–2 °C annual, −1.8 °C winter.

v13's coasts sat squarely in the Labrador range. v14's sit at the cold end of the Norwegian range — **northern Norway rather than Bergen**, which is a genuine Scandinavian maritime climate.

Per-sea overturning: 9.4–9.5 Sv circulating each, 18.5–20.3 W/m², g' = 0.0050 m/s².

## 5. A metric that went degenerate — read this before comparing to canon

Measured the way canon phrases it — **coastal SST minus the zonal mean at the same latitude** — the four coasts read only **+0.02 to +1.82 °C**, against canon's +10 to +15.

That is not a failure of the geography. It is the metric collapsing. Earth quotes Norway's anomaly against the zonal mean because most of that latitude band — Labrador, Siberia, the North Pacific — is *cold*, so the zonal mean is a cold reference. On v14 all three northern seas are warmed together, so the zonal mean rises with the coasts and the anomaly cancels.

Two honest readings, and the choice is authorial:

- **If the goal is warm northern coasts** (the stated goal), v14 succeeds: absolute coastal SST is Norway-like and the gain over baseline is +2.7 to +5.6 °C.
- **If canon's "+10 to +15 °C above the zonal mean" is to be met literally**, only *one* sea can be warmed — a true Atlantic analogue, with one warm coast and three cold ones. That directly contradicts warming as much of the north as possible.

**Recommendation**: keep the three seas and restate canon's figure in absolute terms — "northern coasts run 4 to 7 °C annual, comparable to northern Norway" — rather than as a zonal anomaly, which on this world no longer measures what it measures on Earth.

## 6. Cost side, stated plainly

1. **A new abyssal water mass.** Four enclosed basins (three seas + the unwalled remainder) with restricted deep exchange. Their deep water becomes old and oxygen-poor. Interesting for worldbuilding; a new thing to stay consistent about.
2. **The walls want a tectonic story.** Meridional ridges running from 56°N to the pole are a large structure. They need a plate-boundary or hotspot-track explanation in the geology document.
3. **The N subpolar gyre fell** from 140 to 129 Sv — the ridges add form drag. ACC unaffected at 230 Sv (canon 232).
4. **Sector edges are sharp.** The overturning warming is applied basin-uniform, so the figure shows hard blocks at the sector boundaries. Physically the inflow would warm the drift-facing shore more and the far side less. Cosmetic in the numbers, visible in the map — worth smoothing before this feeds L6/L7.
5. **Still no salinity.** Density driving the overflow is temperature-only.

## 7. Next

The v14 bathymetry is the new baseline. L6 precipitation, L7 Köppen and the habitability figures all need re-running on it — the northern shields will shift D-class boundaries substantially, and canon's current D65/D52/D44 split for Sironia/Kal Torith/Maris will change.
