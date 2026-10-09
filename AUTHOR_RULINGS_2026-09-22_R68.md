# Author rulings, 2026-09-22 (R68)

Recorded by the integrator (S10). Chain: R66 → R67 → **R68**.

## R68-1: Physics item 3 DONE, the 2-D, 16-phase air field (integrator report)

`c1_l4_air2d_v2.py`, derivation 36, plate `l4_air2d_v2_plate.png`.

- **Method:** the ebm_2d_v20 maritime advection on a new seasonal EBM. The EBM's seasonal mean
  reproduces the annual solve to 9.5e-7 °C, and its phases align with winds v3 to within 0.29°.
- **C_land = 6.0e7**, re-benchmarked on Earth on this operator.
- **v1 superseded.** It ported the pre-fix C_land 2.0e7, which fails the Earth benchmark:
  54–69 °C land ranges against an observed 25–35. This was a §3a miss; the legacy's L7 v24 had
  already corrected it.

**Results:**
- **Northern shield coasts at 55–65°N:** annual +2.6 to +3.1 °C, coldest phase about −12 °C,
  warmest +15 to +18 °C.
- **L/P interior:** annual +1.6 to +1.9 °C, coldest phase −17 °C, warmest +20 °C. This is
  **Finland-type Dfb/Dfc**. T5 passes at +0.77 °C.
- **Temperature-only Köppen:** **A 7.1 / C 36.5 / D 55.2 / E 1.1 %** of land.
- **No land exceeds 35 °C.** Tropical land averages +19.3 °C.

## R68-2: §2c NEGATIVE DRIFT FLAGGED, a D-dominated world (awaiting the author)

The cause is physical, not an artifact. The **620-Ed year** gives the land slab a seasonal swing
about 1.46× Earth's at 45°, because ωC_land is 7.0 against Earth's 11.9 W/m²/K. The tested
artifact is ruled out: the 2-D field is warmer than the no-advection column at every latitude.
All the known caveats lean colder.

The legacy L7 v24's D of 7.6% (old map, old EBM) is an **open discrepancy**.

**The physics the author asked for (R66-6) is now complete. Levers are the author's choice (R66-1).**

## R68-3: The legacy-D discrepancy EXPLAINED (author: "Explain legacy's 7.6% D first")

Derivation 36.6.

- **Like with like.** On a temperature-only basis the legacy's D was **9.4%**; its 7.6% is after
  B removed 43% of land.
- **Same method.** The two chains use the same operator and the same pin.

The gap from 9.4% to 55.3% is attributed as:
- **About three-quarters to the redrawn map.** Land at 35–65° is **51.7% of all land, against 20.8%**
  on the old map, and the continents are larger and higher. The legacy climate placed on the new
  latitude distribution alone already gives 21%.
- **About +8 points to obliquity 21° → 24°** (R51).
- **About +6 points to the R55 cooler profile.**

**No model flaw was found.**
