# 18 — L3 heights from the authored range partition (R7/R8/R9)

Scripts: `l3_ranges_from_circles_v1.py` (geometry), `l3_heights_r7_v1.py` (heights),
`l3_render_heights_r7_v1.py` (review). Authority: `AUTHOR_RULINGS_2026-09-18_R7.md`,
`_R8.md`, and the R9 refinements below. Relations inherited from derivation 11.
Written 2026-09-18 with the scripts. Current generation: `heights_r7_20260918_v7`.

> **[CORRECTION NOTE, 2026-09-19 S6 — read before using this document.]**
> (a) This doc describes generation **v7**; generations v8–v11 followed (lake levelling,
> sealing, channels, fjords — see R11, R12, R13). The current candidate is **v11**, and it is
> defective — see `CEAROI_S6_HANDOFF_2026-09-19.md` §4 before building on any height field.
> (b) The `Hmax` width formula (R7-3 row below) **has no author authority**: the author has
> clarified that "two stamps versus six" was an illustrative comparison of relative range
> size, not a calibration. The formula is an open proposal pending the anchored calibration
> (S6 plan, Phase B.3). Additionally (2026-09-19): a stamp's drawn width indicates **how much
> of the country is mountainous**, not the width of one mountain; max peak/ridge height
> correlates with stamp size.
> (c) The "Achieved" section's ceiling claim was false and is corrected in place below.

## Physical target

Turn the author's drawn mountain and hill stamps, plus the red range circles, into an elevation
field for all eleven sheets. This is the **pre-erosion** field: it states where high ground is
and how high, not what water has since done to it.

## What R7 changed at the source

The old build decided range-versus-lone by a connected-blob **area** break (`LONE_PX`, 10,000 px
on LP). R7 replaces that with the author's own boundaries: a stamp 60% or more inside a red
circle belongs to that range; under 40% makes it a lone mountain. That removed the last
free parameter from the classification — and the 40–60% band turned out to hold only 3 of 1,149
components across eleven sheets, so the thresholds are clean in practice.

## Governing relations

| step | relation | source |
|---|---|---|
| plains | `h = 90 + 240 (1 − e^(−D2coast / 450 km))` | derivation 11 |
| range ceiling | `Hmax = CEIL · clip(width_in_stamps / 6, 0.12, 1)^0.55` | **R7-3** |
| crest | `plain + (Hmax − plain) · dens^0.9 · min(1.25·shape^0.55, 1)` | derivation 11 |
| lone peak | `plain + (peak − plain) · (d_edge/d_max)^e`, `peak = (1680 + 2960√(area/A_ref))·(1 + 0.45·far)`, `e = 0.80 − 0.25·far` | derivation 11 + **R7-2** |
| hills | `plain + (1680 − plain) · hill_density` | derivation 11 band, **R7-6** |
| apron | grassfire `max_src(h_src − 14 m/km · d)`, source clipped to `plain + 800 m` | derivation 11 |
| saddle | `approach_p40 + 0.35 (flank_p90 − approach_p40)`; wide gaps take a further ×0.80 | derivation 11 R-B1-2, **R7-4** |
| valley | enclosed gap `fill_holes(ink) & ~ink`, lowered toward plain | **R7-4** |
| Riftlands | floor −250 m, rim +300 m over plain, fractal boundary | canon + **R9** |
| polar flattening | `15 · (lat − 55)/(84.9 − 55)` percent, northern land | **R8-1** |
| Polnaria | uniform ×0.80 | **R6-1** |
| ceiling | 8,424 m | author-locked |

`width_in_stamps` is the range's maximum inscribed width divided by the sheet's characteristic
stamp width. `far` is the lone peak's mean distance to any range, normalised over 900 km —
R7-2's "the farther they are from the range the more dramatically they rise" is read as **both**
taller and steeper, so height and profile exponent both move.

## Constants introduced here, with basis

| constant | value | basis | sensitivity |
|---|---|---|---|
| `WIDTH_REF_STAMPS` | 6 | R7-3 names six stamps as the large end | high — sets the ceiling map directly |
| `WIDTH_EXP` | 0.55 | matches derivation 11's crest shape exponent so range scale and crest profile share a curvature | moderate |
| `WIDTH_FLOOR` | 0.12 | keeps a sub-stamp-wide range from collapsing to plain | low |
| `LONE_FAR_GAIN` | 0.45 | a far lone peak stands ~45% higher than an adjacent one | moderate |
| `LONE_FAR_KM` | 900 | distance over which "far from a range" saturates | low |
| `CONSENSUS_STAMP_KM` | 141 | median of the seven sheets whose isolated-stamp sample is large enough | see below |
| `RIFT_EDGE_FRAC` | 0.09 | boundary displacement as a fraction of basin radius; scales with size so small rifts are not shredded | visual |
| `LONE_SKIRT_STAMPS` | 1.6 | skirt reach for the R9 blend | visual |
| `SEED` | 20260918 | fixed, so the fractal rim is reproducible | none |

### The stamp-scale reference

R7-3 keys peak height to stamp size, so the scale must be trustworthy. Measured from isolated
components and converted to ground scale, **seven sheets agree at 124–174 km** across. Kal Torith
read 28 km and Sironia 69 km — and those two have the smallest samples of isolated stamps (13 and
23), because almost everything on them is circled. Author agreed to fall back to the cross-sheet
consensus where the local estimate is untrustworthy (sample < 30, or outside 90–220 km). Maris
and Polnaria also fall back. **Relative stamp size within a sheet is untouched**, which is what
R7-3 actually uses.

The bad scale was not cosmetic: with a 28 km reference, Kal Torith's ink fragmented into phantom
pieces and reported 61 passes and 75 valleys. On the consensus it reports 22 and 10.

## R9 refinements (author, after reviewing the v6 render)

**Fractal Riftlands rim.** The rift mask is a drawn circle and rendered as a perfect disc at a
uniform floor. Its boundary is now perturbed by fractal noise on the signed distance field, then
re-thresholded, with the displacement scaled to the basin's own mean radius. The canon rim lift
(+300 m over plain) is applied in a band outside the new boundary. Nothing but the basin outline
is deformed. A small central horst survives where the noise left high ground.

**Lone-peak skirt blending.** The lone-peak profile met the plain abruptly and rendered as a
collar or ring around each peak. A skirt band — never the peak itself — is blended toward a
smoothed copy, grading the join without touching summit heights.

## Achieved, generation v7

    sheet             mean m    max m   <500   .5-1.5k  1.5-3k   >3k   saddles
    arisca_ulthwain      643     8424   75.8     13.6     4.4   6.24        6
    karas_guran          622     8424   76.4     13.0     5.1   5.53       18
    kal_ushar            608     8424   72.0     18.8     4.5   4.79        3
    lp                   588     8424   78.9     12.3     3.1   5.73       17
    kethara              579     8424   79.9     12.2     2.8   5.11        5
    ela_tarem            570     8424   77.8     14.1     3.9   4.23        3
    alturasia            565     8424   72.3     18.8     5.7   3.24        7
    polnaria             487     6571   63.9     31.4     3.0   1.70        1
    maris                428     5832   65.1     31.7     2.8   0.46        2
    sironia              353     4731   76.1     21.8     2.0   0.15        2
    kal_torith           312     5354   82.4     15.7     1.9   0.07        4

All figures are generation v7. The R9 fractal rim and skirt blend raised every mean a little,
since both add ground above the bare plain.

**[CORRECTED 2026-09-19, S6, per the S5 audit (F03) — independently re-measured and
reproduced.]** This section previously claimed that the seven wide-range sheets reach the
8,424 m ceiling because of range width via R7-3. That is **false**. No range crest on any
sheet reaches the ceiling: every per-sheet maximum in the table above is a **lone peak**,
produced by the unrelated lone-peak relation. Range crests top out at 6,646.9 m (LP),
4,304.5 m (Alturëasia) and 4,029.8 m (Kal Ushar). The sheet-max column is therefore not
evidence that the width calibration worked, and the "ordering came out of the drawing" claim
does not hold for the maxima.

## Defects found and corrected during this pass

1. **`foot` is not foothills.** The first version lifted terrain from it. R3 forbids exactly
   that — it is a geometric mountain-ink fringe. Corrected to `hill | inner_foothills` from
   `resolved_fields.npz`. It had been raising rough country the author never drew.
2. **No apron left a cliff between plain and mountain.** LP put 4.1% of land in 500–1500 m
   against v6's 22%; the plains formula tops out near 330 m and mountains start at 2 km.
   Restoring derivation 11's apron took it to 10.3%.
3. **The apron was terraced.** Each grassfire iteration drops `14 m/km × km_per_px × q`, which is
   126 m on LP at quarter resolution — visible concentric steps across the lowlands. Smoothing at
   the working resolution cut lowland histogram spikiness 0.0294 → 0.0173. The apron only applies
   through a `max()` against real terrain, so peaks cannot be lowered by it.
4. **A hillshade artifact, not a terrain one.** The review render took gradients on the raw field
   and amplified pixel-scale slope into salt-and-pepper, painting white "peaks" on Sironia, whose
   maximum (4,731 m) cannot reach the white band. Measured before blaming the field: high-pass
   std 22–39 m, spike fraction under 0.25%. The fields are smooth; the renderer was not.

## Limitations

- **Pre-erosion by design (R8-2).** No fluvial stream-power, ridged dissection, hillslope
  diffusion, droplet texture or cliffs. **Not comparable to the post-erosion v6 statistics** —
  every mean sits well below v6's because erosion redistributes mass into the middle bands, and
  the ordering between sheets differs too.
- **Sil craters are absent deliberately** (R8-3): they are a recent feature and are cut after
  erosion.
- Valley planform is not dendritic; that waits on L6/L7 and L8, as derivation 11 records.
- `width_in_stamps` uses the maximum inscribed width, so a range that is broad at one end and
  thin at the other takes its broad end's ceiling. The crest `shape` term thins the ends, but the
  ceiling itself is per-range, not per-segment.
- Non-Polnaria southern land, reaching −74.9°, is covered by no flattening rule (R8-1).
- Nearest-neighbour sampling throughout; no area averaging.

## Reproducibility

    python .../l3_ranges_from_circles_v1.py --slug SLUG --output DIR_RANGES
    python .../l3_heights_r7_v1.py --slug SLUG --output DIR_HEIGHTS
    python .../l3_render_heights_r7_v1.py --detail lp

Ranges ~10 s a sheet, heights ~1.5–3 min, render ~3 s. Every output carries a producer string,
its inputs, and the parameters it ran under. Generations preserved: heights v1 (`foot` defect),
v2 (hill mask fixed, apron added), v3 (flattening anchored at 90°), v4 (anchor 84.9°, zero at
70°), v5 (zero at 55°), v6 (apron terracing fixed), **v7 (R9 fractal rim + skirt blend)**.

## Not established

No field here is adopted. All eleven are proposals pending the author's visual sign-off, and the
erosion passes they have not received are tracked debt, not an accepted state.
