# 16 — Authored terrain for the four world-only equatorial islands

Covers `scripts/c1_authored_islands_v1.py`. Authority: `AUTHOR_RULINGS_2026-09-18_R5.md` §R5-4
plus the author's direct terrain specification of 2026-09-18. Written with the script.

## Why this exists, and why it is unlike every other elevation in the build

R5-4 preserves world land that no detail sheet draws. Four such components survive the polar and
fringe filters, all in one equatorial archipelago at 1–9°S, 8–13°E, between LP's southern island
fringe and Arisca-Ulthwain's northern one. They enter the stitch with a land mask and no
elevation, because elevation comes from drawn sheets and no sheet draws them.

**This is the only elevation in the model that is authored rather than extracted.** Every file it
writes says so in its `_meta`. It must never be described as derived, and if a detail sheet for
these islands is drawn later it supersedes this outright.

## The specification

Author, verbatim in substance:

> For the three smaller ones make them relatively flat, with a few modest hills (avg height 100 m
> above sea level). For the largest put a large mountain (6500 m) in its center surrounded by
> rough hill land that tapers off to lower lying fertile plains — so a large lone mountain with a
> rough interior, and the surrounding area fertile broad plains.

## Governing construction

Terrain is a function of **normalised distance to the island's own coast**, `d = dist/dist.max()`,
so the construction is resolution-independent and regenerable at the Phase C stitch resolution.
Islands are generated in a local equirectangular frame at `--km-per-px` (default 4.0 km), with
longitude spacing cosine-corrected for latitude, then block-averaged to the world grid.

    zone      range              elevation
    plains    d < 0.45           0 -> 120 m linear, low relief
    hills     0.45 <= d < 0.88   120 -> 700 m linear, roughness ramped in
    core      d >= 0.88          700 m plateau, roughness at full amplitude
    summit    radial             cone of exponent 1.6 over 90 km, summit exactly 6,500 m

The summit sits at the **pole of inaccessibility** — the land point furthest from the coast. For
an irregular shape that is what "its centre" means, and unlike a bounding-box centre it is stable
under change of resolution.

The cone is scaled by `(PEAK_M - h[summit])`, not added as relief. The author's 6,500 m is an
elevation above sea level; a first version added the cone on top of the 700 m hill core and
produced a 7,341 m summit, which is wrong and was corrected before review.

## Constants

| constant | value | basis | sensitivity |
|---|---|---|---|
| `PEAK_M` | 6,500 m | author-specified | none; it is the specification |
| `PEAK_RADIUS_KM` | 90 km | 7.2% mean slope — between Kilimanjaro (5,895 m / ~40 km, 15%) and Mauna Loa (4,170 m / ~100 km, 4%). Reads as a large massif rather than a spire or a shield. | wide: 60 km gives a steep horn, 140 km a broad dome. Visual choice, no physics fixes it |
| `PLAINS_TO` | 0.45 | "surrounding area fertile broad plains" — plains must dominate the coastal half | ±0.1 changes the plain/hill area split by roughly ±15% of island area |
| `HILLS_TO` | 0.88 | leaves a rough core for the mountain to rise from | low |
| `PLAINS_TOP_M` | 120 m | "lower lying"; keeps the plains genuinely low and floodable | low |
| `HILLS_TOP_M` | 700 m | "rough hill land", clearly above plains and clearly below the peak | moderate; sets the tan belt's extent |
| `HILL_ROUGH_M` | 260 m (1σ) | supplies "rough" as texture rather than as mean height | moderate |
| `PLAIN_ROUGH_M` | 22 m (1σ) | keeps plains broad and smooth | low |
| `SMALL_MEAN_M` | 100 m | author-specified | none |
| `SMALL_HILL_M` | 250 m | "a few modest hills" — visible against a 100 m mean, not mountains | low |
| `SMALL_ROUGH_KM` | 55 km | **must be well under each island's span.** At the first value tried, 180 km, the noise averaged to a single dome across islands only ~150 km across and they rendered dead flat. At 55 km the smallest carry 2–3 hills and the 73-cell island about 6. | high — this is the constant that decides whether "a few modest hills" exists at all |
| `SEED` | 20260918 | fixed for reproducibility | none |
| coastal taper | 45 km | falls terrain to sea level at the shore | low |

The three smaller islands are rescaled after the coastal taper so their land mean is exactly the
specified 100 m; the taper would otherwise pull it to roughly 80 m.

## Achieved

    component  cells   role     lat     lon   mean m   p95 m    max m
          414    237  large    -5.4    13.2    166.2   561.7   6500.0
          436     73  small    -9.3     8.6    100.0   217.7    298.3
          416     11  small    -1.2     8.5    100.0   184.7    197.4
          422     11  small    -3.0     8.1    100.0   215.0    249.9

Summit exactly 6,500 m; all three smaller means exactly 100 m. Nothing exceeds the author-locked
8,424 m ceiling. Review render: `_ISLANDS_REVIEW.png`.

## Limitations

- **Coastlines are world-grid blocky.** The island masks come from the 481×1024 world mask, the
  only source that draws them, so their outlines carry that resolution however finely the interior
  is generated. Generating at 4 km/px does not refine the coast. Only a drawn detail sheet would.
- **"Fertile" is not delivered here and cannot be.** This track delivers elevation. Fertility
  follows from L6 precipitation, L7 climate and L8 hydrology, and ultimately from the setting
  track. What is delivered is the physical precondition the author described: broad, low-lying,
  low-relief coastal plain. If L6/L7 later make this archipelago arid, that is a real result and
  the plains are not fertile, and that conflict should be raised rather than papered over.
- **No tectonic story.** A lone 6,500 m peak on an oceanic island implies a hotspot or a volcanic
  edifice; L2 has not been asked whether one belongs at 5°S 13°E. Flagged for the tectonics pass.
- The construction is radial. Real islands have structural grain — ridge lines, drainage
  asymmetry — that a distance-to-coast function cannot produce. Acceptable at this scale for
  islands of 11–237 world cells; not acceptable were these continental.

## Reproducibility

    python v3_new_world/modeling/scripts/c1_authored_islands_v1.py [--km-per-px 4.0] [--output DIR]

Outputs per island: `island_<id>_native_elev.npy`, `island_<id>_native_mask.npy`; plus
`islands_world_elev.npy` on the 481×1024 grid and `islands.json` carrying every constant, the
seed and the achieved statistics. Deterministic under the fixed seed. Runtime a few seconds.

## Not established by this work

No placement is adopted. These islands' terrain is a proposal pending the author's visual review,
and depends on the R5-4 preservation decision remaining in force.
