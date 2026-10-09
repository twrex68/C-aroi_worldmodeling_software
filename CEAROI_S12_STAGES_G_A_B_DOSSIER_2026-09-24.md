# S12 dossier (2026-09-24): Stage G pilot, Stage A anchors, Stage B engine. Integrator-maintained (R14-5).

Authority: R85 (the author: *"accept all and proceed"*); architecture `CEAROI_S11_TERRAIN_DETAIL_ARCHITECTURE_2026-09-24.md`.

## 1. Stage G: shoreline feathering, the LP pilot (R84-3, R84-4)

**Built:**
- Core `cearoi_shore_feather_v1 → v2 → v3`.
- Producer `l3_shoreline_feather_v1 → v2 → v3`.
- Fixtures `test_cearoi_shore_feather_v1..v3`: null bit-exact; areas, islands, holds and gaps at 1× and 2×;
  determinism.
- Decision plate `plates_shore_feather_decision_v1/v2`.
- Derivation 47.
- Patchers in `scripts/_s12_patchers/`.

**Method, in one line:** the drawn water mask's signed distance is perturbed by a seeded multi-octave field.
- Each (water body, land component) pair keeps its area exactly, by an offset found by bisection.
- Thin features and the gaps between different water bodies are held.
- A topology gate under 8- and 4-connectivity rejects any pond, islet, split, merge or erasure.
- Protected features are held bit-exact: fjords, channels, ports, drainage courses (incl. the Carrand falls),
  passes, the Riftlands and the Sil craters, the R23-3 cliff arcs, and a 200-km disc at the Minith throat.

**Null regression:** mult 0 reproduces the approved LP partition and heights bit for bit. The tracked 1× run
reproduces its scratch trial bit for bit.

**Three generations of candidates** (all kept):

| set | finding | kept as |
|---|---|---|
| v1 (`shore_feather_20260924_lp_a{050,100,200,400}`) | octaves down to 2 px read as pixel sawtooth; the repair hold (2 R_thin per violation) held 1.9M px at 4× | record |
| v2 (`..._lp_v2_a*`) | self-similar (bays to 40 km × mult), octave floor 4 px; but the taper 3 A_peak suppressed 2×/4× | record (plate `..._v1.png`) |
| **v3 (`..._lp_v3_a*`)** | taper max(A_peak, 3 px): the ladder is monotone | **the candidates** (plate `DECISION_lp_shore_feather_amplitude_v3.png`) |

**v3 on LP (2.04 km/px):**

| mult | A_rms / peak | bays up to | changed px | sea perimeter | Carrand compactness | shore held/damped | gates |
|---|---|---|---|---|---|---|---|
| (approved) | — | — | — | 196,507 | 0.0351 | — | — |
| 0.5 | 1.0 / 2.0 km | 20 km | 43.7k | 205,077 | 0.0320 | 11.7% | all green |
| 1 | 2.0 / 4.0 km | 40 km | 109k | 207,673 | 0.0310 | 12.8% | all green |
| 2 | 4.0 / 8.1 km | 80 km | 208k | 213,946 | 0.0290 | 18.7% | all green |
| 4 (beyond the architected bound) | 8.1 / 16.1 km | 160 km | 274k | 221,777 | 0.0274 | 47.7% | all green |

- In every candidate, every water body and every land component keeps its exact pixel area.
- The 19 enclosed islands of the Carrand system are kept, with none invented. Lakes 2 and 4 keep their single
  1-px island.
- There is zero lake–sea contact, and the rings stay sealed.
- 10–65 mountain-class pixels change, where a range stamp meets the coast.

**Reading of the plate (integrator):**
- At 1:1, 2× gives visibly organic shores (small bays, spits, irregular headlands) with no sawtooth and little
  damping.
- 4× is stronger but patchy: half the shoreline is damped by holds.
- At the whole-lake scale (the Carrand row at 1/3), **no candidate removes the lobes themselves**. The lobes are
  50–150 km features, and reshaping them needs 10–20 km displacements. That is beyond "no massive changes", so it
  is asked separately (ADQ-85), not assumed.

## 2. Stage A: Earth calibration anchors (R85-1, ADQ-81)

- **Acquisition:** `c1_etopo_windows_v1` fetched 16 windows, one or more per terrain family, from NOAA ETOPO 2022
  30″ through NCEI's public OPeNDAP service. No package was installed, and the total was well under the
  authorised volume. Citation: doi:10.25921/fd45-gt74.
- **Windows:** Alps, Himalaya front, Tibet, Southern Alps NZ, central Andes, Appalachian Valley-and-Ridge,
  Allegheny Plateau, Basin and Range, Ethiopian rift, Colorado Plateau, Norway, Maine, Iceland, Hawaii,
  Réunion, Kauai.
- **Sanity check:** the Mont Blanc cell reads 4,504 m and Mauna Kea 4,113 m, as 30″ cell means.
- **Measures:** `c1_dem_anchors_v1` computes them with the gates' own F5 instruments at 0.5 / 1 / 1.5 / 2 km/px.
  The sea is set to 0 as on our sheets. Output: `rf1/dem_anchors_20260924_v1/anchors.json` and the
  intermediary plate `dem_anchor_windows_1km_plate.png`.

**Headline (relief core, 2 km/px), against our LP ranges today (heights v16, same instruments, 2.04 km/px):**

| | band 2–6 km | 6–15 km | 15–40 km | 10-km relief | 30-km relief | hull deficit (30 km) |
|---|---|---|---|---|---|---|
| Alps (D01) | 58 m | 161 m | 191 m | 1,047 m | 1,893 m | 483 m |
| Himalaya front (D02) | 54 | 158 | 245 | 993 | 2,061 | 493 |
| Andes (D03) | 49 | 148 | 230 | 1,067 | 2,425 | 420 |
| Norway (D15) | 40 | 104 | 113 | 669 | 1,225 | 297 |
| Basin and Range (D06) | 25 | 88 | 182 | 540 | 1,172 | 356 |
| Appalachian V&R (D04) | 11 | 30 | 41 | 197 | 396 | 104 |
| **LP ranges (v16)** | **17** | **39** | **157** | **672** | **2,324** | **54** |

**The measured diagnosis:**
- LP's broad (15–40 km) relief is already Earth-like: 157 m against 191 m for the Alps.
- The dissection is missing: 3.5× short at 2–6 km and 4× short at 6–15 km.
- The hull deficit is 9× short (54 m against 483 m): the domes have not been cut into.
- This is exactly what Stage D is for. The hull deficit is the ADQ-80 number: under R85 (ADQ-80 a), dissection
  will lower the mountain block means by roughly 300–450 m where the Alpine recipe applies.

**Limitation found:** the drainage-density "valley spacing" at the 40 km² channel threshold comes out at 5–6 km
for every family. The threshold sets it, not the terrain. Stage D will add a spectral cross-valley spacing
measure before valley spacing is used as a gate.

## 3. Stage B: engine v5 (architecture §B)

- `cearoi_erosion_v5` imports every v4 kernel unchanged and adds four options: uplift, a ceiling, a
  channel-initiation area (`acc_crit_km2`) and a stop callback. It also keeps per-step crest / mean /
  at-ceiling records.
- **Fixtures (`test_cearoi_erosion_v5`), all green:**
  - null v5 == v4 bit-for-bit;
  - the analytic steady-state slope S = U/(K A^m) is reproduced to **0.001%** (the gate is 2%);
  - the ceiling holds bit-exact;
  - protection holds bit-exact;
  - there is no incision below acc_crit;
  - the stop callback works.
- **Full-sheet null (`erosion_v5_null_lp_20260924_v1`):** on the heights v14 LP re-pilot inputs, v5 reproduces v4
  bit for bit, heights and step records, at 21 s per step (the same speed).

## 4. Open questions (batch 6, in `AUTHOR_DECISION_QUEUE.md`)

- **ADQ-84:** the Stage G amplitude.
- **ADQ-85:** whether to reshape lake lobes at the lobe scale.

## 5. Next (after ADQ-84)

1. Stage G rollout to all eleven sheets at the picked amplitude, giving **partition v17**, each sheet with its
   diff plate.
2. Stage C (the uplift-field builder, derivation 46) on partition v17.
3. The Stage D pilot on LP + Ela Tarëm, against the Stage A anchors.

---

## 6. After R86 (ADQ-84 = 2×; ADQ-85 = a lakes-only lobe pass with plates)

### 6.1 Partition v17: Stage G at 2× on all eleven sheets. DONE, all green.

**First rollout (producer v3)** stopped at Karas Guran. Its gate `rings_sealed` was red:
- Lakes 2 and 3 there are perched. Their levels (310.8 m and 311.4 m) sit about 3 m below the drawn ring minimum,
  and the land beyond the ring is lower than the lakes.
- An outward shore move put land below the lake level into the new 3-px ring, so the lake would spill.
- The folder was set aside as `partition_20260924_v17_karas_guran_FAILED_a1`.

**Fix: producer `l3_shoreline_feather_v4`** (patcher `_s12_patchers/make_shoreline_feather_producer_v4.py`).
- It adds a perched-lake hold: land within the band of a lake, no higher than that lake's level (channels excluded,
  since they are already held), dilated by the R12 seal + 1 px.
- The mask is non-empty on every lake sheet (`check_perched_mask_v1.py`), because outlet valleys fall below their
  lake's level.
- **The whole set was therefore re-run with v4**, as `partition_20260924_v17b_<slug>`. **Partition v17 is this v17b
  set.**
- The six v3 sheets already done are kept as the superseded record: `partition_20260924_v17_{lp,ela_tarem,alturasia,
  arisca_ulthwain,kal_torith,kal_ushar}`. The Kethara v3 run was stopped before it wrote anything, and the stopped
  chain has no ledger line for it.

**v17b, all gates green on every sheet** (areas exact, drawn lake islands kept, rings sealed, zero lake–sea
contact, protected sets bit-exact):

| sheet | changed px | sea perimeter | shore damped (w < 0.5) | mountain px changed |
|---|---|---|---|---|
| lp | 207,828 | 196,507 → 213,946 | 18.7% | 65 |
| ela_tarem | 62,750 | 59,306 → 63,842 | 25.2% | 27 |
| alturasia | 99,976 | 68,702 → 74,516 | 17.9% | 0 |
| arisca_ulthwain | 89,684 | 91,778 → 100,093 | 17.9% | 0 |
| kal_torith | 158,986 | 66,016 → 75,408 | 33.0% | 0 |
| kal_ushar | 55,396 | 37,620 → 42,524 | 32.4% | 0 |
| karas_guran | 89,400 | 74,336 → 81,464 | 20.6% | 0 |
| kethara | 124,164 | 120,812 → 131,344 | 26.2% | 56 |
| maris | 207,376 | 57,100 → 72,204 | 52.9% | 63 |
| polnaria | 22,368 | 24,180 → 27,836 | 58.0% | 0 |
| sironia | 157,844 | 56,632 → 66,106 | 37.7% | 0 |

- On the fine sheets (Maris 0.44 km/px, Polnaria), an 8-km peak is 10–30 px. Many small inlets and islands there
  are "thin" features and are held, which is why about half their shore is damped.
- Per-sheet diff plates are in each generation folder (`<slug>_shore_feather_diff_plate.png`).

### 6.2 The lake lobe pass (R86-2), the LP pilot

**Producer `l3_lake_lobe_v1`**: per lake, with the Stage G core.
- The core is `cearoi_shore_feather_v4` (patcher `make_shore_feather_v4.py`). It holds only thin NECKS (two or more
  contacts with the solid body) and isolated features. Core v3 held every fine feathered promontory, which froze
  94–99% of the shore under a lobe-scale field (found on a scratch trial). The v4 fixtures are green.
- Wavelengths: clip(0.3 × the lake's equivalent diameter, 40–150 km), plus /2 and /4.
- A_rms = frac × the lake's mean width.
- The sea, the other lakes, channels, ports and courses, passes, the Riftlands and the mountain classes are held.
- A zero-frac run reproduces its input bit for bit.

**Candidates:** `lake_lobe_20260924_lp_f04 / f08 / f12` on `partition_20260924_v17b_lp`, all green (area exact;
islands 19/1/0/1/0 kept). Decision plate: `Review/overlays and ai output/S12_lake_lobe/DECISION_lp_lake_lobe_v1.png`
(each lake whole and at 1:1).

| lake | width (km) | A_rms at 4% / 8% / 12% (km) | compactness: v17 → 4% / 8% / 12% |
|---|---|---|---|
| 1 Carrand system | 209 | 8.4 / 16.7 / 25.1 | 0.0290 → 0.0291 / 0.0252 / 0.0250 (at 12%, 65% of its shore is held by islands and necks) |
| 2 Huira Lasa | 116 | 4.6 / 9.2 / 13.9 | 0.2907 → 0.2783 / 0.2877 / 0.2399 |
| 3 Lake Saral | 119 | 4.8 / 9.6 / 14.3 | 0.2848 → 0.2878 / 0.2664 / 0.2419 |
| 4 Lake Lantyr | 118 | 4.7 / 9.4 / 14.1 | 0.2737 → 0.2817 / 0.2490 / 0.2490 |
| 5 Dainbalu | 51 | 2.0 / 4.0 / 6.1 | 0.3188 → 0.3037 / 0.2839 / 0.2729 |

**Known side effect:** new land along a moved lake shore copies its nearest land height, and at 8% and 12% this
shows as flat bands in the hillshade. Stage F's plains pass re-details these plains, so the bands will not survive.

### 6.3 Stage C built; Stage D driver built. No generation yet.

**Stage C: `l3_uplift_field_v1` (derivation 46).**
- The scratch run on LP v17 validates it: 11 ranges tabled, 0 unowned range pixels.
- Mountain pixels by family:

| family | pixels |
|---|---|
| himalayan | 1.76M |
| alpine | 0.94M |
| fjord | 0.45M |
| plateau | 93k |
| dissected | 92k |
| rocky coast | 39k |
| basin-and-range | 37k |
| rift | 6k |

**Stage D: `l3_mountain_lem_v1`.**
- A sanity run (one setting, the S11 proof-v7 regime) on a 1024² LP himalayan window took 74 s.
- Protection, ceiling, at-ceiling share and outlets are green.
- The texture moves from domes to dissected ranges.
- **But it overshoots Earth:**
  - the bands run 1.4–1.9× the Himalaya anchor;
  - range means fell 880 m, and the 64-km block-mean median fell 860 m, against the Stage A hull deficit of about
    490 m.
- The lone gate was redefined to the architecture's wording: exactly one highest cell, at the record summit ±1 m.
  Secondary summits of a dissected massif are allowed. Lones are capped at their record summit, not their record
  dome.

**For the record: with n = 1 and the per-range rescale, K_alp does not set the depth of dissection.** The ratio of
hillslope diffusion D to K does, and the channel-initiation area sets the valley spacing. The sweep below is
therefore over D and acc_crit.

## 7. Open questions (batch 7, in `AUTHOR_DECISION_QUEUE.md`)
- **ADQ-86:** the lobe amplitude.
- **ADQ-87:** the Stage D calibration sweep (the pre-flight).
- **ADQ-88:** the himalayan front side.


---

## 8. After R87 (ADQ-86 = 8%, ADQ-87 = go, ADQ-88 = the front on the downgoing Lishan side)

### 8.1 Partition v17d: the lake lobe pass at 8% on the nine lake sheets. DONE, all green.
- **v17c** (`l3_lake_lobe_v1`) failed `ring_sealed` on two sheets, the perched-lake finding again:
  - Kal Ushar, lake 1;
  - Karas Guran, lakes 2 and 3.
- The failed folders are set aside as `partition_20260924_v17c_{kal_ushar,karas_guran,kethara}_FAILED_a1`. Kethara's
  folder is empty: its run was stopped mid-write.
- **`l3_lake_lobe_v2`** adds feather v4's perched-lake hold and keeps v1's seed keys. The nine sheets were re-run as
  `partition_20260924_v17d_<slug>`, all green.
- LP v17d differs from the approved 8% plate in only 10 px, at the Dainbalu outlet.
- **The partition of record for Stages C–F is v17d** (Polnaria and Sironia: v17b).

### 8.2 Stage C on LP and Ela Tarëm (`uplift_field_20260924_v1_{lp,ela_tarem}`, on v17d)
- LP-E008 is one-sided under R87-3: 283k px, hinterland to the west, front facing the Lishan side (east).
- Arisca-Ulthwain E018 is also recorded as one-sided (the author's round-3 note: the Y-system is the front, E003
  its hinterland). It applies when Arisca's Stage C runs.
- Every other himalayan instance stays symmetric. **ADQ-90** asks for their polarity.

### 8.3 Stage D sweep, paused after the first window (9 of 36 runs, LP himalayan on LP-E008)
**Finding 1 — the pre-flighted D range was mis-scaled** (the architecture's estimate):
- Over about 10 Myr of run time, diffusion spreads relief over √(D·T): 1.4 km at D = 0.2 m²/yr, less than one
  2-km cell.
- D ∈ {2e-3, 2e-2, 2e-1} therefore gives nearly identical results.
- Diffusion reaches the 5–15 km valley scale only at D ≈ 2–20 m²/yr. At 2-km cells, D stands in for all sub-grid
  hillslope and low-order channel transport.

**Finding 2 — acc_crit > 0 cannot balance at these D.**
- Below the channel threshold, cells can only diffuse. At D ≤ 0.2 the uplift piles up: no balance in 300 steps,
  bands 2–7× Earth, block means rising.
- The trend with D is right: at D 0.2 the excess falls from 6–7× to about 2.3×.

**Finding 3 — the instrument.**
- The driver measured every mountain pixel, including the steep range-to-plain edge. Stage A measured Earth's
  relief core.
- `plates_lem_sweep_v2` re-scores every run from its saved heights with the identical instrument. No run is repeated.
- **Parity ratios, acc_crit 0** (2–6 / 6–15 / 15–40 km bands; hull deficit):

| D (m²/yr) | 2–6 km | 6–15 km | 15–40 km | hull deficit |
|---|---|---|---|---|
| 2e-3 | 0.87 | 1.00 | 1.39 | 1.16 |
| 2e-2 | 0.86 | 0.99 | 1.38 | 1.14 |
| 0.2 | 0.78 | 0.93 | 1.33 | 1.06 |

- Only the 15–40 km band misses the ±25% band.
- Our 30-km relief is 1.28× Earth's, because the authored envelopes are taller than the Himalaya front's relief core.
  **Normalised by relief, the 15–40 km band is about 1.04.**
- Block means fall about 930–960 m (64-km blocks over the mountain pixels, ADQ-80 accepted). The Earth-identical hull
  deficit is 521 m against 492 m.

**Plate:** `Review/overlays and ai output/S12_lem_sweep/SWEEP_lp_himalayan_v1_himalayan_parity.png`.
**Table:** `SWEEP_v1_himalayan_parity_table.md`.

## 9. Open questions (batch 8)
- **ADQ-89:** the corrected sweep and its criterion.
- **ADQ-90:** the polarity of the other himalayan instances.


---

## 10. The corrected Stage D sweep: results (R88, ADQ-89)

**Runs:** 21 tracked runs at D ∈ {0.2, 2} × acc_crit ∈ {0, 10, 40} on the four windows, plus the earlier D 0.2 row on
LP himalayan. D 20 was omitted (36 s per step). The session break interrupted the chain; it resumed as chain G5.

**Scoring:** `plates_lem_sweep_v4` (relief-relative criterion, Earth-identical instrument, lone gate as below).
Table and plates: `Review/overlays and ai output/S12_lem_sweep/SWEEP_v4_*`.

**No setting passes every band and every gate.** What the grid shows:

1. **acc_crit 0** balances in about 100–140 steps and passes the gates, but the fine texture is weak relative to relief.
   - At D 0.2 the 2–6 / 6–15 km bands are about 0.5–0.7× Earth.
   - At D 2 they are about 0.3–0.6×.
2. **acc_crit 10 at D 0.2** gives the closest texture:

| window | 2–6 km | 6–15 km | 15–40 km | hull |
|---|---|---|---|---|
| LP alpine | 1.19 | 1.01 | 0.90 | 0.92 |
| Ela Tarëm alpine | 1.07 | 0.89 | 0.86 | 0.84 |
| LP himalayan | 1.47 | 1.14 | 0.77 | 1.03 |

   - Visually it is the most Alps-like: dense, branching valley fabric.
   - But it does not balance within 300 steps.
   - And its LONE stamps turn into flat-topped mesas: below the channel threshold a small lone only diffuses.
3. **D 2** balances with acc 10, but the texture washes out (about 0.5–0.9×).
4. **acc_crit 40** never balances at these D.
5. **The fjordland misses at every setting** (hull deficit 0.34–0.77 of Norway's). Norway's depth is glacial, so the
   fjord family is calibrated at **Stage E** (the glacial pass), not here.

**The lone-identity gate, corrected twice.** Final form: the highest cell sits at the record summit ±1 m, and every cell
within 0.5 m of it lies within 5 km. A flat or twin-knobbed top is one summit, and secondary peaks are allowed. The first
two forms (one 0.5-m cluster; one 20-m cluster) split twin knobs and counted genuine secondary peaks.

**What was built from this:**
- **Engine v6:** acc_crit as a per-cell field. A uniform field equals the scalar path, which equals v5, bit for bit
  (`test_cearoi_erosion_v6` F7 plus the v5 fixtures).
- **Driver v3:** `--acc-crit-lone`, so lones incise freely while ranges keep the valley-spacing threshold. It carries
  the corrected lone gate.

**The pre-flight for the follow-up is ADQ-96.**


---

## 11. The ADQ-96 follow-up sweep and the calibration (R90)

**What was built and produced:**
- **Per-type carving (R90-1):** Stage C v2 → v5, engine v6, driver v4 → v5.
- **Ruled types:** `range_types_ruled_20260925_v4`, with LP-R06 following E008's reversed polarity and every R90-4
  correction applied.
- **Promotions (R90-3/5):** partition v17e for Ela Tarëm, Polnaria and Kal Ushar, plus ranges v4:

| new range | type | envelope |
|---|---|---|
| ET-R06 (crescent) | Andean, front 79° | 5,393 m |
| ET-R07 (square) | dissected upland | 5,563 m |
| PO-R04 | old glaciated | 3,897 m |
| KU-R05 | alpine | 4,968 m |
| KU-R06 | alpine | 4,865 m |
| KU-R07 | alpine | 5,240 m |
| KU-R08 | alpine | 5,137 m |

- **Kethara fjord zone:** `fjord_zone_20260925_v1_kethara`.

**Sweep** (`lem_sweep2_20260925_*`; scorer v6; plates `S12_lem_sweep/SWEEP_*_v6.png`). Best setting per window, as
relief-relative ratios to Earth:

| window | anchor | best alpine-base D | 2–6 / 6–15 / 15–40 km | hull |
|---|---|---|---|---|
| LP himalayan (d_mult 0.8) | Himalaya front | D 1.0, an effective 0.8 | 1.07 / 1.04 / 0.96 | 0.87 |
| LP alpine | Alps | 0.3 | 1.08 / 0.94 / 0.94 | 0.87 |
| ET (Andean under R89/R90) | central Andes | PASS at 0.6 | 1.25 / 1.21 / 1.17 | 1.20 |

At 1.0 the ET window reads 1.06 / 1.15 / 1.22 with hull 1.14.

**Remaining red gate on the LP windows: at-ceiling share of 7–11%.**
- **Cause:** the per-range rescale hit its 0.5 lower clip, because the free relief exceeded twice the envelope.
- **Fix:** driver v5 widens the clip to [0.2, 5]. This is exact for n = 1 and linear diffusion: a rescale by r is the
  landscape grown under r × U.

**Calibrated per-type diffusion** (Stage C v5): alpine base D = 0.3 m²/yr; himalayan × 2.7; Andean × 2.3; untested
families keep their v4 ratios.

**Polar flattening (found in the promotion review):**
- v13 applied R8 / R15-4 / R6-1 to every height, but the envelopes do not carry it.
- Stage C v4+ multiplies the range ceilings by the same per-pixel factor.
- The sweep windows are all equatorward of 55°, so the calibration is unaffected.

**Confirmation runs** (`lem_confirm_20260925_*`): one per window, calibrated table, driver v5. They are running.

**Confirmation results (R90-2, all three PASS at alpine D 0.3; relief-relative, 2–6 / 6–15 / 15–40 km, hull):**

| window | ratios | hull |
|---|---|---|
| LP himalayan | 0.95 / 0.92 / 0.88 | 0.81 |
| LP alpine | 1.00 / 0.89 / 0.92 | 0.88 |
| ET alpine (vs the Andes) | 1.15 / 1.16 / 1.16 | 1.17 |

Block means fall by −764 / −1,022 / −304 m (ADQ-80 allows this).

## 12. The full-sheet build (R91, R92: ADQ-97, ADQ-98; chain L)

**The pipeline** (all per sheet, one tracked run at a time; chain `c1_s12_chain_l_v1.sh`, three self-resuming passes):
- **Stage C v6** (`l3_uplift_field_v6.py`): R91 margins as foothills/hinterland; enclosed holes; lone family areas; a
  start-height floor.
- **Stage D v6** (`l3_mountain_lem_v6.py`): the full sheet; plains held as base level; mountain groups in exact
  independent tiles with checkpoints; isotropic tiles; hill rescale.
- **Stage E v1** (`l3_glacial_v1.py`): the glacial pass.
- **Stage F v1** (`l3_plains_stage_v1.py`): the carve pilot's plains pipeline on the whole sheet, plus deltas.
- **Plates:** `plates_sheet_build_v1.py`.

**What eight scratch window tests found** (LP 1,600 × 2,300 at y 1000, x 3300 — the fjordland, the glacial chunks, a
range and a delta; all in the scratchpad, none tracked):

1. **Hills were pressed flat against their cap** (record + 100 m). Their free relief runs 20–50× the authored hill
   relief. Driver v6 rescales each hill component to its record p99, clip [0.002, 5]; the at-cap share is now 0.4%.
2. **The linear rescales amplified cells eroded below the component base**: a lone at 1,010 m reached −81 m. The
   rescale now acts on the growth above the base only, and domain cells are floored at min(start, 1 m).
3. **The glacial pass created cirques below sea level** at low fjordland heads, and it listed pre-existing hollows as
   basins. The fixes:
   - cirques only at heads ≥ 500 m, with their floors ≥ min(head, 1 m);
   - a basin counts only where the pass deepened the fill by more than 0.5 m;
   - trough and cirque distances in the local cell metric.
4. **Plains trunk valleys reached 270 m** in mountain districts: the pilot applied its partition cap before the ×3
   lever. The quiet-class depth is now capped after the lever at twice the partition cap (180 m on plains).
5. **The conservation left isolated block deficits** (−164 m): the σ-1-block smoothing diluted them. The 25 m soft
   conservation now iterates on aligned blocks (up to 8 passes).
6. **E-W COMBING.** The native cell on high-latitude sheets is up to about 2.4:1 (LP north: 0.93 km E-W × 2.25 km N-S).
   - With free incision (acc 0) every lone combed into E-W stripes (probe 4: comb index 0.40). Lones now take their
     family's channel-initiation area (comb 1.06–1.12); the summit rescale leaves one summit and no mesa (top-3% share
     0.001).
   - Ranges showed the same hatching, more weakly. Every Stage D tile whose aspect is ≥ 1.25 now runs on a grid
     resampled E-W to its N-S length, then returns by linear interpolation.
7. **Square pits inside ranges.** The brush gaps inside a circle, with their small plain cores, sat in a funnel of low
   uplift (the v13 heights dip about 20 px around each gap). The funnel floor drew straight radiating D8 lines. The fixes:
   - enclosed holes (≤ 1,000 km², ringed only by mountain-stage or protected ground) join the Stage D domain;
   - they take 0.85 × the range's uplift;
   - the funnel is filled by a 49-px closing of the uplift, faded over 24 px.

   Larger enclosed basins keep their plain treatment.
8. **Native start heights below sea level** on coastal stamps (the v13 base after the Stage G feather). The land start
   is now floored at min(record, 0.5 m).

**Last window test** (test 7/8 state; the chain uses test 9's Stage C). Every gate is green:
- **D:** protection and held cells bit-exact, ceiling zero exceedance, at-ceiling < 5%, one summit per lone,
  outlet-connected.
- **E:** protection bit-exact, only lowering, lone summits kept, land above sea.
- **F:** protection, record protection, channel beds and cliffs bit-exact; no NaN; land above sea; outlet-connected.
- **Bands vs Earth** (relief-relative): alpine 1.31 / 1.14 / 1.27 with hull 1.17; fjord 1.30 / 1.05 / 1.28 with hull
  0.67.
- **Cliffs (R23-3):** 7.0% of this coast, drops p50 171 m.

**Chain L, the first sheet run (LP; superseded — kept as record).**
- **Generations:** `uplift_field_20260925_v6_{lp,ela_tarem}`, `mountain_lem_20260925_v1_lp`, `glacial_20260925_v1_lp`,
  `heights_v17_20260925_v1_lp`, `plates_v17_20260925_v1_lp`.
- **Stage D:** the domain is 4.12 M px in 1,374 groups, run as 125 tiles in 29 min (steps p50 254, none capped).
  - Range comps rescale by 0.24–0.59, one at 1.37; the range mean falls 4,319 → 3,384 m (ADQ-80).
  - The block-mean change is p50 −606 m, min −3,485 m.
  - Every gate is green except **ceiling zero exceedance: 1 px**. It is a Riftlands hill (record −176 m, cap −76 m)
    that the new 1-m floor lifted to +1 m. Fixed in **driver v7**: the floor is capped at the ceiling.
- **Stage E:** 800,000 km of glaciated trunk, 36,452 heads, 2,922 trough-lake candidates (the largest 3,900 km², floor
  near sea level behind a 112 m sill, in the northern fjordland). All gates green, 44 s.
- **Stage F:** all gates green, 248 s.
  - **Cliffs:** 4.49% of the coast, drop p50 248 m (R23-3's 3–5% / 100–300 m).
  - **Plains band relief:** 3.9 / 7.6 / 16.6 → 4.4 / 10.6 / 20.6 m.
  - **Lowland features:** 1,424 meander reaches (sinuosity 1.75, 5,324 oxbows), 8,348 fans, 16 deltas.
  - **Riftlands floor:** released (241,586 px) and carved by −70 / +37 m.
  - **Lake beds:** 5 bodies, the deepest 1,624 m (0.8 √A on the Carrand system).
- **Plate review:** the ranges read as dissected mountain country beside the Himalaya and Alps windows. The R91
  **foothill band combed into parallel E-W channels**: the foothill uplift is a planar exponential ramp, and the dense
  6 km² initiation lets D8 draw consequents. **Stage C v7** fixes it:
  - seeded ±50% / ±30% noise on the foothill / hinterland ramps;
  - 15 m of start roughness on the margins;
  - a foothill channel-initiation area of 12 km².

  The focus test shows irregular dendritic foothills.

**Chain L2** (`c1_s12_chain_l2_v1.sh`), the candidates for the author: `uplift_field_20260925_v7_<slug>` →
`mountain_lem_20260925_v2_<slug>` → `glacial_20260925_v2_<slug>` → `heights_v17_20260925_v2_<slug>` →
`plates_v17_20260925_v2_<slug>`, for LP and Ela Tarëm.

**Chain L2 + L3: the candidates** (LP: `heights_v17_20260925_v2_lp`; Ela Tarëm: `heights_v17_20260925_v3_ela_tarem`,
driver v8 re-assembled from the L2 tiles after one twin-topped lone; plates `plates_v17_20260925_{v2_lp,v3_ela_tarem}`,
copies in `Review/overlays and ai output/S12_sheet_build/`; scores `v17_window_scores_20260925_v2`).

**All gates are green on both sheets, in every stage.**

| | LP (v2) | Ela Tarëm (v3) |
|---|---|---|
| Stage D domain / tiles / time | 4.11 M px, 125 tiles, 31 min | 2.35 M px, 52 tiles, 15 min (+ 1.5 min re-assembly) |
| range mean, record → build | 4,319 → 3,391 m | 2,975 → 2,548 m |
| block-mean change p50 / min (ADQ-80) | −601 / −3,508 m | −328 / −5,141 m |
| R91 margins: rescale p50, mean rise | 0.45, +499 m | 0.63 |
| enclosed holes | 257 (11,756 px) | 186 (11,841 px) |
| glacial trunks / heads / trough-lake candidates | 800,043 km / — / 2,935 | 40,706 km / — / 218 (snowline proxy only) |
| plains band relief (2–6 / 6–15 / 15–40 km), record → build | 3.9 / 7.6 / 16.7 → 4.8 / 11.3 / 21.4 m | 3.7 / 7.0 / 17.2 → 5.2 / 13.5 / 28.0 m |
| cliffs: coastline share, drop p50 (R23-3) | 4.49%, 248 m | 3.99%, 212 m |
| meanders / oxbows / fans / deltas | 1,423 / 5,365 / 8,290 / 17 | 819 / 3,016 / 1,222 / 9 |
| lake beds: bodies, deepest | 5, 1,624 m (the Carrand system, 0.8 √A) | 2, 762 m |

**Calibration windows**, cropped from the full sheets with the confirmation instrument, relief-relative:
- **LP himalayan:** 0.97 / 0.93 / 0.88, hull 0.93 — PASS.
- **LP alpine:** 0.99 / 0.89 / 0.95, hull 1.02 — PASS.
- **ET alpine:** 0.82 / 0.87 / 1.11, hull 0.82 — PASS.
- **LP fjord (never calibrated):** 1.48 / 1.16 / 1.52, hull 0.58 — over-dissected.

**Known artifacts for the author (ADQ-99):**
1. **Dissected-upland ranges comb** into diagonal gully texture. Their initiation area (6 km²) is about 2 px, at grid
   scale; the dissected family was never in the calibration sweep.
2. **The fjord family is over-dissected** (above). Its calibration was always Stage E's.
3. **Plains inside mountain districts** (recipe pre-relief 0) carry long straight D8 channels.
4. **Faint rings around the filled brush gaps** (the 49-px square closing).
5. The plates' header says "v17d" for ET's record; its partition is v17e (label only).
6. Trough-lake depth is reported as the total fill depth; near deep pre-existing basins that overstates the created
   depth (reporting only).

## 13. The R93–R99 build, its critical review, and the candidates (chains N, N4, P, Q, P2, Q2, Q3; 2026-09-26)

The author's R93–R99 asks (the full sheets with plains uplifts, cliffs and carving; the fjord uplands; lone-cluster
uplands; cliff shares; super rivers; island and plains variety; two canyon systems) were built on LP and Ela Tarëm in
chain N and N4 (the v1/v2 generations), then **reviewed critically against the references before showing them**, as the
author asked. The review found six problems; each was fixed at source in new producer versions and both sheets were
rebuilt. A second review of ET v3 (chain P) added the canyon apron (ET v4, chain P2); LP was rebuilt once more for a
stamp-less island lifted to 4,284 m (LP v4, chain Q2) and re-fitted for two twin-topped plateau lones (LP v5, chain Q3).
Everything is recorded in `CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md` §4 (F30–F39) and §6 (D18–D26).

### 13.1 The pipeline of the candidates

Stage C (ET: `l3_uplift_field_v15.py --canyon-apron 0.3`; LP: `l3_uplift_field_v14.py`) → Stage D v13
(`l3_mountain_lem_v13.py`; LP `v14`) → Stage E v2 → Stage F v6 (`l3_plains_stage_v6.py`) → drainage integrity v3 → routing QA v2
→ sheet plates v3 → review sites and review crops → (LP) the R94 fjord review. **Candidates: ET `*_20260926_v4_ela_tarem`
(chain P2), LP `*_20260926_v5_lp` (chain Q3, on chain Q2's field and tiles)**; plates `Review/overlays and ai output/S12_sheet_build_v3/`. ET v3 (chain P)
is the set the second review measured; v4 differs only by the canyon apron (F38).

### 13.2 What the critical review of v2 found (Ela Tarëm, chain N4)

A new measure for the fidelity specification's point 4 ("no carpet of parallel scratches"): the **texture coherence**
of the high-pass relief on rough ground, resampled to the build's coarse axis, with the ETOPO anchors at the same
spacing (Alps 0.30, Andes 0.29, Himalaya 0.27, Norway 0.36, Southern Alps 0.37).

| finding | evidence | fix (v3) |
|---|---|---|
| The dissected ranges combed (v1) and then crumpled (v2) | ET-R07: v1 0.48–0.51, v2 0.39–0.41 with no trunk valleys; Andean and alpine sites 0.28–0.30 | family roughness v2: start relief + erodibility variation, no uplift variation (window 0.375, valley hierarchy kept; 11 window tests) |
| Flat summit mesas | 1.01% of every range flat AT its envelope (up to ~5,000 km²); 9.2% of hill cells on the cap | a soft ceiling (tanh knee) under the unchanged hard guard |
| Canyons read as raised tablelands with no main canyon | beside the Colorado Plateau ETOPO at the sheet's 1.9 km/px | an entrenched-meander trunk course; a more organic outline and escarpment; a rough start; a varied caprock; an **inner gorge** (window: depth p50 1,537 m, half-width 6.8 km) |
| Lone-cluster uplands were thin uncarved rings | 25–50 km skirts; 16% of cells cut > 100 m | membership 45 km (clusters merge across the gaps and to the near range), erodibility 3.0, 25 Myr (window: 56% > 100 m, 40% > 300 m) |
| Islands were low smooth domes | island 6 (100,000 km², "hilly") peaked at 556 m | peaks scale with size; 1–5 highland centres; 12 Myr (island 6: 1,175 m, three massifs, river valleys) |
| 9,939 plain cells below sea level (Stage F v5) | the antecedent carve's lateral spread | the spread bounded by the channel bed; the land floor after the super rivers |

Also found and declared: texture N-S elongated at high latitude on the anisotropic native cells (D20, declared like
D17); the canyon plateaus standing above the plains (D21 — fixed by the apron in ET v4, F38); radial "starbursts" at
enclosed margin valleys larger than the hole limit (D22, open: the tested fix made straight lines, F38); pass corridors
held as flat polygons (D23, ADQ-112).

What already met the references on v2: the Andean and alpine ranges' texture; plains with dendritic valleys; drainage
(alignment index 1.82 in the Earth band 1.47–3.65; density 0.28 km/km² in 0.18–0.29; 96% of rivers and 99.7% of large
rivers in valleys); the super river (1,882 km of valley, sinuosity 1.36, 138 oxbow scars, 4 distributaries); island
cliffs at 20.0% of the island coastline by length (R96), drops 119–278 m; 1,096 meander reaches, 4,579 oxbows, 1,292
fans, 23 deltas.

### 13.3 The candidates (ET v4 chain P2, LP v5 chain Q3)

Surfaces: `drainage_integrity_20260926_v4_ela_tarem/ela_tarem_elev_integrity.npy` and
`drainage_integrity_20260926_v5_lp/lp_elev_integrity.npy`. Plates in `Review/overlays and ai output/S12_sheet_build_v3/`:
the sheet overview and 1:1 sites (`<slug>_v17_*`), `ela_tarem_review_v2_vs_v4.png` (the review's before/after),
`ela_tarem_since_S12-5.png` and `lp_since_S12-5.png` (against the candidates signed off last). The review crops beside their
references are `plates_review_20260926_{v4_ela_tarem,v5_lp}`, and the R94 fjord review is `plates_fjord_review_20260926_v5_lp`.

| | Ela Tarëm v4 | LP v5 |
|---|---|---|
| Stage D gates | all green | all green but one: one summit per lone fails on lone 148 (30 px, D24, ADQ-113) |
| Stage E, F, integrity gates | all green (land above sea included) | all green (land above sea included) |
| range mean, record → build | 2,975 → 2,417 m | 4,319 → 3,263 m |
| range cells at the ceiling (max per range) | 0.43% (v2: 1.01% flat on every range) | 0.15% |
| texture coherence at the review sites (Earth ranges 0.27–0.37) | R07 0.363, dissected 0.313, glacial 0.364, Andean 0.282, alpine 0.299 (v1 up to 0.51) | himalayan 0.275, alpine 0.370, range 0.331; fjord site 0.439 (more oriented than Norway's 0.36; D17, D20) |
| uplands carved > 100 m / > 500 m (all upland types) | 50% / 25% (v2: 30% / 12%) | 40% / 18% |
| lone-cluster uplands | 643,163 cells, 12 groups | 880,826 cells, 50 groups |
| islands (generic) | 22; island 6 now 1,175 m with highlands and valleys (v2: 556 m) | 159 (16 "flat"); stamp-less peaks ≤ 2,000 m |
| canyons (R99) | 2 systems on a regional apron; inner gorge on 670 trunk cells, depth p50 1,183 m (max 1,704), half-width p50 5.8 km | — |
| super river (R97) | mouth y1103 x1145, 53,137 m³/s, 1,862 km, sinuosity 1.36, 138 oxbow scars, 59 km delta | mouth y1221 x3092, 24,234 m³/s, 1,406 km, sinuosity 1.28 |
| cliffs (R96) | islands 20.0% of the coastline by length, drops 119–278 m | islands 20.0% |
| lowland features | 1,104 meander reaches, 4,480 oxbows, 1,562 fans, 22 deltas | 1,483 meander reaches, 6,099 oxbows, 4,110 fans, 21 deltas, 5 lake beds (deepest 1,624 m) |
| glacial trunks / heads | 35,583 km / 3,158 | 862,926 km / 42,174 |
| drainage integrity: depressions → unresolved | 18.7% → 0.25% of land (53 residual) | 16.5% → 0.18% (2,092 residual); worst 8,000–10,600 km², 1.0–1.2 km deep (D16, ADQ-109) |
| routing QA: grid alignment (Earth 1.47–3.65), density (0.18–0.29) | 1.82, 0.274 km/km² | 2.05, 0.262 km/km² |
| rivers in valleys / large rivers | 96.4% / 99.7% | 97.0% / 99.5% |

**What still falls short of the references** (all declared in the audit §6; none is hidden by the numbers):
radial starbursts where a range encloses a large margin patch (D22, most visible on LP's alpine range); pass corridors
held as flat plates (D23, ADQ-112); smooth level remnants on the fjord plateau and the missing knobby scour texture
(D25, D17); tiny lone stamps as spikes and isolated lones as rings (D26); the far north's 3–4:1 native cells (D20); the
deep intermontane basins (D16). The fjord coast itself is the author's drawn water: the carved troughs stay dry above sea
level, so the coast cannot fragment into Norway's narrow inlets without a coastline change.

**Added at the handoff check (2026-09-26).**
- **D27: plateau hills held on the R19 cap.** On ET v4 19,109 hill cells (8.3%) are held there, on LP v5 32,564 (6.7%).
  They are mostly hills beside the new uplands, lifted onto the plateau with their ceiling left behind. They read as
  smooth, uncarved patches of up to about 1,900 px. The fix is a driver v16 that resumes the same tiles.
- **The R94 fjord band on LP v5:**

  | surface | hull deficit | carved > 300 m | carved > 500 m |
  |---|---|---|---|
  | final | 328 m | 31% | 22.5% |
  | Norway | 311 m | 27% | 10.5% |

  That is about 0.7 of Norway's dissection relative to the plateau's height (ADQ-104).
- **F30 corrected:** R07 tests C and D measured 0.515 and 0.407.

The record is `CEAROI_S12_HANDOFF_2026-09-26.md` and the audit's handoff-check block.

**Host note.** The machine crashed native several times tonight (0xC0000005 and 0xC0000409): LP's Stage F failed five
of six attempts at random points before passing, and LP's Stage D once in its last seconds. Every surviving generation
passed its gates; every PROVENANCE names its own run.

