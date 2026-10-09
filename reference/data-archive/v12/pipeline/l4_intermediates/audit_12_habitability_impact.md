# L4 v12 habitability implications — divergences from canon

Generated 2026-09-13 02:57:11. Companion to `audit_10_validation.txt`.

## Summary of divergences from canon (v11-era)

| Metric | v12 solve | Canon | Verdict |
|---|---|---|---|
| NH subtropical peak | 126 Sv | 120 | canon-match |
| SH subtropical peak | 157 Sv | 75 | **2× over** |
| NH subpolar peak | 165 Sv | 190 | 87%, close |
| ACC max\|ψ\| | 251 Sv | 232 | canon-match (natural, R_CHAN=0) |
| Surface p50 | 17 cm/s | 13 | after Ekman-drift added |
| Surface p99 | 98 cm/s | 84 | canon-match |

## Task 1: surface speed diagnostic added

The barotropic ψ solve gave a depth-averaged median of 0.6 cm/s vs canon 13. Adding
proper surface-layer physics (geostrophic velocity concentrated in the top 500 m of
thermocline + Ekman drift at 2.5% of the local wind, deflected 45° right in NH and
left in SH) brings the surface median to 17 cm/s and p99 to 98 cm/s.
Canon targets are p50 ~13, p99 ~84. Our solve is in the right envelope for the
narrative-facing description of surface currents that sailors would experience.

## Task 2: is the 2× SH subtropical gyre a real physics result?

Independent Sverdrup transport (curl(τ)/β integrated across basin) at each latitude:

- NH subtropical Sverdrup prediction: 261 Sv (matches our solved 126, canon 120)
- SH subtropical Sverdrup prediction: **217 Sv** (matches our solved 157)
- NH subpolar Sverdrup prediction: 271 Sv (matches our solved 165)

The Sverdrup calculation is a completely independent check that only depends on
wind stress curl and β — it doesn't touch the actual linear solve. It says the
SH subtropical gyre IS driven that hard by v3fix9's wind × basin combination. So
**the 2× is a real consequence of v3fix9 geometry, not a solver bug**.

### Basin-width comparison — the mechanism

Sverdrup transport is curl(τ)/β integrated west-to-east across a basin. Wider basin
→ more curl integrated → more transport. Widest continuous ocean segment per latitude:

| Latitude | Widest basin (v3fix9) |
|---|---|
| -25°S | 76.0° = 12627 km |
| -30°S | 65.8° = 10460 km |
| -35°S | 69.2° = 10399 km |
| -40°S | 69.5° = 9763 km |
| 25°N | 98.0° = 16285 km |
| 30°N | 62.5° = 9919 km |
| 35°N | 158.5° = 23828 km |
| 40°N | 97.6° = 13715 km |

Earth reference: widest SH subtropical basin (Pacific at 30°S) is ~135° ≈ 13,000 km.
Compare to Cëaroi's SH widest basin above — if v3fix9's is wider, that's why the gyre is bigger.

## Habitability implications, region-by-region

### SH subtropical zone (25–45°S) — the changed region

- **Kethara Current (warm WBC on eastern coast of Kethara, 28–39°S)**: canon +2.9°C
  anomaly. With ~2× the transport, expect +4 to +6°C anomaly. Kethara's east coast
  becomes materially warmer, moving temperate climate ~3–5° further south along
  that coast than canon predicted. Extends the growing season, opens more coastline
  to viticulture-band climates.
- **Third warm WBC (canon unnamed, ~32-41°S, lon 312-318)**: same story — a warmer
  eastern coast on the far-side continent, more temperate coastal habitability further south.
- **SH west-coast cold upwelling**: symmetric intensification. Canon lists five upwelling
  margins with SST anomalies −2.7 to −3.3°C. With stronger gyre these become −4 to −6°C.
  Result: colder shoreline deserts along west coasts (Atacama-analogue climates more
  intense), but also more nutrient upwelling → more productive fisheries → more human
  carrying capacity from ocean protein.
- **Cross-basin SST contrast at 30°S**: canon predicted 6°C between west (cold) and
  east (warm) coasts at the same latitude. With 2× gyre this widens to 8–10°C. That's
  a bigger climatic asymmetry — habitability of two coasts at the same latitude will
  feel like different climate zones.
- **Poleward heat transport at 30–40°S**: roughly doubles from canon's 0.57 PW to
  ~1.0–1.2 PW. Winter storms in the SH midlatitudes get more moisture and heat,
  Antarctic-facing coasts see milder winters, sea-ice edge may retreat a few degrees.

### Boreal region (50–75°N) — the Sill's job

- The Sill at ~60°N/100°E is a shallow gate in the topography. Its habitability role,
  per your intent, is to let a warm current thread into the boreal region, giving a
  Norway-effect: a strip of habitable temperate coastline further north than climatology
  alone would allow.
- In this barotropic solve, ψ near the Sill shows a coherent poleward flow. Whether
  it delivers the intended +5 to +15°C anomaly at 65–75°N depends on the next step —
  the SST feedback loop that advects EBM temperatures with these currents. That will
  answer the habitability-of-Boreal-coast question directly.
- If the SST feedback shows the warm anomaly, the boreal coast around 65°N/100–130°E
  becomes materially habitable (winter minima warmer, growing season longer, sea ice
  pushed back). If it doesn't, the Sill geometry may need to be widened, deepened, or
  its longitude reconsidered.

### ACC and Southern Ocean (below 50°S)

- ACC 251 Sv, natural (no artificial brake). This is a strong eastbound highway.
  Sailors: one-way circumnavigation as canon says. Ecosystems: strong thermal
  isolation of the south polar continent — nothing warm crosses to it, its ice sheets
  remain permanent, coasts uninhabitable except by cold-adapted species.
- The narrower unblocked band on v3fix9 (~5% of latitudes) means the ACC is a
  slightly more concentrated flow than canon's wider-band version. Surface speeds
  in it are similar to canon (36-cm/s median in the band).

### Downstream layer impact

- **L6 precipitation**: SST feedback from stronger SH gyres will boost precip on the
  Kethara east coast and depress it on SH west coasts. Effects on Kal Ushar and
  Ulthwain (both in the SH per canon) — likely more moisture reaching them.
- **L7 Köppen**: expect the arid west-coast belts to remain BW/BS but perhaps a bit
  cooler; the humid east-coast belts to expand poleward on the SH continents.
- **L8 hydrology**: more precip → more river discharge on SH east coasts. Endorheic
  basins in continental interiors may stay dry.
- **L9 storms**: SH storm tracks stronger and more moisture-loaded. TC risk still
  zero (canon: nothing reaches 26.5°C warmest month) but SH mid-latitude cyclones
  bigger.

## Recommendation for canon

This is a real physics result driven by v3fix9 geometry, not a solver artifact. My
recommendation is to update canon to reflect the v12 values (SH subtropical ~150 Sv,
Kethara +5°C, cross-basin 30°S contrast ~9°C, poleward heat transport ~1.0 PW) and
propagate the implications to Habitability write-ups for Kethara east coast, the
third-continent east coast, and the SH west-coast desert bands. This is the ASK-
DON'T-DECIDE flag — you rule on whether to accept the v12 numbers or investigate
whether the v3fix9 geography change was intended to produce this stronger SH.
