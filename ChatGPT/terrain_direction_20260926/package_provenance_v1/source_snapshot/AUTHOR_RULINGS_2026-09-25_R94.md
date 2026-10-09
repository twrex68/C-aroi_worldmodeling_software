# Author ruling R94 (2026-09-25, S12): the fjord coasts — Scandinavian texture on a raised fjord upland

Recorded by the integrator (S12, Opus). Chain: … R92 → R93 → **R94**.

## The author, verbatim

> *"for the fjord family look at the three images labeled scandinavia in ...\Review\3rd party Reference images\topography
> and bathymetry. give fjord marke coasts that level of texture and detail."*

> *"the rest is looking good"*

> *"raise heights across fjords to an average of 2000m with heights of 2500m in the center, tapering to 1500m with
> heights of 2000m a third of the way into the east and west of the fjords, then down to an average of 700m with
> heights of 1000m at the east and west side. then carve the fjords and rough geography into that uplift."*

## The references

`scandinavia 1.jpg`, `scandinavia 2.jpg`, `scandinavia 3.jpg` show western Norway:
- a continuous high upland cut by a dense, interconnected network of deep, branching, U-shaped troughs, many
  reaching the sea;
- blocky plateau remnants between the troughs;
- ice-scoured, knobby texture everywhere;
- an intricately indented coast.

Integrator's measurement from the ETOPO 2022 Norway window (59.5–64°N, 4.5–10.5°E). Median elevation by distance to
the nearest water:

| distance | 0–2 km | 2–5 km | 5–10 km | 10–20 km | 20–40 km | 40–80 km | 80–160 km |
|---|---|---|---|---|---|---|---|
| median | 110 m | 427 m | 653 m | 914 m | 1,165 m | 1,038 m | 902 m |

## R94-1 — The fjord-upland heights

Why the plains must rise: in LP's drawn fjord-coast districts, 89% of the land is plain at record heights of about
85–160 m. The Scandinavian texture needs an upland to carve.

The upland heights follow the position t along the fjord region's east–west extent (t = 0 at the centre, |t| = 1 at
the east and west ends):

| position | average (mean elevation) | heights (high points) |
|---|---|---|
| centre (t = 0) | 2,000 m | 2,500 m |
| a third of the way out (\|t\| = 1/3) | 1,500 m | 2,000 m |
| the east and west ends (\|t\| = 1) | 700 m | 1,000 m |

Between these points the profile is interpolated smoothly (monotone, no overshoot).

*(integrator's reading, to be confirmed on the plate)* "A third of the way into the east and west" is read as a third
of the way from the centre to each end. The alternative reading, a third of the way in from each end (|t| = 2/3),
would give a broader high centre.

## R94-2 — How it is built *(impl, Stage C v9 / driver v10 / Stage E v2)*

**The fjord upland** is the land of the fjord-coast districts (the district loader's D15, the class-8 blocks). On LP
this is the full northern-coast fjordland of R31. Kethara's confirmed fjord zone (R90-3) takes the same rule at the
rollout.

**Stage C v9** marks the upland cells and gives them their fields:
- **Uplift:** a Norway-profile coastal ramp from the water's edge, fitted to the ETOPO table above. It is shaped by
  seeded noise, and the drawn stamps (lones and hills) are boosted so they become the massifs and high points.
- **Inland taper:** the upland fades out over 100 km toward non-fjord districts.
- **Carving:** the fjord family's (channel-initiation area, diffusion, erodibility).
- **Targets:** the mean and peak profiles above.

**Driver v10** handles the heights:
- It grows the upland with the mountains, then scales it band by band along the east–west axis. Each band's mean meets
  the ruled average; the high points are brought smoothly under the ruled heights (a soft knee, so no flat tops).
- A lone whose recorded summit exceeds the local height keeps its recorded summit (the author's tier heights). A lone
  below the local height becomes part of the upland massif and keeps one summit.
- Large tiles checkpoint every 50 steps, so the long fjordland tile survives host crashes. The chunked run is exactly
  equivalent to an unbroken one.

**Stage E v2** carves the fjords with the fjord-family trough set. The troughs cut through the upland down to the
drawn fjords and the sea, with overdeepened and U-shaped cross-sections; the basins stay infilled (R93-2). The trough
geometry is chosen on a prototype plate beside the Scandinavia references and the Norway window.

## R94-3 — Consequences declared

- **Climate inputs.** The northern LP fjordland rises by roughly 0.6–1.9 km, so the climate inputs change there
  (colder, more orographic precipitation, more snow). Climate pass 3 and the glaciation work (R93-2) will read the new
  heights.
- **Water is unchanged.** The coastline and the drawn fjords (water) are unchanged, as the drawing decides water.
