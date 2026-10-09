# Cëaroi — Polar Sheets: Fit, Rotation, and Proposed Orogeny

**Deliverables:** `CEAROI_L5_north_polar_orogeny.png` · `CEAROI_L5_south_polar_orogeny.png` (6,000 × 6,000 each) · `o_orogeny.json` (the axes as lat/lon **and** as pixel coordinates on your 8192 sheets, so they can be traced directly)

---

## 1. The sheets fit exactly

Both exports are **8,192 × 8,192** — precisely the 45 × 45 cell option, cap inscribed, no overlap. Pole at pixel (4096, 4096), rim radius 4096 px = 22.5 cells = 38.57° of colatitude = the 51.43° join. Nothing needed adjusting.

**What you drew, measured:**

| | North | South |
|---|---|---|
| Land on the cap disc | 8.5% | 24.8% |
| Landmasses | 3 large + 4 small | 1 continent + 2 islands |
| Reach | rim (51.4°N) inward to **69–77°N** | pole outward to **63°S** |
| Latitude circle **blocked**? | **52–75°N: yes.** Open above 80° | 52–55°S: **open.** Blocked 60°S inward |

That is exactly the configuration the Norway question needed, and you drew it without being told the criterion:

- **The Boreal Circumpolar Current is abolished.** Land now closes every latitude circle from 52° to 75°N, so the 129 Sv northern circumpolar flow from Layer 4 no longer exists. The northern hemisphere becomes Earth-like — subpolar gyres instead of a zonal conveyor.
- **The Austral Circumpolar Current survives**, because you left 52–55°S open. It is now pinched into a narrower channel, so it becomes a jet rather than a broad drift.

About 8% of the drawn northern land falls in the sheet corners, outside the inscribed circle. That ground lies equatorward of 51.43°, where the main sheets already show open sea, so it is clipped.

---

## 2. The climate retune

Global mean raised from 12.79 °C to **13.80 °C — exactly 1.2 °C below Earth**, two equivalent ways:

| | Change | |
|---|---|---|
| **A — greenhouse** *(recommended)* | 2.156 → **2.187** (+1.4%) | albedo unchanged at 0.31506 |
| B — albedo | 0.31506 → 0.30533 (−0.97 pts) | greenhouse unchanged |

A is easier to defend: this world is 73% ocean against Earth's 71% and carries 965 ppm CO₂ against Earth's 420, so a greenhouse factor slightly above the sheet's own arithmetic is expected rather than fudged.

**The profile shifts up 1.01 °C throughout.** New reference: `T = 20.62 − 15.826 sin²φ − 7.327 sin⁴φ`

| Lat | 0° | 20° | 30° | 40° | 50° | 60° | 70° | 80° | 90° |
|---|---|---|---|---|---|---|---|---|---|
| °C | 20.6 | 18.7 | 16.2 | 12.8 | 8.8 | 4.6 | 0.9 | −1.6 | −2.5 |

One consequence is out of proportion to the 1 °C: **the 0 °C isotherm moves from 68.2° to 73.1°**, and −2 °C from 75.9° to 82.4°. High latitudes are flat in this profile, so a small warming walks the freezing line a long way poleward — and it is what makes the new polar land habitable at all. It also breaks the tidy coincidence in rev 3 where the freezing line and the 69° polar circle sat on top of each other.

---

## 3. Rotation: I searched it properly, and it does not matter

Rotation cannot change latitude, area, or whether a circle is blocked — those belong to the drawing. What it changes is where the new land sits relative to the warm currents. So it has to be judged through the ocean, not from geometry.

**144 candidate rotations** (every 5°, both handednesses), each one a complete re-solve of the chain: wind → barotropic streamfunction with the island rule → surface currents → SST anomaly → maritime air temperature over land → habitable area.

| Metric | Range across all 144 | Spread |
|---|---|---|
| Total habitable land | 120.51 – 120.67 M sq mi | **0.16** |
| Habitable land on the caps | 7.96 – 8.12 M sq mi | 0.16 |
| Mean SST anomaly of the sea touching the new northern coasts | −0.43 to **−0.26 °C** | 0.17 |

**Rotation is worth one part in 750.** And look at the third row: at *every* rotation, in *both* handednesses, the sea washing the new northern coasts is **colder than its own zonal mean**. There is no warm spot to aim the land at, because in a wind-driven ocean no warm water reaches past about 55°N at all. The subtropical gyre stops there; the subpolar gyre's western limb is cold (a Labrador); and the westerlies drive Ekman transport equatorward across the whole band.

That is the real finding, and it is worth more than the rotation answer: **a wind-driven ocean gives you a Scotland. Norway needs overturning.** See §5.

---

## 4. Recommended rotations, chosen on physics rather than area

**North: 105°, as drawn.** It wins all three metrics, marginally — but it also has the only clean physical story on the board. At 105° the largest west-facing shield lands at **lon 78–109°**, and the Palantine Current dies at lon 69–74 with its drift running east along 45–52°N. The shield's west coast sits directly downstream. If an overturning limb is ever added, that is the coast it reaches first. Rotations 95°, 125° and 130° tie on area if you prefer one of those for artistic reasons.

At 105° the northern land falls out as:

| Shield | Longitude | Latitude | Area | Role |
|---|---|---|---|---|
| **Kaldvik** | 78–109° | 51.5–69.2°N | 1.80 M sq mi | the Norway — downstream of the Palantine drift |
| **Boreal** | 196–227° | 51.5–72.1°N | 2.08 M sq mi | the largest; the Alaska coast on its southwest |
| **Western** | 0–22° | 51.5–70.0°N | 1.64 M sq mi | the far side of the new northern sea |
| high-Arctic island | 335–360° | 65.9–76.6°N | 0.52 M sq mi | a Svalbard |
| small shield | 347–360° | 52.3–63.4°N | 0.69 M sq mi | wholly west-facing |

**South: 315°, as drawn.** Habitability is flat here — the continent is ice at every rotation — so the choice goes to a better criterion, and one is available. At 315° the polar continent's northward tip and the mapped southern continent close to within **939 miles at longitude 38.5°**. Earth's Drake Passage is 500 miles. That gives you a named strait, an ACC squeezed into a genuine jet, the one plausible crossing to the ice, and every consequence that follows — the worst seas on the planet, and the reason nobody rounds it lightly. The widest alternatives open the gap to 2,400 miles and throw all of that away.

---

## 5. The proposed orogeny

Ten features, sited to do specific jobs rather than to decorate. Each is in `o_orogeny.json` as both lat/lon and 8192-sheet pixel coordinates.

### North sheet

| Feature | Type | Height | What it is for |
|---|---|---|---|
| **Kaldvik Range** | ancient suture, non-volcanic | 4,000–6,500 ft | Along the west coast of the Kaldvik shield, 40–80 mi inland. The northward continuation of the Lishan–Palantine collision — rounded, deeply dissected, plateau icefields, no volcanoes. **This is the range that cuts the fjords**, and it puts a rain shadow over the interior behind it, which is where the Siberia goes. |
| **Boreal Arc** | active volcanic arc | 9,000–14,000 ft | Southwest coast of the Boreal shield, 52–61°N, on the B7 Boreal Trench where the Boreal plate subducts south. Stratovolcanoes at the waterline. At this height the snow line (≈5,700 ft) is far below the peaks, so **glaciers reach tidewater** — the Alaska panhandle. |
| **Rift Shoulder** | rift-flank uplift | 3,000–5,000 ft | East flank of the western shield, marking where it tore from Kaldvik as the northern sea opened. Wet ocean-facing west, sheltered east. |
| **Ice Dome** | permanent icecap | 3,000–6,000 ft | The high-Arctic island. Not a range — a single ice-capped dome. |
| **The Sill** | **submarine**, not a mountain | crest 1,500–2,500 ft **below** sea level | See below. |

### The Sill is the whole game

A shallow ridge across the mouth of the new northern sea, running from the western shield's southeast corner to Kaldvik's southwest corner along about 52°N.

It does not appear on a surface map at all, and it is the single highest-leverage feature on either sheet. A sill lets warm salty surface water in while trapping the cold dense water that forms behind it. That is the geometry that produces deep-water formation, and deep-water formation is what drags an overturning limb north behind it. Earth's version is the Greenland–Scotland Ridge, and it is the reason Bergen is +7.6 °C at 60°N instead of frozen.

**Without it, §3 stands: every northern coast runs colder than its zonal mean.** With it, the Kaldvik coast gets the +4 °C it needs — and unlike Earth, +4 °C is *all* it needs, because Cëaroi's equator-to-60° gradient is 16 °C against Earth's 26 °C. Earth's North Atlantic Drift has to supply +10 to +15. You need less than half that.

### South sheet

| Feature | Type | Height | What it is for |
|---|---|---|---|
| **Transpolar Spine** | ancient suture | 8,000–12,000 ft | Runs clean across the continent, dividing a high cratonic interior from a lower marine-based sector whose bed lies below sea level. The line that decides which half survives a warm epoch. |
| **Peninsula Spine** | relict arc, extinct | 5,000–9,000 ft | Down the northward peninsula. **The only ground on the sheet with any prospect of a summer thaw** — so every sealing station, whaling camp and wintering post goes here. |
| **Great Escarpment** | rifted passive margin | 3,000–7,000 ft | Layer 2 has the Austral plate subducting *north* under the mapped continents, which makes this a trailing edge with no subduction of its own — so an escarpment, not an arc. Outlet glaciers breach it and feed the ice shelves. |
| **Far Escarpment** | rifted passive margin | 2,500–5,500 ft | The matching flank, lower and deeper in ice. |
| **Channel Island Ridge** | glaciated ridge | 5,000–8,000 ft | The island standing in the circumpolar current — permanently wet, glaciers to the sea, no trees. South Georgia. |

**Note there is no volcanic arc on the south sheet.** That is deliberate and it follows from your own Layer 2: the Austral plate subducts north, so the polar continent is the trailing edge. An Erebus would need a boundary you have not drawn.

---

## 6. What the world now totals

| | |
|---|---|
| Surface area | 536.2 M sq mi |
| Total land | **146.8 M sq mi = 27.4%** (was 138.5 before the caps were drawn) |
| Habitable land | **120.7 M sq mi**, of which 8.1 comes from the new polar sheets |

The habitable figure has risen from the 111.7 I gave earlier for two reasons: the +1 °C retune walked the freezing line from 68.2° to 73.1°, and the drawn polar continents are larger than the placeholders they replaced.

**The same caveat still applies, and it is large.** Only 2.2% of your land is drawn as desert; Earth's arid and semi-arid ground is about 33% of land. When Layer 7 generates the real Köppen B zones from wind and rainfall, expect 20–30% of land to come out arid, which pulls habitable land down to roughly **90–100 M sq mi**. Treat 120.7 as the ceiling, not the estimate.

---

## 7. Open items

1. **Do you want the Sill?** It is the difference between a Scotland and a Norway on the Kaldvik coast, and it costs nothing on a surface map.
2. **Rotations to confirm**: north 105°, south 315°, both as drawn. Both are recommendations, and the north is nearly free — 95°, 125° and 130° tie.
3. **Handedness**: I have used the geographically standard projection for both sheets. Mirrored versions scored very slightly worse and would flip the chirality of every landmass you drew.
4. Once you have drawn the ranges, Layers 3 and 4 should both be re-run against the finished caps — about fifteen minutes.
