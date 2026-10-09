# S11 carve pilot dossier (2026-09-24; R82-1…4, R83; ADQ-55)

**Authority:** R82 (the carve is physical for L3 + L8; per-district targets; plains pre-relief with dendritic, looping,
meandering rivers; lake beds as a separate field; deltas and fans; the continent-level reference maps as the visual
target) and R83 (the carve before the wind decisions). **Nothing is adopted.** The pilot ran on six frozen 2,048-px
windows of LP (heights v16_v12) and Ela Tarëm (v14_v2); the author picks on the plates and the sheet rollout follows.

**Generations (all tracked):** `carve_windows_20260924_v1a` (lp_mountain), `v1b` (five windows), `v2a`, `v3a`, `v4a` (six
windows each), `v4p3` (the plains lever ×3 on the four quiet windows), **`v5r`** (the Riftlands floor, release
corrected, B 3); `district_targets_20260924_v1` and `v2` (R82-2);
set-aside `carve_windows_20260924_v1_FAILED_a1`, `v1a_FAILED_a1`, `district_targets_20260924_v1_FAILED_a1`.
**Code:** `cearoi_carve_families_v1/v2.py`, `l3_carve_windows_v1…v5.py` (+ patchers `_s11_patchers/make_carve_windows_v2…v5.py`,
`dbg_meander_v1.py`), `l3_district_targets_v1/v2.py`. **Plates:** `Review/overlays and ai output/S11_carve_pilot/`; the
**decision set** is `DECISION_<window>_<generation>_carve_plate.png` (mountains and plains from `v4a`, the quiet windows at
B 3 from `v4p3`, the Riftlands floor from `v5r`), with `PROVENANCE_BACKFILL.json`.

---

## 1. The pilot, as built (v4)

Per window, per amplitude candidate **C1 a=0.5 / C2 a=1.0 / C3 a=1.6** (and the plains lever **B**, `v4p3` = B 3):

1. **Inputs frozen**: heights of record; partition; the v13 protection (channels, lake rings and ports, coasts, cliffs,
   craters) with the **Riftlands floor released** inside the R78-2 band (canyon walls, craters, authored courses kept);
   districts (loader chain, purpose terrain); the p2d L8 native runoff and river classes; ranges + envelopes (the v14
   clamp); the exact per-cell affine frame.
2. **Plains re-detailed from the v13 base** (v3): on unprotected plain cells outside the R78-2 band the start surface is
   v13, so the v14 slope-fabric comb and its comb channels are *replaced*, not buried. Mountains keep v14/v16.
3. **Pre-relief** (R82-3): seeded, mean-zero, five-octave fractal from a 120-km base wavelength on quiet classes
   (plain 40 m × a × B; rift floor 14; piedmont 18; intermontane 16; lake lowland 24; river mouth 10), tapered to zero
   within 6 px of protected or water cells. The Riftlands floor's v13 lattice bumps are first smoothed at 3 px on the
   floor cells only (v4: masked).
4. **S1 slope fabric** as the seed (the v14 order), 0.6 × family × a on plains, 1.0 × inside mountain classes (v3), its
   positive part capped at half the amplitude.
5. **Multi-scale, runoff-weighted dissection**: coarse / mid / fine at 4,000 / 400 / 40 km² plus a **micro** scale
   (12 km²) inside mountain classes only. At each scale: priority fill → steepest receivers → accumulation weighted by
   the L8 runoff → channel depth = family depth × a × share × (acc/acc0)^0.35 with feathered heads → **valley
   cross-sections** from the distance to the nearest channel (V in mountains, flat-floored trough on plains, width ∝
   acc^0.25) → never on protected cells, never below the receiver, never above the original, never below +1 m outside
   the rift. Receivers are re-derived at every scale.
6. **Fans** at trunk exits from mountain/hill classes onto plain (declared lift ≤ 25 m × a at the apex), before the
   fine scale; **ridge coherence** (no new summits) and **valley floors** (lift ≤ 8 m) after it.
7. **Looping meanders** (R82-3): every low-gradient plain/floor trunk reach (≥ 60 px) is re-drawn as a natural
   S-curved course (the R25-4 machinery) and carved as a small channel with **oxbow crescents** beside it (~1 per
   60 km, seeded).
8. **Soft mean conservation** (R82-1): the 64-km block-mean change beyond 25 m (a 0.16 K lapse-equivalent, declared)
   is redistributed onto the unprotected cells of the block, smoothed one block; the authored ceilings then clamp.
9. **Lake beds** as a separate field: max depth 0.8·√A km² m (Earth great-lake order, ±3% seeded), shelving bowl;
   valley lakes ≤ 20 m; terminal lakes flat 2 m.
10. **Gates**: protection bit-exact; authored channel beds bit-exact; envelope clamp (zero exceedance); lifts reported;
    block-mean |Δz| before/after conservation; F5 band relief per province; network stats; sinuosity; pits.

**Not in the pilot (sheet driver):** deltas at the large mouths (R82-4; fans are in), the R21 anchor-site plates, the
targets table's climate density factor and dry-plain family (the pilot uses the pixel-level runoff weighting instead),
Polnaria's azimuthal frame, the falls notches (§4).

## 2. What the versions taught (each a set-aside or a superseded generation, all kept)

| version | change | why |
|---|---|---|
| v1 | the pipeline | crashed twice: a module alias collided with the window size; a bank dilation with **zero iterations** (scipy: "until no change") pulled a whole window down 2.5 km at C2 — and a full-window transform per reach cost 3 min. Fixed: guarded, per-reach bounding box, vectorised |
| v2 | hard mean conservation; plains pre-relief 120 km; crop at the window centre | v1 lowered 64-km block means by up to 470 m in mountain blocks (the climate would see it); the 60-km pre-relief left the plains ramp-directed; the busiest-patch crop always landed on a mountain ring |
| v3 | **soft** conservation (25 m); rift-floor recipe by partition class; **plains from v13**; micro scale + full fabric in mountains; overlay at 150 km² | hard conservation erased the 120-km octave of the plains pre-relief (the scale that makes trees); the floor's district blocks carried the rift-highlands recipe; the v14 comb showed through the plains; massif interiors stayed smooth domes |
| v4 | NaN-safe weights; **masked** floor smoothing; plains lever B; diff scale p95 | v3's floor smoothing blurred the canyon walls and craters into the floor edge (+650 / −470 m on released cells); the diff panel's 99th-percentile scale hid the floor |
| v5 | **the Riftlands floor release corrected** (`v5r`, floor window only, B 3) | v1–v4 read the R35-1 canyon mask as the walls; it is the region *inside* the hard-wall contour, so 72% of the floor crop stayed protected and the floor never carved. v5 protects the wall ring (8 px inside the contour), the R78-2 rim band, steep rift cells and the craters; the floor carves: branching, meandering channels to the Sil windows (sinuosity 1.8–2.0), quiet bands 5/11/23 → 5/13/28 m at C2 |

## 3. Results (v4a; band relief = RMS in the 2–6 / 6–15 / 15–40 km bands, metres; "→" = base → carved)

*(filled from `carve_windows_20260924_v4a/report.json` and `v4p3`; see §3a)*

### 3a. The numbers

| window | cand | B | max cut m | max lift m | 64-km block mean before -> after (m) | mountain bands 2-6/6-15/15-40 km: base -> carved (m) | quiet bands: base -> carved (m) | reaches / sinuosity / oxbows | fans |
|---|---|---|---|---|---|---|---|---|---|
| lp_mountain | C1 | 1 | 615 | 315 | 324 -> 183 | 16 / 30 / 109 -> 22 / 43 / 117 | 5 / 8 / 16 -> 3 / 6 / 16 | 121 / 1.70 / 763 | 577 |
| lp_mountain | C2 | 1 | 1128 | 445 | 642 -> 351 | 16 / 30 / 109 -> 35 / 68 / 130 | 5 / 8 / 16 -> 4 / 7 / 16 | 121 / 1.64 / 571 | 599 |
| lp_mountain | C3 | 1 | 1854 | 661 | 960 -> 510 | 16 / 30 / 109 -> 53 / 103 / 154 | 5 / 8 / 16 -> 5 / 9 / 18 | 125 / 1.71 / 650 | 634 |
| lp_plain | C1 | 1 | 210 | 172 | 55 -> 48 | 8 / 25 / 107 -> 10 / 28 / 109 | 2 / 3 / 5 -> 1 / 3 / 6 | 205 / 1.46 / 787 | 20 |
| lp_plain | C2 | 1 | 454 | 197 | 98 -> 76 | 8 / 25 / 107 -> 14 / 35 / 112 | 2 / 3 / 5 -> 2 / 4 / 8 | 218 / 1.41 / 614 | 19 |
| lp_plain | C3 | 1 | 840 | 227 | 139 -> 98 | 8 / 25 / 107 -> 20 / 43 / 114 | 2 / 3 / 5 -> 2 / 6 / 11 | 165 / 1.54 / 478 | 31 |
| lp_rift_floor | C1 | 1 | 699 | 394 | 329 -> 138 | 15 / 33 / 115 -> 22 / 44 / 122 | 6 / 12 / 24 -> 4 / 10 / 24 | 257 / 1.50 / 1219 | 757 |
| lp_rift_floor | C2 | 1 | 996 | 376 | 704 -> 253 | 15 / 33 / 115 -> 34 / 65 / 132 | 6 / 12 / 24 -> 5 / 11 / 24 | 223 / 1.60 / 914 | 868 |
| lp_rift_floor | C3 | 1 | 1569 | 582 | 1038 -> 382 | 15 / 33 / 115 -> 51 / 96 / 151 | 6 / 12 / 24 -> 6 / 12 / 25 | 230 / 1.55 / 900 | 866 |
| et_mountain | C1 | 1 | 644 | 306 | 185 -> 138 | 15 / 34 / 129 -> 21 / 42 / 136 | 6 / 9 / 20 -> 4 / 8 / 19 | 165 / 1.40 / 473 | 270 |
| et_mountain | C2 | 1 | 1079 | 313 | 396 -> 249 | 15 / 34 / 129 -> 32 / 59 / 145 | 6 / 9 / 20 -> 4 / 9 / 20 | 140 / 1.57 / 329 | 250 |
| et_mountain | C3 | 1 | 1664 | 428 | 637 -> 357 | 15 / 34 / 129 -> 47 / 83 / 158 | 6 / 9 / 20 -> 6 / 12 / 22 | 124 / 1.54 / 344 | 235 |
| et_plain | C1 | 1 | 116 | 36 | 34 -> 34 | 5 / 29 / 119 -> 5 / 29 / 120 | 0 / 1 / 3 -> 1 / 2 / 4 | 222 / 1.44 / 1079 | 0 |
| et_plain | C2 | 1 | 93 | 66 | 71 -> 60 | 5 / 29 / 119 -> 6 / 30 / 120 | 0 / 1 / 3 -> 1 / 2 / 5 | 274 / 1.49 / 1003 | 0 |
| et_plain | C3 | 1 | 137 | 98 | 117 -> 83 | 5 / 29 / 119 -> 6 / 30 / 120 | 0 / 1 / 3 -> 1 / 3 / 7 | 265 / 1.60 / 864 | 0 |
| et_coast | C1 | 1 | 394 | 225 | 67 -> 62 | 12 / 42 / 149 -> 19 / 49 / 156 | 2 / 3 / 9 -> 1 / 3 / 9 | 312 / 1.34 / 1159 | 10 |
| et_coast | C2 | 1 | 693 | 253 | 122 -> 118 | 12 / 42 / 149 -> 30 / 59 / 161 | 2 / 3 / 9 -> 1 / 4 / 10 | 274 / 1.42 / 889 | 19 |
| et_coast | C3 | 1 | 1122 | 302 | 176 -> 169 | 12 / 42 / 149 -> 44 / 76 / 167 | 2 / 3 / 9 -> 2 / 5 / 11 | 246 / 1.56 / 775 | 17 |
| lp_plain | C1 | 3 | 236 | 179 | 135 -> 106 | 8 / 25 / 107 -> 10 / 28 / 110 | 2 / 3 / 5 -> 2 / 5 / 10 | 187 / 1.45 / 552 | 18 |
| lp_plain | C2 | 3 | 444 | 217 | 262 -> 170 | 8 / 25 / 107 -> 14 / 34 / 113 | 2 / 3 / 5 -> 3 / 9 / 17 | 157 / 1.74 / 528 | 17 |
| lp_plain | C3 | 3 | 834 | 301 | 322 -> 219 | 8 / 25 / 107 -> 20 / 43 / 114 | 2 / 3 / 5 -> 4 / 13 / 24 | 140 / 1.84 / 521 | 19 |
| lp_rift_floor | C1 | 3 | 697 | 408 | 329 -> 138 | 15 / 33 / 115 -> 22 / 44 / 122 | 6 / 12 / 24 -> 4 / 11 / 25 | 221 / 1.75 / 932 | 712 |
| lp_rift_floor | C2 | 3 | 993 | 375 | 704 -> 252 | 15 / 33 / 115 -> 34 / 65 / 132 | 6 / 12 / 24 -> 5 / 13 / 29 | 207 / 1.70 / 840 | 871 |
| lp_rift_floor | C3 | 3 | 1563 | 583 | 1038 -> 380 | 15 / 33 / 115 -> 51 / 96 / 150 | 6 / 12 / 24 -> 7 / 17 / 34 | 202 / 1.74 / 942 | 870 |
| et_plain | C1 | 3 | 299 | 101 | 102 -> 75 | 5 / 29 / 119 -> 5 / 29 / 120 | 0 / 1 / 3 -> 1 / 3 / 7 | 218 / 1.49 / 781 | 0 |
| et_plain | C2 | 3 | 214 | 184 | 211 -> 146 | 5 / 29 / 119 -> 6 / 30 / 120 | 0 / 1 / 3 -> 1 / 5 / 12 | 227 / 1.71 / 773 | 0 |
| et_plain | C3 | 3 | 319 | 286 | 284 -> 204 | 5 / 29 / 119 -> 6 / 31 / 121 | 0 / 1 / 3 -> 2 / 8 / 18 | 204 / 1.80 / 754 | 0 |
| et_coast | C1 | 3 | 384 | 217 | 105 -> 81 | 12 / 42 / 149 -> 18 / 48 / 155 | 2 / 3 / 9 -> 1 / 5 / 11 | 262 / 1.56 / 820 | 10 |
| et_coast | C2 | 3 | 710 | 290 | 199 -> 172 | 12 / 42 / 149 -> 28 / 58 / 160 | 2 / 3 / 9 -> 2 / 7 / 16 | 200 / 1.82 / 737 | 20 |
| et_coast | C3 | 3 | 1073 | 346 | 281 -> 222 | 12 / 42 / 149 -> 42 / 73 / 165 | 2 / 3 / 9 -> 3 / 11 / 22 | 175 / 1.97 / 786 | 15 |

### 3b. The plates, read against the references

- **Mountains (lp_mountain, et_mountain):** at C2/C3 the massif interiors become ridge-and-ravine surfaces (the micro
  scale + full fabric); flank valleys are deep, nested, branching. C1 keeps the domes. The 64-km means are conserved
  to within the tolerance after the soft rule; crests rise toward the envelopes where the add-back lands on
  interfluves (the "lift" gate). Against R04/R20 the fabric at C3 reads slightly combed ("hairy") rather than
  branching at the finest scale — the plate decides.
- **Plains (lp_plain, et_plain, et_coast):** the facet ramps and the comb are gone; the drainage is dendritic with
  meandering trunks (sinuosity 1.4–1.6) and oxbows. **Absolute relief is the honest gap:** at B = 1 the plains carry
  5–11 m in the 15–40 km band against 30–100 m on the Kansas/Alabama posters; `v4p3` (B = 3) is the plains at
  reference amplitude, shown separately so the mountains are not pushed to C3 for it.
- **Riftlands floor (lp_rift_floor):** on the `v4a`/`v4p3` plates the floor is still the v13 lattice (the release
  defect, §2 v5); on the **`v5r` plate** (the decision plate for this window) the lattice is replaced by the
  pre-relief and by branching, meandering floor channels toward the four Sil windows; the canyon walls and craters
  are bit-exact. Residual: a few straight east–west fine channels on the smoothest floor cells (the D8 tie-break
  on a flat), to be broken by the sheet driver's fine-scale jitter.
- **Lake beds:** a separate render field; the great lakes bowl to 300–600 m, valley lakes ≤ 20 m.

## 4. Declared choices the author should know (each reversible by a word)

1. **The plains start from v13, not v14** (v3). The v14 plains detail (comb fabric + comb channels) is superseded by the
   carve; the v14 sign-off (R40) covered the macro-form, which is unchanged.
2. **The Riftlands floor is released from protection** inside the R78-2 band; walls, craters, authored courses stay.
3. **Soft mean conservation at 25 m** keeps the climate cells as consumed; the free carve (v1) is the `--no-conserve`
   option if the author prefers valleys to cut the datum (then the climate loop would need re-running).
4. **Falls notches (R80 sites 1/2/4):** the crests of sites 1 and 4 are protected wall cells; site 2 is not. The notch
   geometry needs **exception-ledger rows** (R32-3) to cut protected wall cells; not cut in the pilot.
5. **Fans lift** unprotected plain cells ≤ 25 m × a at the apex (a declared depositional lift); floors ≤ 8 m.
6. **Lake-bed law** 0.8·√A: Superior 82,000 km² → 229 m (observed 406), Michigan 58,000 → 193 (281), Ladoga 17,700 →
   106 (230), Erie 25,700 → 128 (64): inside the Earth spread, on the shallow side.

## 5. The per-district targets (R82-2; `district_targets_20260924_v2`)

452 instances on eleven sheets; family from the raster class, flavour from the L7/L6 p2c state; **12 ASK rows** where no
reference informs the pairing: polar plains (Arisca-Ulthwain ×4, Kal Torith ×2; tundra veining), arid lake-rich lowlands
(LP ×1, Arisca ×1, Karas Guran ×1), two dry rift corridors (Karas Guran E007/E008), one arid highland lake system
(Karas Guran). The table is `district_targets_v2.md`; the plates are `<sheet>_district_targets_plate.png`.

## 6. Rollout plan once the pick is made

Sheet driver = the pilot's pipeline on full sheets (LP 7572×8192: minutes per stage; meanders and fans in python
loops over ~2,000 reaches: a few minutes), Polnaria on its azimuthal frame, deltas added, the R21 anchor plates, then
**stitch v2** → **L8 stage B re-route on the carved heights** (route driver v16 on the pass-2 climate; repeated
mechanically in pass 3) → the preservation routine. One sheet at a time, tracked; LP and Ela Tarëm first (the pilot
sheets), the author's sheet sign-off, then the nine.

## 7. Questions (ADQ-55 and batch 4)

See `AUTHOR_DECISION_QUEUE.md`: ADQ-55 (the amplitude pick: mountains C1/C2/C3 and the plains lever B), ADQ-70 (mean
conservation: soft 25 m / hard / free), ADQ-71 (plains from v13), ADQ-72 (the Riftlands floor release and the falls-notch
exception rows), ADQ-73 (the 12 target ASK rows), ADQ-74 (the mountain fabric strength).
