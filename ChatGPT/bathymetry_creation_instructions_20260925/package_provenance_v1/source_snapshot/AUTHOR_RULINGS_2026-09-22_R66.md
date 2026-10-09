# Author rulings, 2026-09-22 (R66)

Recorded by the integrator (S10). Chain: R64 → R65 → **R66**.

## R66-1: ADQ-40 RESOLVED, option (b)

The author ruled: *"Physics, then your levers."* The physics is applied first. Habitability
levers are then chosen by the author and logged as declared biases.

## R66-2: Physics lever 1 DONE, overflow heat coupled into the EBM (integrator report)

`c1_l4_ocean_ebm_couple_v1.py`, derivation 34. The method is ported from the legacy
q_ocean_v20 + ebm_v17: a zero-sum heat field whose zonal mean goes on the EBM right-hand side,
with an interactive ice line, and A re-bisected so the locked 13.77 °C mean holds. It
**converges in 3–6 passes in every run**. This is the outer loop the legacy found
non-convergent.

At D_mid 0.80:
- 60°N air +0.98 °C
- 0 °C isotherm 65.0° → 68.1°
- tropics −0.21 °C
- 55–65°N coasts +1.4 to +3.1 °C
- **T2 fails: too flat**

## R66-3: The matched D_mid, carried PROVISIONALLY at 0.75 (awaiting the author)

R55's criterion, applied to the coupled system, selects **0.75**: drop 21.51, which passes T2,
and LP-north +1.03, which passes T5. At 0.75 the coasts come out at **+0.8 to +2.5 °C**.

**Correction to the ADQ-40 option text:** it called the D_mid re-match "step 8". S10 step 8 is
the D08 ridge experiment, which has not been run.

## R66-4: The lever preview, a second mouth saturates (measured, not adopted)

A second mouth gives 39.4 Sv and 1.04 PW, at or near canon's volume. It buys only
**+0.1–0.2 °C** at the coasts. A third mouth adds nothing, because the seas become
formation-limited.

**The binding constraint is the inflow temperature** of 6.9–8.6 °C at 45–52°N. Canon's coasts
would need about 12 °C inflow, a North Atlantic Current analogue.

## R66-5: D_mid STAYS 0.80 (the author's decision, overriding R66-3)

The author ruled: *"Keep 0.80."* The coupled gradient is 20.68, which fails T2's 21 floor by
0.32 °C (too flat). **The author accepts this knowingly.** It is the warmest-north calibration,
with 55–65°N coasts at +1.4 to +3.1 °C. **The baseline for all further work is
`l4_ocean_ebm_couple_20260922_v1_bsea15`** (D 0.80, B_SEA 15, one mouth).

## R66-6: Finish the physics before levers

The author ruled: *"Finish the physics first."* The remaining physics, in order:
1. The D08 Jenti–Sironia ridge experiment.
2. The depth-aware **f/H steering** extension it needs in order to matter. The author authorizes
   this build now; R51-4's "only if load-bearing" gate is superseded by the ruling.
3. The 2-D maritime/lapse air correction (ebm_2d_v20 port).

Levers come after.
