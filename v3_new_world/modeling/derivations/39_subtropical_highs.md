# Derivation 39: oceanic subtropical highs in L5, and the chain re-run

**2026-09-22. S10 step 9. Ruling R71.** The author: *"build in subtropical highs to lf then re run
to see what it suggests about q 1 and 2."*

- **Q1:** adopt the lag alone, or lag + upwelling.
- **Q2:** ADQ-33.

## 39.1: Prior work (§3a)

- **Legacy L5 v17/v20:** a zonal-mean surface-pressure belt with a subtropical high at 31°. It is
  **zonal only**.
- **Build spec:** "subtropical high 25.3°", migrating with the season.
- **Neither** has oceanic anticyclones, the closed cells over the ocean basins.

## 39.2: The build

**winds v5** (`c1_l5_winds_v5.py`) adds one term to v4:
- The pressure anomaly is p_H = A_H(t)·exp(−((|φ|−φ_H(t))/10°)²)·(O − ⟨O⟩_row).
- O is the ocean mask smoothed at basin scale (1,000 km). The row mean is removed, so the R51-3
  zonal belts are not double-counted.
- φ_H = 25.3° plus 0.4× the lagged circulation shift.
- A_H is 1 + 0.4× the hemisphere's lagged season.
- It enters the same geostrophic + Ekman-turning + friction construction as v4's thermal pressure.

**v5 was SUPERSEDED before use.** The basin smoothing and row-mean removal diluted it: a 1,000 Pa
amplitude realized only ~150–210 Pa of interior-to-coast contrast, which gave ~1 m/s of wind.

**winds v6** (`c1_l5_winds_v6.py`) anchors the realized annual contrast between the basin
interior and the eastern-boundary coast at 15–35° to **800 Pa**. That is the Earth annual-mean
analog (the Pacific High at ~1020–1025 hPa, the California coast ~1013–1015). The amplitude comes
out at 4,261 Pa, and the maximum |p_H| is 3,689 Pa.

## 39.3: The winds

| annual equatorward wind | NH 15–35°: eastern / western boundary | SH 15–35°: eastern / western boundary |
|---|---:|---:|
| winds v4 | **−0.52** (wrong sign) / +0.33 | −0.36 (wrong sign) / +0.53 |
| winds v6 | **+0.97** / −0.35 | **+1.14** / −1.48 |

**v4 had the eastern-boundary winds backwards.** v6 has Earth's sign in both hemispheres. The
magnitude is ~1 m/s against Earth's 3–6: v4's land–sea thermal term opposes it, and friction takes
0.6.

**Stress change against v4:** RMS 12% in τx, 24% in τy, 5% in the curl. Ocean |τy| rises 4×.

## 39.4: The ocean re-solved

`c1_l4_ocean_repointed_v7.py`, flat bottom, freeze `exp_sth_v11` → `rf1/l4_ocean_20260922_v7_exp_sth/`.

| | v6 baseline | with highs |
|---|---:|---:|
| net circumpolar | 176.7 Sv | 259.0 Sv |
| ACC gate | 132.2 Sv | 144.3 Sv |
| N subtropical gyres | 59 / 55 / 45 Sv | **123 / 107 / 85** Sv |
| S subtropical gyres | 51 / 30 / 26 Sv | **127 / 84 / 72** Sv |

**The subtropical gyres roughly double.** This resolves the §3c tension flagged at R63-4, where
the gyres were Earth-scale against the spec's ≈2×: the missing ocean highs were the cause.

**Thermal core v3** `l4_thermal_core_20260922_v3_sth` (freeze `exp_sth_v12`): residual 6.2e-13,
and gross redistribution rises 2.67 → 3.11 PW.

**Coupling v3** (R69 settings): `l4_ocean_ebm_couple_20260922_v3_r69_sth` (converges in 5
passes) and `_r69_sth_upw` (4 passes). The overflow is 25.5 / 26.1 Sv, delivering 0.85 PW.

## 39.5: The eastern-boundary SST asymmetry is still missing

| coastal (<150 km) SST zonal anomaly, 15–40° | eastern boundary | western boundary | east − west |
|---|---:|---:|---:|
| baseline (winds v4) | +0.16 | +1.23 | −1.07 |
| v4 + upwelling | −0.94 | +0.33 | −1.27 |
| highs (v6) | +0.39 | +1.17 | −0.78 |
| highs + upwelling | −0.64 | +0.24 | −0.88 |
| Earth | −4 to −6 | +1 to +3 | ~ −6 |

The highs fixed the **winds'** asymmetry. At ~1 m/s of alongshore forcing on this grid, the
upwelling still cools both coast types about equally.

## 39.6: The chain re-run (air2d v4 → L6 v8 → L7 v3)

**Freezes:** `exp_sth_v13` (no upwelling) and `exp_sth_v14` (upwelling). **Plates:**
`l7_koppen_20260922_v3_sth{,_upw}_plate.png`.

| % of dry land | lag | lag + upw | **highs** | **highs + upw** |
|---|---:|---:|---:|---:|
| A | 8.1 | 7.6 | 8.8 | 8.6 |
| B | 29.6 | 28.1 | **26.5** | **25.1** |
| — BW | 4.9 | 4.4 | 4.7 | 4.3 |
| — BS | 24.7 | 23.7 | 21.7 | 20.8 |
| C | 22.0 | 23.7 | 21.9 | 23.2 |
| D | 37.4 | 37.7 | 39.9 | 40.1 |
| E | 3.0 | 3.0 | 3.0 | 3.0 |
| summer-dry | 9.9 | 10.2 | 10.2 | 10.5 |
| Cfa | 6.1 | 6.5 | **7.7** | **8.3** |
| Af+Am | 4.3 | 4.7 | **5.4** | 5.4 |
| L/P-north Dfb / Dwb | 37.8 / 35.9 | 36.9 / – | 30.7 / 42.0 | 30.5 / 42.1 |
| land rate (mm / 360 Ed) | 738 | 772 | 775 | 789 |

**Coast sidedness is unchanged.** Summer-dry climates sit 64 → 65% on west coasts (Earth ~90%).
Cfa/Cwa is 50 → 49% on west coasts (Earth ~10%).

**BW by continent (highs):**

| continent | BW |
|---|---:|
| Karas Guran | 10.3 |
| L/P | 5.7 |
| Ela Tarëm | 5.1 |
| Kethara | 4.9 |
| Alturëasia | 3.6 |

## 39.7: What the re-run suggests

**Q1, upwelling.** Even with the highs, upwelling cools BOTH coast types by about −1 K
(east − west −0.88 K, against Earth's ~ −6). Its favourable climate effect (B −1.4) comes through
an unphysical route: it cools the warm western-boundary coasts too, which strengthens the monsoon
everywhere. **Suggestion: do not adopt upwelling yet.** Keep it as an experiment until the
alongshore forcing reaches Earth's (now ~1 m/s against 3–6) and the ocean resolves coastal jets.

**Q1, highs.** The subtropical highs are worth adopting on physical grounds, independent of their
climate effect:
- they correct the SIGN of the eastern-boundary winds, which v4 had backwards
- they double the subtropical gyres to the spec's ≈2×, closing the §3c tension (R63-4)
- they cut steppe by 3 points and add humid subtropical and rainforest land
- **the cost:** L/P-north Dfb falls 38 → 31%, with Dwb rising to 42% (drier winters there)

**Q2 / ADQ-33.** True desert stays at **4.3–4.7% in every configuration** (R14 goal 0.5–3%).
It is geographic: cold interior desert, concentrated in Karas Guran (10%). None of the physical
levers moved it below 4%. **What is left is authorial:**
- (a) accept about 4.5% as the new map's result
- (b) a declared habitability bias (Earth-fit convection lowered BW by 0.6 earlier; ×1.5 by 1.0)
- (c) the ADQ-33(b) geography edit: a Karas Guran rain-shadow belt, or a coastal gap
