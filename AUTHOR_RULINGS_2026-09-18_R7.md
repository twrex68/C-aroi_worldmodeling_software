# Author rulings R7 — mountain stamps, authored range circles, passes, valleys, hills

**Given 2026-09-18.** Supersedes the R3-era range/lone split and corrects an error introduced
earlier this session. Chain: R2 → R3 → R4 → R5 → R6 → R7.

---

## R7-1 — A mountain stamp is mountain, in full

The lower-slope colour change on a mountain stamp is **artistic only**. It does not mark hill or
rough country.

**This corrects an error made earlier in this session.** Polnaria's extraction had been changed
to classify mountains on non-warm ink, sending every stamp's warm lower slopes to hill. That
halved Polnaria's mountain share (12.7% → 5.9% of land) and double-counted the same pixels as
both mountain and hill. R3's original whole-stamp treatment was right.

## R7-2 — Ranges come from the author's red circles

The author circled every mountain range in red. The circled sheets are pixel-identical frames to
the hill-art extraction sources, so they overlay directly with no registration.

- A stamp **60% or more inside a circle** is part of that range.
- **Lone mountains** are uncircled, or touch **less than 40%** of a circled area.
- The farther a lone mountain is from a range, the more dramatically it rises from the
  surrounding plains or elevated country.

**This supersedes the old split**, which used a connected-blob area break (`LONE_PX`, 10,000 px
on LP) — an ink-area heuristic, not stamp counts or authored boundaries.

The 40–60% band is unruled. Components landing there are left unassigned and reported, never
silently forced. Measured across nine sheets: **exactly one** such component, so the thresholds
are clean in practice.

## R7-3 — Range character from the drawing

- A range means the mountains are **connected to each other by ridges and valleys**.
- **Dense stamps** mean closer ridges and fewer valleys.
- **Stamp size** sets maximum peak / ridge height.
- **Range width in stamps** sets relative size: two stamps wide is smaller than six wide.

## R7-4 — Gaps: passes and valleys

- A **complete separation in stamps is a pass.** Wide separations are **saddle passes** — broad
  transits of the range. Narrow ones are ordinary passes.
- Other passes exist but are **not resolvable at world/continent scale**; they are not invented.
- A gap that is **enclosed and does not pass through to non-mountain ground is a valley.** A
  large gap is a large valley.

Implemented exactly: a valley is `fill_holes(ink) & ~ink`; a pass is a genuine separation of the
range's ink into pieces, its width recovered by dilating until the pieces merge. The generous
margin of open ground the author left inside each hand-drawn circle is **not** a gap in the range
and is excluded from both tests.

## R7-5 — Hills inside ranges remain hills

Hill stamps enclosed in a range are still hills under hill rules. They mark where the true range
is **transitioning to rough country**.

## R7-6 — Roughness is a continuum, not a set of climate classes

"Foothills", "rough country" and "badlands" denote **varying degrees of roughness**, not distinct
geomorphic or climatic types. Roughness magnitude follows hill-stamp **size and density**.

This resolves an earlier proposal that would have deferred "badlands" to L7 aridity. No L6/L7
dependency is needed: the roughness comes from the stamps themselves, and the three words are
labels for bands along that single scale. Adjacency to a range still informs the label, since
hill country touching a range is the range's transition zone.

---

## Results, nine sheets

    sheet             ranges  members   lone  ambig  passes  valleys  width in stamps
    lp                    13       21    252      0       8        6  3.3-3.9 (islands 0.2-1.8)
    karas_guran            8       20     48      0      11        7  0.9-3.3
    alturasia              7       30     94      1      14       34  0.6-1.8
    arisca_ulthwain        5       21     74      0       8        7  0.1-3.7
    ela_tarem              5       12     77      0       4        4  0.2-2.1
    kethara                4        6     97      0       2        4  1.7-4.5
    kal_ushar              4        4     63      0       1        3  0.1-1.6
    kal_torith             3       83     13      0      61       75  3.8-4.7 (scale unreliable)
    sironia                2       27     23      0      17        9  1.2-2.2

51 ranges, 224 member components, 741 lone mountains, 1 ambiguous.

## Open items

1. **Maris has no circled sheet.** Nine of ten exist; `Maris Flat hill extent.png` has no
   "- ranges circled" version. Maris is unpartitioned.
2. **Polnaria has no circled sheet** either, so R6's eleventh sheet cannot be partitioned under
   R7 and still carries the superseded area-based split.
3. **Characteristic stamp size is unreliable on two sheets.** Measured from isolated components
   and normalised to ground scale, seven sheets agree closely at **124–174 km** across. Kal
   Torith reads 28 km and Sironia 69 km — and those two have much the smallest samples of
   isolated stamps (13 and 23 components). Since R7-3 keys peak height to stamp size, this must
   be settled before heights are assigned.
4. **Four circles contain almost no mountain ink** — LP r10 and r13, Kal Ushar r1 and r2, all at
   fill fraction 0.09–0.27 and under one stamp of ink. Either they circle stamps the extraction
   missed, or they mark intended rather than drawn ranges.

No heights have been assigned. This ruling establishes geometry only.
