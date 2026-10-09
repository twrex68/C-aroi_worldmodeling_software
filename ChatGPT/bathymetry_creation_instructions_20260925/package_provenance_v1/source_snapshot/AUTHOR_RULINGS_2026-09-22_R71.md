# Author rulings, 2026-09-22 (R71)

Recorded by the integrator (S10). Chain: R69 → R70 → **R71**.

## R71-1: The subtropical highs built and the chain re-run (integrator report, under R70-12)

Derivation 39.

**The build:**
- winds v6 carries oceanic subtropical highs, with the realized interior-to-coast contrast anchored
  to Earth's 8 hPa. v5 was superseded (under-amplitude).
- **It corrects the sign of the eastern-boundary winds,** which v4 had backwards (now +1.0 / +1.1
  m/s equatorward).

**The ocean:**
- **Subtropical gyres double**, to 123 / 107 / 85 Sv (N) and 127 / 84 / 72 Sv (S). **This
  resolves R63-4.**
- The ACC is 144 Sv.

**The classes:**
- highs: B 26.5 (BW 4.7, BS 21.7), Cfa 7.7, Af+Am 5.4, L/P-north Dfb 30.7 / Dwb 42.0
- highs + upwelling: B 25.1 (BW 4.3)
- Coast sidedness is unchanged: the alongshore winds are too weak, ~1 m/s against Earth's 3–6.

**Suggestions:**
- **Q1:** adopt the lag + highs; keep upwelling experimental. It cools both coast types, which is
  not Earth-like.
- **Q2:** BW sits at 4.3–4.7% under every physical lever. What remains is authorial: accept, a
  declared bias, or a geography edit.

**Awaiting the author.**

## R71-2: The author's rulings

The author: *"adopt lag and highs, keep upwelling experimental, accept 4.5% desert."*

**R71-2a: the lag and the highs are ADOPTED.** The production climate baseline becomes:

| layer | generation |
|---|---|
| winds | `l5_winds_20260922_v6` (the lag of v4 + the highs) |
| ocean | `l4_ocean_20260922_v7_exp_sth` (solver v7, flat mode = v6 physics) |
| thermal core | `l4_thermal_core_20260922_v3_sth` |
| coupling | `l4_ocean_ebm_couple_20260922_v3_r69_sth` (**no upwelling**) |
| air2d | `l4_air2d_20260922_v4_r69_sth` |
| L6 | `l6_precip_20260922_v8_sth` |
| L7 | `l7_koppen_20260922_v3_sth` |

Directory names keep their `exp_` history; generations are never renamed. Issued as production
freeze v15.

**R71-2b: upwelling stays EXPERIMENTAL.** The generations are `*_r69_upw`, `*_sth_upw` and exp
freezes v9, v10 and v14. D-UPW remains open: it needs Earth-strength alongshore forcing and
coastal-jet resolution.

**R71-2c: ADQ-33 RESOLVED, desert accepted at about 4.5%.** The adopted baseline has BW 4.7% of
dry land, against R14's 0.5–3% goal. **The author accepts the new map's result.** The desert is
geographic: cold interior desert, with Karas Guran at 10.3%. No bias is applied.

**Adopted-baseline classes (L7 v3 sth):**

| class | share of dry land |
|---|---:|
| A | 8.8 |
| B | 26.5 (BW 4.7, BS 21.7) |
| C | 21.9 |
| D | 39.9 |
| E | 3.0 |

Summer-dry 10.2%, Cfa 7.7%, Af+Am 5.4%. L/P north: Dwb 42.0 / Dfb 30.7 / Dfa 17.3%.

**Canon is not edited.** Per R52-5, the climate numbers go into canon in one pass after the full
climate sign-off. `canon_final/03` stays marked invalid until then.
