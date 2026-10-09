# Author rulings, 2026-09-22 (R70)

Recorded by the integrator (S10). Chain: R68 → R69 → **R70**.

## R70-1: Step 9 begun, with a preservation audit first (the author's direction)

The author: *"begin, make sure you are preserving all scripts, full data sets, and a log of
decisions and discussion."*

The audit and log are in `CEAROI_S10_SESSION_RECORD_2026-09-22.md`:
- the patchers and run logs were preserved
- the overflow v1 source was reconstructed from the transcript
- the rule going forward: a script that has produced a generation is never edited in place

## R70-2: Freeze v6 (integrator)

The R69 baseline is registered as approved (R69-4). The loader now points at v6, with 15/15
fixtures green. v5 is kept.

## R70-3: L6/L7 on the new map (integrator report)

Derivation 38.

- **F07 removed:** no old-canon rescale.
- **Rainfall read as an Earth-analog rate,** and it passes on land: 765 mm against Earth's ~789.
- **R51-2 calendar,** with freshwater excluded.
- **L6 v1 had a speckle defect,** fixed in v2 (orographic slopes smoothed at 100 km).

**v2 result:**
- **Main classes:** A 7.8 / B 27.3 / C 25.4 / D 38.6 / E 0.9.
- **True desert BW 2.9%, inside R14's 0.5–3% goal.**
- **Steppe 24.5%.**
- **Summer-dry climates 31% of land** (Csa 17.3%, Ds 13.1%). This is a model-structure signature:
  the storm track moves with the full ±15° ITCZ.

## R70-4: For the author

- **ADQ-33,** the arid-drift flag raised at R45-7.
- **The storm-track treatment.**

These are put to the author together.

## R70-5: The author's rulings

- **Storm track:** *"Both, one at a time."* The storm-track migration is treated first,
  bracketed at 1/2 and 1/3 of the ITCZ. An interior summer-convection term follows, measured
  separately.
- **ADQ-33:** *"Decide after storm fix."*

## R70-6: Both levers run (integrator report)

Derivation 38.5–38.6.

- **Storm track at ½ the ITCZ:** summer-dry falls 31 → 24%, L/P-north Dfb rises 7 → 16%, and
  BW rises 2.9 → 3.9%.
- **Plus interior convection** (amplitude fitted to Earth's interior summer-rain fraction of
  0.65): B falls 27.8 → 24.8% and BW 3.9 → 3.3%. **Summer-dry is unchanged at 24%.**
- **The remainder is a third mechanism:** 95% of it is coastal, split west 56 / east 44, where
  Earth's is nearly all west. It is the missing east/west asymmetry of the subtropical highs.

## R70-7: The author's rulings

- **L6 working baseline:** *"Storm ½ only."* The generation is `l6_precip_20260922_v3_sf05`
  (B 27.8, BW 3.9, summer-dry 24%, L/P-north Dfb 16%). The convection generations are kept as
  measured alternatives.
- **Third lever:** *"Build it, measured alone."* The east/west asymmetry of the subtropical highs,
  keyed to the coupled ocean's own SST anomaly, run on the storm-½ baseline.
- **ADQ-33:** *"After the 3rd lever."*

## R70-8: The third lever's premise failed (integrator report)

Derivation 38.7.

- **The asymmetry could not be built.** The coupled ocean has no cold eastern-boundary upwelling
  (new L4 debt, **D-UPW**), and coasts on both sides are already summer-wet on average.
- **The real cause:** the remaining Cs is an early-summer dry spell. The circulation (15·sin Ls)
  has no seasonal lag, while the surface climate lags insolation by 107–140 Ed.
- **The screen:** lagging the L6 circulation by the derived 124 Ed cuts Cs from 15.3 to 9.8% and
  summer-dry from 24 to 18%. This was L6 only; the winds were not lagged.
- **The consistent fix** would lag L5 too and re-run the chain. **This goes to the author.**

## R70-9: The author's rulings

- **Lag:** *"Consistent lag, full chain."* L5 winds v4 carry the derived circulation lag; air2d,
  L6 and L7 are re-run.
- **D-UPW:** *"Build it now."* A coastal upwelling term is added to L4.

Integrator order, one lever at a time: **the lag first**, measured against the storm-½ baseline;
**then upwelling**, measured against the lagged result.

## R70-10: Lever A measured (integrator report)

Derivation 38.8. The consistent circulation lag was applied through winds v4, air2d, L6 v6 and
L7. **Summer-dry climates fall 24 → 9.9%** (from 31% at the start of step 9), and **L/P-north
Dfb rises 16 → 38%**.

Costs: BW 3.9 → 4.7% (outside the 0.5–3% goal) and E 0.9 → 3.0%, both from a milder seasonal
cycle. The ocean ψ is unchanged, because the annual stress is invariant to within 0.5%.

## R70-11: Lever B measured, and the spoke defect fixed (integrator report)

Derivation 38.9–38.11.

**Upwelling:**
- It cools coasts by only −0.7 to −1.3 K, on BOTH coast types. Earth's eastern boundaries run
  −4 to −6 K.
- The winds lack subtropical anticyclones.
- Its net climate effect comes through the monsoon contrast: B −1.5 and BW −0.5 (v8).

**The spoke defect,** a nearest-ocean-cell monsoon reference inherited from the legacy, is fixed
in L6 v8.

**Current:** lever A gives B 29.6 (BW 4.9) with summer-dry 9.9%; A+B gives B 28.1 (BW 4.4) with
summer-dry 10.2%.

**Awaiting the author:**
- adopting lever A and/or B
- ADQ-33
- whether to build the L5 subtropical highs next

## R70-12: The author's ruling

The author: *"build in subtropical highs to lf then re run to see what it suggests about q 1 and 2."*

Subtropical anticyclones are to be built into L5, then the chain re-run. The result informs
Q1 (adopt the lag alone, or lag + upwelling) and Q2 (ADQ-33). **Neither is decided until then.**
