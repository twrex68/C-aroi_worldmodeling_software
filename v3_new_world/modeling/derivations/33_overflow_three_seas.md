# Derivation 33: the Northern Sea Walls overflow on the three sectors

**2026-09-22. S10 step 7b. Ruling R65.** Author: *"Three sectors as the three seas."*
Script `c1_l4_overflow_v2.py` → `rf1/l4_overflow_20260922_v2_{bsea03,bsea15}/`.
Plate `Review/overlays and ai output/l4_overflow_v2_north_sst_plate.png` (script
`c1_overflow_plate_v1.py`). Baseline: thermal core v2 (R64-1), unchanged.

## 33.1: What was ported, and from where (§3a)

| piece | source | carried as-is | changed |
|---|---|---|---|
| overflow budget | `sst_overturning_v20` | Q = min(Q_chan, Q_form); Whitehead g′h²/(2f)·ENTRAIN 2.5; brine from **exported** ice 0.25 m; ambient ring 45–52°N; f at 58° | **root-cause fix applied** (VERSION_LOG v21/v22): the density contrast is taken from the **ice-forming region**, and the volume from that region's area. The legacy diagnosed this fix but never ran it |
| delivery | `sea_temperature_v20` | overturning limb as a finite-volume potential flow; **mouth as a flux**, mu = Q/(A_mouth·h), not Dirichlet; upwind M-matrix; h_limb = min(Q·3 yr/A, 427 m) | limb carried by **every** mouth-touching basin (see 33.3) |
| winter state | legacy read a seasonal EBM | none | **derived**: the damped slab response to the first harmonic of absorbed insolation on the real orbit (33.2) |

## 33.2: Winter conditions (new, declared)

Formula: A(φ) = F_s(φ)/√(B_SEASONAL² + (ωC)²), with C = ρc_p·75 m and ω = 2π/620 Ed.

- **ωC = 36.0 W/m²/K**, against Earth's ~61. The long year gives Cëaroi's slab a larger seasonal
  swing than Earth's at the same latitude.
- The half-amplitude at 60°N is **4.01 °C**, from 157 W/m² of absorbed seasonal forcing.
- B_SEASONAL = 15 is held fixed in every run.

## 33.3: A defect found and fixed during the run (v1 → v2)

v1 carried the limb through the **one** component holding most of the mouth, as the legacy did.
On bed v7, land splits each sector into 2–5 basins that all touch the 56°N wall. Sector A's host
basin covered only **52%** of the sector. The roll-based mass check read 4.4 Sv of an expected
6.3 Sv.

v2 shares Q among all the mouth-touching basins in proportion to their mouth area. Each basin is
pinned on its own mouth cell. Coverage is now **93% / 100% / 91%**. Mass is checked with the
original operator, and the error is ~1e-12. The v1 generation is kept and marked `SUPERSEDED.txt`.

## 33.4: Result

**Both brackets converge at pass 2.** This is not a demonstration of the negative feedback. All
three seas are **channel-limited**: Q_form stays above Q_chan even after the ice-forming area
falls. The source water sits at freezing, so g′ does not move. The legacy ratchet is removed
**structurally**, because the flux no longer depends on basin-mean ice. It was not damped by the
loop.

| sea | area* | T_in | g′ | Q | limit | budget | delivered (B 15 / 3.1) |
|---|---:|---:|---:|---:|---|---:|---:|
| A 160–272°E | 7.16 | +7.39 | 0.00358 | **6.76 Sv** | channel | 0.257 PW | 0.282 / 0.153 |
| B 272–360°E | 6.71 | +6.60 | 0.00290 | **5.48 Sv** | channel | 0.191 PW | 0.187 / 0.097 |
| C 0–160°E | 7.44 | +8.06 | 0.00445 | **8.40 Sv** | channel | 0.343 PW | 0.290 / 0.143 |
| **total** | 21.31 | | | **20.6 Sv** | | **0.79 PW** | **0.76 / 0.39** |

h_pool is capped at 400 m in all three seas. Q_form is 16–17 Sv at B 15 and 10–13 Sv at B 3.1, so the channel binds. **g′ is 0.0029–0.0045, against the legacy v14's 0.0050**: the cold ambient water at 45–52°N on this map narrows the thermal contrast, and brine supplies most of it (0.078 of ~0.3–0.45 kg/m³).

*Area is the whole ocean surface of the 56–75°N sector, shelves included. R64-2's figures of
5.64/5.92/5.21 are the deep (>701 m) area only.

**Budget closure:** at B_SEA 15 the delivered heat is **0.96** of the sill budget. At 3.1 it is
**0.50**, meaning the sea cannot shed the heat it receives. That is the physical argument for 15,
which sits at the low end of the observed Nordic-Seas range of 15–30 W/m²/K. **Canon** gives
32 Sv (10.7 per sea) and 1.3 PW. The model reaches **64% of the transport and 61% of the heat**.

### Northern coasts, annual SST (°C)

The core-only column has no overflow. Column (i) is the absolute result, which double-counts
against D_mid 0.80. Column (ii) is the zonal anomaly, which is a lower bound.

| coast | core | B 15 (i) | B 15 (ii) | B 3.1 (i) | B 3.1 (ii) | winter, B 15 (i) |
|---|---:|---:|---:|---:|---:|---:|
| L/P west 55–65 | +0.90 | **+2.13** | +1.29 | +2.57 | +0.73 | −0.82 |
| L/P east 55–65 | −0.29 | **+1.23** | +0.39 | +1.22 | −0.68 | −1.59 |
| Sironia 55–65 | +2.34 | **+2.82** | +1.97 | +3.41 | +1.51 | −0.80 |
| Maris 55–65 | +1.21 | **+2.92** | +2.09 | +4.28 | +2.30 | −0.63 |
| Kal Torith 55–65 | +1.68 | **+2.63** | +1.77 | +3.86 | +1.82 | −0.95 |
| every coast 65–75 | −1.9…−0.6 | −1.7…−0.8 | — | −1.7…−0.1 | — | −1.9 (frozen) |

- **Annulus winter-freezing area:** 81% for the core alone. With the overflow it is 72% at
  B 15 and 51% at B 3.1.
- **Earth comparison:** Bergen 7.9 °C, Tromsø 3.5 °C, Labrador coast 0–2 °C.

## 33.5: §3b, the target is not a solved number

The build spec's "≈9.5–11.3 °C" and canon_final/03's Sironia 11.3, Kal Torith 10.6, Maris 9.9 and
L/P 9.5 **come from legacy v15**. The legacy's own VERSION_LOG marks v15 *"superseded — inflated,
see v16/v17"*. Its ice-albedo term applied only the gain, only inside already-warm seas. Once v16
made ice-albedo interactive, the north lost 6.5 °C. The legacy then recorded that canon should be
rewritten from the finished chain, and that was never done.

The legacy's honest runs:

| legacy run | L/P | Maris | Sironia | Kal Torith |
|---|---:|---:|---:|---:|
| v14 | +6.71 | +4.87 | +6.16 | +4.35 |
| v17 | +5.80 | −1.88 | +2.75 | −1.62 |
| v19 | +7.06 | +1.35 | +4.11 | +1.75 |
| v22 (non-convergent) | 5–8 | −1…−4 | 4–6 | −1…−3 |

**This run sits within the legacy's honest range for Maris and Kal Torith, and below it for L/P
and Sironia.** No valid solve has ever produced canon's Bergen-to-Dublin north.

## 33.6: §2b habitability read, and §2c

- **55–65°N coasts, annual 1–3 °C.** Winters freeze at the coast (−0.6 to −1.6 °C). This is a
  Labrador-to-Tromsø sea, not Bergen.
- **65–75°N stays ice-bound** in every run.

**This is negative drift against the author's stated goal** of a large Scandinavian-type climate
in LP's north. It is flagged, and I am waiting for the author (§2c).

What has **not** yet been applied. Each item below is one lever, in order of physical standing:

1. **Couple the overflow heat into the EBM** (the legacy v17 method, Q_ocean_zonal on the EBM
   RHS). The ice line then responds and ice-albedo feedback acts. This is physics rather than a
   bias, and it removes the (i)/(ii) ambiguity. Its sign is not known in advance: v16 showed
   ice-albedo can cost heat as well as add it.
2. **Step 8's matched D_mid** (R55-4): the ocean now carries transport explicitly, so D_mid can
   come down toward 0.70–0.75 where the gradient is right. Because of T2/T5, this cools the north
   in the atmosphere. The net effect is the whole point of the matched run.
3. **Habitability-bias levers** the legacy logged and did not apply: a second mouth per sea
   (canon: "~+4.6 °C, not applied"), and a shallower sill. These are authorial.

## 33.7: Declared choices and caveats

- **Mouth geometry.** The mouth is the sector's 56°N edge, inset 5° at each ridge, because bed v7's
  wall is a continuous submerged crest (610 m).
- **h_pool.** The pool thickness uses the legacy 427 m mouth depth. At 610 m it caps at 400 m
  either way, so the choice is insensitive.
- **EOS.** Temperature-only EOS plus brine. No salinity field.
- **Annual winds.** The core's advecting velocities are annual; the 16-phase winds enter only
  through the stress.
- **Sharp 56°N edge.** The warming ends at the 56°N wall in the plate. The inflow edge sits at T_in
  from the adjacent SST, so there is no step in SST, only in the added field.
