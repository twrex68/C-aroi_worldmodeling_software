# Lishan / Palantine freshwater system — canon record

**Source: author's markings on `Lishan and Palantine expanded - multiple lakes no grid, markings.png`,
stated 2026-09-14.** Positions below were read from that sheet by colour and converted through the
v11 L/P registration (`modeling/derivations/08_v11_registration_and_warp.md`).

> "all red circled bodies are FRESH WATER lakes. the yellow lines show directions of drainage.
> 4 drains into 1 which is the carrand sea, a freshwater sea fed by glaciers in the surrounding
> mountain ranges and snow melt. the black line in the northern part shows where the carrand sea
> and the three large freshwater great lakes connected to it connects to the ocean over a series
> of falls, the south western side of the line is fresh water the north eastern is brackish going
> to sea. ignore the orange, black and white circles they were used as triangulation points prior.
> Lakes 2-6 do not yet have canonical names"

## The system

| Feature | Position | Area (v11a) | Status |
|---|---|---|---|
| **Carrand Sea** (lake 1) | centre 29.6°N 45.6°E; extent 21.8–37.6°N, 36.4–55.5°E | — | freshwater sea, fed by glaciers in the surrounding ranges and by snowmelt |
| **Northern great lakes** (three) | 39.4–48.8°N, 34.6–49.7°E | — | connected to the Carrand; **one hydrological body with it** |
| Carrand + great lakes, combined | | **1.69 M sq mi** | single connected freshwater body (id 181) |
| **Lake 4** | centre 32.8°N 27.4°E | 0.068 M sq mi | freshwater; **drains east into the Carrand** |
| **Lake 5** | centre 13.7°N 47.6°E | 0.059 M sq mi | freshwater; drains south |
| **Lake 6** | centre 35.9°N 72.7°E | 0.068 M sq mi | freshwater; drains south |
| **The falls** | 41.5–44.3°N, 51.9–53.1°E | — | the freshwater system's outlet to the ocean, a series of falls. **South-west of the line: fresh. North-east: brackish, then sea.** |

Total classified freshwater: **1.886 M sq mi**.

Lakes 2–6 have no canonical names yet. There is no lake numbered 2 visible on the sheet.

Drainage directions (yellow lines, as measured):

| Line | Extent | Reading |
|---|---|---|
| lake 4 → Carrand | 32.6–36.1°N, 28.8–37.0°E | eastward into the Carrand |
| great lakes → Carrand / falls | 37.0–43.0°N, 46.1–51.9°E | the northern connection |
| lake 5 outflow | 8.2–12.4°N, 46.7–47.2°E | southward |
| lake 6 outflow | 30.4–34.9°N, 74.9–76.4°E | southward |

Ignored per the author: the **orange circle** (13.2°N 17.0°E), the **black circle** (14.3°N 66.6°E)
and the **white circle** — prior triangulation marks. The **black *line*** at 41.5–44.3°N /
51.9–53.1°E is the falls and is canon.

## Why this matters to the model

This resolves the open question in `COAST_AUDIT_2026-09-14.md` §8.4. The Carrand is **neither**
a trapped basin (as `02_geology_and_tectonics_REFRESHER.md` says: *"Carrand Sea in trapped basin"*)
**nor** a marine gulf (as a naive reading of the revised art suggests). It is a **freshwater sea
standing above sea level whose outlet is a fall line** — which is exactly why the revised art draws
it connected to the ocean while canon calls it closed. Both descriptions were partly right.

Consequences:

1. **L4 must not treat it as ocean.** ~1.7 M sq mi of fresh water inside Palantine would otherwise
   enter the ocean solver as a marine basin. `g9_water_class_v11a.npz` separates it.
2. **L8 drainage runs *into* it, and out of it only over the falls.** Lake 4 drains east into the
   Carrand; the whole system exits north-east through 41.5–44.3°N / 51.9–53.1°E.
3. **It is fed by glacier and snowmelt**, so its level and extent are sensitive to the L5 polar /
   ice-line result — a feedback L3 and L8 should carry.
4. **A brackish reach exists** north-east of the falls before full ocean salinity. Flagged for the
   ocean-chemistry layer; not modelled yet.
5. **CORRECTION — canon already said all of this, and v11a is UNDER canon, not over.**
   `canon_final/02_geology_and_tectonics_REFRESHER.md` "Landmarks" already records:
   *"Carrand Sea (**~1.87 M sq mi**, Lishan-Palantine collision basin; **freshwater** (author-confirmed);
   avg 700 m / max 1,500 m; **drains N via mile-wide falls**; area +88% in v3 border re-analysis — flagged)"*
   and *"Two northern great lakes (W+E freshwater, combined **~0.36 M sq mi**, avg 500 m / max 1,000 m,
   split by a mtn isthmus, **on the Carrand→ocean staircase**)"*.

   So freshwater, the falls and the staircase were all already canon; the 1.52 M figure quoted in the
   session-2 handoff is stale. Two live discrepancies remain:

   | | canon | v11a | gap |
   |---|---|---|---|
   | Carrand alone | 1.87 M sq mi | — | — |
   | northern great lakes | 0.36 M sq mi (**two**) | — | — |
   | combined system | **2.23 M sq mi** | **1.69 M sq mi** | **−24%** |

   - **The mask is ~24% short of canon's combined figure.** Either the revised art draws the system
     smaller than v3 did, or the extraction is losing shallow margins. Needs a ruling.
   - **Canon says TWO northern great lakes; the author's 2026-09-14 statement says THREE.** The newer
     statement governs under canon precedence §4, so `02_geology_and_tectonics_REFRESHER.md` needs
     updating — and the depth figures (avg 500 m / max 1,000 m) may need a third entry.

## Mask encoding

`reference/data-archive/v12/g9_water_class_v11a.npz`, field `cls`:

```
0 = land          4,263,186 cells
1 = ocean         9,480,594
2 = freshwater       37,189   (1.886 M sq mi)
3 = falls reach         281   (brackish, the cut line itself)
```
