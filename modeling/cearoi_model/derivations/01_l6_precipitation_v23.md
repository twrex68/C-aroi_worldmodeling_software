# L6 Precipitation — v23

**Script**: `scripts/l6_precip_v23.py` · **Checks**: `scripts/check_l6_shadows.py`
**Output**: `data/l6_precip_v23.npz` · **Figure**: `figures/fig_l6_v23.png`
**Supersedes**: `derivations/01_l6_precipitation.md` (v12), whose structure this keeps

---

## 1. What is kept from v12, and why

The parametric decomposition, and its reasoning. v11 attempted a full moisture PDE and a
Lagrangian back-trajectory scheme; both were costed and rejected, the first for producing 0 mm
interiors and 8000 mm windward coasts, the second for ~1.3 billion parcel-hours. Those
rejections still hold, and the project's goal — a world defensible to a scientifically aware
reader, and coherent fields to hang a globe on — does not need a moisture GCM.

    P = α · P_base(φ − φ_ITCZ) · f_moist · f_oro · f_ITCZ · f_sub · (1 + f_lake)

## 2. What changed, each from v12's own limitations list

### 2.1 Oceanicity is directional now — and solved, not assumed

v12 used `f_ocn = 0.15 + 0.85·exp(−d_coast/5000 km)` with `d_coast` from
`distance_transform_edt`: symmetric, so a continent's windward and leeward coasts received
identical moisture. Its own limitations list put this first. The v20 audit made it untenable —
we established that Cëaroi's northern coasts are cool because the westerly runs *along* them
rather than off the sea, and a symmetric oceanicity contradicts that directly.

Moisture is now solved with the same upwind operator used for the ocean anomaly, the air
temperature and the sea temperature:

    u · ∇M + λ M = E(x, y)
    λ = (1 − r_land)/τ_rain + max(w_uplift, 0)/H_q

- **E** is evaporation, scaling with saturation vapour pressure at the surface — so **this
  chain's SST field, including the three warm northern seas, is the moisture source**.
- **τ_rain = 9.1 days**, Earth-calibrated: 25 kg/m² precipitable water against ~1000 mm/yr.
- **r_land = 0.40**, the continental recycling ratio. Without it a first run put 48.6% of land
  below 250 mm/yr — a desert planet — because nothing resupplied an air mass past the coast.
- **H_q = 2.5 km**, the moisture scale height: the second term is the rate at which a column is
  lifted through its own moisture depth, so rainout happens where air climbs. At the 0.05 m/s
  uplift cap that is a ~500 km decay. This is what makes a rain shadow; without it the
  windward/leeward contrast was 1.2× because depletion by time alone has a 13,000 km decay
  length and cannot tell a coast from its hinterland.

Upwind discretisation makes the operator an M-matrix, so M is bounded and positive with no clamp.

### 2.2 Spherical distance

v12's `distance_transform_edt` on a lat/lon raster violates invariant 1 (wrong by 1/cos φ — a
factor of two at 60°). The moisture solve has no distance term at all; the lake term uses a
KD-tree on 3-D unit vectors.

### 2.3 Air density

Cëaroi's surface air is 1.42 kg/m³ against Earth's 1.225, so a given uplift carries ~16% more
moisture. v12 listed this as improvement #2 and never applied it; the orographic term carries it.

### 2.4 The subtropical trough was counted twice

v12 subtracted 350 mm at |φ| = 25 in `P_base` **and** applied `f_sub`, which halves
precipitation at the Hadley descending latitude — the same physics twice. With 27% of Cëaroi's
land in the 25–40° band it drove that band to a median of 213 mm against Earth's ~500. The
`P_base` trough is removed; subsidence is `f_sub`'s job alone.

### 2.5 Thirty-Earth-day months

Per the author ruling. Cëaroi's year is 620 Earth days, so it has **20.67** such months, not
twelve. Twelve orbital phases are solved and resampled onto that calendar, so L7 counts Köppen
months without re-deriving anything.

## 3. Two accounting bases — they differ by 1.7× and must not be confused

| field | meaning |
|---|---|
| `P_cearoi_year` | mm per **620-Earth-day** year — "how much rain falls here", and the basis canon's 980.6 mm land mean refers to, since v12 computed over twelve months of a Cëaroi year |
| `P_earth_year` | mm per **360 Earth days** = 0.581 × the above — the basis Köppen's thresholds are defined on |

**L7 must use `P_earth_year` for every threshold.** Land mean: 980.6 (Cëaroi year) = 569.4
(Köppen basis).

## 4. Results

Calibration α = 0.8585 against canon's 980.6 mm.

Area-weighted over land (invariant 2 applies to statistics, not just sums — an unweighted cell
count reported 48.6% arid where the area-weighted figure is 31%):

| | value | Earth |
|---|---|---|
| p10 / p50 / p90 | 106 / 763 / 2530 mm | — |
| below 250 mm | **31%** | ~33% arid/semi-arid |
| above 2000 mm | 17% | — |

By latitude band, against Earth's land medians:

| band | Cëaroi land % | p50 mm | Earth p50 | frac < 250 |
|---|---|---|---|---|
| 0–10 | 22.8% | 1233 | 1800 | 9% |
| 10–25 | 27.4% | 1072 | 700 | 17% |
| 25–40 | 26.7% | 187 | 500 | 56% |
| 40–55 | 9.5% | 1230 | 650 | 2% |
| 55–70 | 5.6% | 884 | 450 | 27% |
| 70–90 | 8.0% | 106 | 200 | 96% |

Cëaroi carries **50% of its land inside ±25°** (Earth 28%) and only 23% poleward of 40° (Earth
51%), so a subtropical-heavy, desert-heavy distribution is a **geography** result, not a bias.

## 5. The checks that matter to a reader with a map

`check_l6_shadows.py`. The windward/leeward *coastal* ratio used during development was the
wrong benchmark — Bergen (2250 mm) against Stockholm (540) is coast against interior across a
mountain range, not coast against coast; Halifax is a leeward coast and still takes 1400 mm.

**Rain shadow**, mid-latitude ranges, 20–150 km either side:

    upwind 916 mm · downwind 352 mm · ratio 2.61
    Earth mid-latitude ranges: 3–5× typical, ~10× at the Cascades

**Inland gradient**, mid-latitude land (mm per Cëaroi year):

| from coast | windward | leeward |
|---|---|---|
| 0–150 km | 1093 | 824 |
| 150–400 | 855 | 602 |
| 400–800 | 588 | 423 |
| 800–1500 | 247 | 209 |

Windward stays ~30% above leeward at every distance, and both decay 4–5× over 1500 km. The
shape matches Earth; the shadow ratio sits at the low end of Earth's range.

## 6. Known limitations, honestly

1. **Shadow ratio 2.6× against Earth's 3–5×.** The right sign and order, the low end of the range.
2. **No convective closure.** `f_ITCZ` is a Gaussian band, not a moist-static-energy calculation.
3. **The ITCZ migration envelope has a visibly sharp edge** near ±20° in the seasonality field.
   Earth's monsoon margins are also sharp (the Sahel), but if L7 draws a suspiciously straight
   biome line near ±20°, this is where it came from.
4. **The moisture sink uses annual-mean uplift** so one factorisation serves all phases; the
   per-phase uplift still drives `f_oro`.
5. **No interannual variability**, no ENSO analog, no snow/rain partition (that is a later
   diagnostic).
6. **Inherited from the frozen v23 chain**, whose outer loop does not converge; northern coastal
   SST carries a **±1.5 °C** band (see `SCOPE_AND_STOPPING.md`), which propagates here.

## 7. Habitability bias, logged per the standing ruling

`P_base`'s mid-latitude storm-track peak is **1500 mm/yr against Earth's ~1000**, inherited from
v12 where it was chosen to widen the C/Df bands. Kept for continuity. It is the single largest
thumb on the scale in this layer, and it acts on the 9.5% of land in the 40–55° band.


---

## 8. Monsoon (added v25/v26)

v12's limitation #2 — "no convective closure" — was still true through v24, and L7 made the
consequence unmistakable: **Csa covered 14.2% of land where Earth's is 1–2%, and Cfa covered
0.3% where Earth's is 4–5%.** Every subtropical margin was summer-dry; no China, south-east US
or southern Brazil analog existed anywhere on the planet.

The missing mechanism is the seasonal land–sea thermal contrast: land heats faster than water in
summer, the thermal low draws moist maritime air inland, that air converges and rains; in winter
the contrast reverses and the flow is offshore and dry.

    dT    = T_land(local equilibrium) − T_ocean(nearest ocean cell, same phase)
    gate  = clip((dT − 5 K) / 15 K, −1, +1)
    f_mon = 1 + A · gate · exp(−d_coast / 1500 km) · min(M/M_ref, 1.2)
    A     = 2.0 where gate > 0 (wet),  0.6 where gate < 0 (dry);  floor 0.4

**Two errors, both caught by the diagnostics rather than by reading the code.**

1. **dT was first read off the SOLVED air temperature**, giving a p90 under 3 K. That field is
   the *response*: the air solve has already coupled land to the upwind ocean before the index
   sees it. The gate never opened, `f_mon` only ever suppressed, and the calibration rescaled
   the planet by 1.85× to compensate. Read off the **local equilibrium** — the forcing — the
   contrast is 7–12 K at p90 and up to 29 K, the order Earth's monsoons run at (India sits
   15–20 K above the Arabian Sea in May–June).
2. **A symmetric amplitude over-dried the winter.** With A = 2.0 both ways, B rose from 43% to
   52% of land and Cfb collapsed from 3.1% to 0.2%, because winter precipitation was cut by up
   to 85% anywhere land was cooler than the sea — which is most land in winter. The asymmetry is
   physical, not convenient: the summer monsoon is **moist convection**, where latent heat
   release amplifies the circulation that produced it; the winter monsoon is **dry subsidence**
   with no equivalent feedback.

**Stated limitation.** L5 provides one annual wind field, so the winds do **not** reverse
seasonally. What is modelled is the thermal-contrast forcing and its precipitation consequence,
not the reversal of the flow, and the moisture feeding it still arrives along the annual-mean
wind. A true monsoon reverses; this one does not.

**Effect.** Seasonal land-mean precipitation rate now swings 444 → 1057 mm/yr across the orbit
(was ~1.5×, now 2.4×), with α = 0.858 — the term redistributes rather than rescales.
