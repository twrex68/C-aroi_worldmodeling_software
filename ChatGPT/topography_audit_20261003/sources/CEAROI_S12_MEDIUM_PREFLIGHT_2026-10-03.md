# Cëaroi S12 — the medium-update pre-flight (2026-10-03)

The integrator, under R120 (the order: the medium update → fjords carved to the sea → bathymetry → GIS conversion →
final layers / tuning loop), R121–R125, and audit F104–F120.

## 1. What the medium update changes, and where

| item | ruling | producer (flag) | sheets |
|---|---|---|---|
| straight family-boundary edges (D40) | R120/R121-1 | Stage C v23 `--family-warp 25,120 --family-blend-km 12` | all eleven |
| canyon and plateau support edges | R121-1, R121-3 | Stage C v23 `--support-taper 8` | all eleven |
| the author's fjord districts as the R94 upland (the whole district, R125-1) | R121-4, R122-1, R125 | fjord regions v5 `--districts` (Kal Torith `--axis spine`) → Stage C v23 `--fjord-regions` | LP, Kethara, Arisca-Ulthwain, Kal Torith, Ela Tarëm, Maris, Sironia |
| LP-level fjord detail | R117-10 | driver v39 `--fjord-detail` (the Kethara G5 set) | the fjord sheets except LP (LP is the level) |
| grid-driven orientation (combs) | R121-1 | driver v39 `--erod-bands strike=local` (D8) + `--fit-texture-preserve` | all eleven |
| plateau-core guard; range-front apron | R121-3; ADQ-137 a | seam v6 `--plateau-core-guard 0.40 --range-apron 0.30` | all eleven |
| raised mountain interiors, pass plains, lakes, outlet valleys | R121-2, R123, R124, R117-7, R117-9 | interiors v11 (three passes; the flag set in F120) | all eleven (Farhold exempt) |

Not in this update:
- the R117-1 fjord carving to the sea (it follows; `l3_fjord_extension_v1`);
- the plains comb (F118: a metric artefact; plains v9 runs with its flags off);
- D46 (judged on the plates);
- Farhold (exempt; untouched).

## 2. The chain

`scripts/c1_s12_medium_chain_v1.py <slug> <tag> <work>`. Each sheet is rebuilt from its own recorded arguments, frozen from
the F80 candidates' provenance in `scripts/s12_medium_stage_args_v1.json`, on the current producers plus the flags above:

> fjord regions v5 → Stage C v23 → Stage D v39 (every tile re-grows) → seam v6 → E v5 → F v9 → spike grade → sea-cliff collapse
> → interiors v11 A → integrity v5 → B → integrity v5 → B2 → integrity v5 (**the candidate**) → QA v4 → plates → review
> plates → fjord review → hill-cap and sea-cliff checks.

- Every step is a tracked run, and a killed chain resumes.
- Before the pilot, a runner checks that each latest producer reproduces the version that built the current candidate, with the old arguments and no new flags, on Ela Tarëm's real inputs.

## 3. Hours (from the recorded Stage D tile times; the other stages about 1 h per sheet)

| sheet | Stage D tile-hours as last grown | note |
|---|---|---|
| Ela Tarëm | 2.8 | the pilot; a new fjord district (south tip) |
| LP | 18.2 | district 8.39 M km² (was 5.06) |
| Kal Torith | 15.5 | small cells; the spine profile |
| Maris | 13.1 | one ~37 M-cell tile; coarse axis; a new district |
| Sironia | 12.9 | small cells; three new districts |
| Kethara | 9.1 | district 4.45 M km² (was 2.42) |
| Alturasia | 4.6 | the low basin is exempt (its mask is tracked first) |
| Arisca-Ulthwain | 3.0 | district 4.56 M km² (was 0.09) |
| Karas Guran | 2.3 | |
| Kal Ushar, Polnaria | 1.2 each | |
| **total** | **84** | + 20–30% for the enlarged fjord uplands; wall time with 14 workers is less |

**Estimate:**
- The Ela Tarëm pilot takes about 3–4 h end to end.
- The ten other sheets take about 3–4 days of serial compute, one sheet at a time, each archived and registered.

## 4. Order and gates

1. **Ela Tarëm pilot** (`20261003_m1`). Every chain gate must be green:
   - Stage D's nine;
   - the seam;
   - interiors: `outlets_complete`, the notch ≤ 1 km, the crest-change gate 0 m, lake containment 0;
   - integrity's hard gates;
   - the 1,100 m sea-cliff gate;
   - the hill cap.

   Then the integrator checks the plates and the like-for-like windows against Earth (Norway for the fjord district, an intermontane basin, the reference ranges), and checks for changes on cells that should not move.
2. **The author reviews the pilot plates.** This is where the look of the raised interiors, pass plains, outlet valleys, comb repairs and the new fjord upland is judged, and where D46 is judged.
3. **On the author's word:** the ten other sheets, in the order Kal Ushar, Polnaria, Karas Guran, Arisca-Ulthwain, Alturasia, Kethara, LP, Sironia, Kal Torith, Maris (short first; the long small-cell sheets last).
   - Defects found on rolled sheets are recorded, not fixed, unless the author asks.
4. Then the fjord carving (R117-1), the rivers re-derived from the terrain (R121-5), the stitch b2, and the bathymetry.

## 5. Known residuals carried into the pilot

- LP keeps 3 large in-mountain endorheic basins (two continents; R117-9 allows one each).
- Some outlet valleys cut up to about 3 km into the flanks beside narrow cols; the cut through the col itself is at most 1 km.
- D42: a rare straight partition corridor edge.
- D46: the dotted lattice in the coastal record.
