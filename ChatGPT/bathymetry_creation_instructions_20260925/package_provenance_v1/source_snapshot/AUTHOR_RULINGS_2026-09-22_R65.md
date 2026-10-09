# Author rulings, 2026-09-22 (R65)

Recorded by the integrator (S10). Chain: R51 → … → R64 → **R65**.

## R65-1: The Sea Walls treatment (the author's decision)

On the corrected R64-2 evidence, the author ruled: *"Three sectors as the three seas."* The
overflow is rebuilt on bed v7's three meridional sectors, 56–75°N, with the ridges at
160.0 / 272.1 / 359.6°E.

## R65-2: Step 7b DONE, the overflow solved (integrator report)

`c1_l4_overflow_v2.py` → `rf1/l4_overflow_20260922_v2_{bsea15,bsea03}/`. Derivation 33. The plate
is `l4_overflow_v2_north_sst_plate.png`.

**What the port changed:**
- The legacy's diagnosed root-cause fix, never run before, is now applied: density contrast and
  volume come from the **ice-forming region**.
- The mouth is a flux, not a temperature.
- Winter conditions are derived from the real orbit.

**Checks:** both B_SEA brackets converge; the maximum principle holds; the limb mass error is
~1e-12.

**A v1 defect was fixed.** The legacy carried the limb through the single basin holding most of
the mouth, only 52% of sector A on this map. v2 shares Q across every basin touching the wall.
The v1 generation is kept as SUPERSEDED.

**Result:**
- Overflow **20.6 Sv** (canon 32).
- Heat **0.79 PW** (canon 1.3).
- All three seas are channel-limited.
- The 55–65°N coasts warm by **+0.5 to +1.7 °C** at the physically preferred B_SEA 15. That
  bracket's budget closes at 0.96; the 3.1 bracket closes at 0.50.
- Coastal SSTs come out at **+1.2 to +2.9 °C annual**, with winters freezing at the coast.
- 65–75°N stays ice-bound.

## R65-3: §3b finding, canon's northern target is from a run the legacy itself retired

- **Source of the target.** Canon's Bergen-to-Dublin north (Sironia 11.3, Kal Torith 10.6,
  Maris 9.9, L/P 9.5 °C) comes from **legacy v15**, as does the build spec's "≈9.5–11.3". The
  legacy VERSION_LOG marks v15 *"superseded — inflated"*: its ice-albedo term applied only the
  gain.
- **Honest legacy runs.** After the fix, those runs put the coasts at −2 to +7 °C. The log
  records that canon was never rewritten.
- **No valid solve has produced canon's north.** This run lies in the lower half of the
  legacy's honest range.

## R65-4: §2c NEGATIVE DRIFT FLAGGED, waiting for the author

A Labrador-to-Tromsø northern sea falls short of the author's stated goal of a large
Scandinavian-type climate in LP's north. **ADQ-40** puts the choice.

**Nothing further runs on the north until the author answers.** The work that does not depend on
the answer, such as the B_EFF sensitivity and resolution sensitivity, may proceed.
