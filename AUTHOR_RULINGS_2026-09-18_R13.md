# Author ruling R13 — two LP fjords are open to the ocean

**Given 2026-09-19.** A targeted data override. Chain: ... R11 -> R12 -> R13.

## Ruling

The author circled two northern water bodies on Lishan-Palantine in
`Review/l+P fjord circles.png` and ruled: *"two fjords you made lakes, dont change rules, just
set those two as open to the ocean."*

**The R12 lake rules are unchanged.** This is an override of two identified bodies, not a change
to how lakes are classified or levelled anywhere.

## Identification

The annotation is drawn in YELLOW on the v10 LP height render, not on the source art, and the
file is cropped relative to that render (1609x1483 against 1639x1515). Marks were therefore
matched by **proportional position within the land bounding box**, which survives crop and
rescale, rather than by assuming a pixel mapping.

Both loops resolve unambiguously:

    loop 1 (5,502 px interior)  ->  LP lake body 1, centroid 5 px away
    loop 3 (3,544 px interior)  ->  LP lake body 2, centroid 35 px away

Override mask: `intermediates/rf1/lp_fjord_override.npz`, 67,382 px.

## Effect

Those cells are removed from both the lake mask and the land mask, so they become open sea at
0 m. LP goes from 7 lake bodies to 5, and lake cells from 1,492,221 to 1,431,224.

The surviving bodies keep their R12 levels, each 35 m below its own surrounding land mean:

    body  1  1,270,858 px   land mean 112.1   surface 77.1   (Carrand Sea)
    body  2     53,024 px   land mean 105.8   surface 70.8
    body  3     50,897 px   land mean 111.7   surface 76.7
    body  4     48,939 px   land mean 122.7   surface 87.7
    body  5      7,506 px   land mean 109.0   surface 74.0

## Note for later

This also explains an observation flagged under R12: every LP water body sat close to the ocean
coast. Two of them were fjords, which is exactly where that proximity comes from. The remaining
five still reach near the coast and were sealed by the R12 sill; whether any of those is also a
fjord has not been asked.

The override is applied per sheet by the presence of `<slug>_fjord_override.npz`. Only LP has
one. Adding a file for another sheet applies the same treatment there with no code change.
