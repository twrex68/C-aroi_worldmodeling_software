# Cëaroi Physical Model — Scope, Stopping Rule, and What "Defensible" Requires

**Written 2026-09-15**, after the v21–v23 re-run from bathymetry, at the author's instruction to
assess whether the physical model is being over-engineered relative to what the project needs.

## The two things the model is actually for

1. **A world defensible to a scientifically aware reader** — not to a climatologist. A reader who
   knows that westerlies blow west-to-east, that deserts sit under subtropical highs, that warm
   currents make mild coasts, and who will notice a tundra on the equator or a rainforest in a
   rain shadow. They will not notice, and cannot check, whether a named coast is 5.4 °C or 6.9 °C.
2. **A coherent dataset for a globe with overlays** — a reference during writing for regions not
   yet defined, and a source of story ideas the planet itself suggests.

Neither goal requires a converged coupled ocean–atmosphere fixed point. Both require internally
consistent fields with no visible howlers, at a resolution a map can show.

## The evidence that we crossed the line

Four structural fixes in sequence, each correct, each revealing the next coupling:

| fix | what it corrected | did it settle the loop? |
|---|---|---|
| v17 | ocean heat inside the EBM, zero-sum | appeared to |
| v18 | advective anomaly solved, bounded | appeared to |
| v19 | 2-D field derived, decay length, zonal anomaly | appeared to (0.09 °C/pass) |
| v21/22 | thermocline reads the CURRENT ocean solve (`L4SRC`) | **no — the apparent convergence was the frozen v13 ψ breaking the loop** |
| v22 | mouth is a transport-set flux, not a Dirichlet temperature | no |
| v23 | brine from the ice-forming region, not the basin mean | **overflow stabilised (29.4 → 25.3 Sv vs 18.3 → 9.1), coasts still drift** |

The v23 coast trajectory is bit-identical to v22's despite a completely reformulated overflow,
which means the drift is not in the overturning at all. It is in the SST → air → wind → current
→ SST loop that was closed in v19 when the air field was finally allowed to see the sea.

**And here is the number that matters:** while the four coastal boxes move ±1.5 °C between
passes, the planet does not move at all.

| metric | pass 3 | pass 4 |
|---|---|---|
| global mean | 14.200 °C | 14.200 °C |
| 0 °C isotherm | 62.6° | 62.8° |
| seasonal ice edge | 58.8° | 58.8° |
| ACC | 210 Sv | 210 Sv |
| N subpolar gyre | 137 Sv | 137 Sv |
| albedo feedback | +1.66 °C | +1.65 °C |

Everything a reader could check is stable to the third digit. What wobbles is the annual SST of
four coastal boxes a few hundred km across — below the resolution of the story, below the
accuracy of the parameterisations feeding it, and below what any overlay would render.

## The stopping rule, going forward

**Iterate until the planetary metrics stop moving, not until the local ones do.** Specifically:
global mean, albedo, ice edge, 0 °C isotherm, ACC and the gyre transports. When those are stable
to their reporting precision, the chain is done and the residual local spread is quoted as an
uncertainty band rather than chased.

For v23 that band is **±1.5 °C on northern coastal SST**, and it should be stated wherever those
numbers are used, including in canon.

## What is already defensible, and should be treated as settled

- Earth-benchmarked EBM (14.90 °C on Earth's parameters), canon's 14.20 °C and 0.31506 albedo both
  **emergent** rather than imposed
- Hadley/westerly structure with a 31° calm belt; ACC 210 Sv against canon 232; gyres within 10–30%
- Ocean heat transport inside the energy budget (1.2 PW against a 2.77 PW ceiling), zero-sum to
  machine precision, with every term damped by one Earth-calibrated constant
- Continentality that rises inland and lands 1.2–1.6× Earth at matched distance — the expected
  signature of a 1.70× longer year
- No clamps anywhere in the chain; bounds are theorems (maximum principles), not choices
- Coast orientation vs prevailing wind, which explains the north better than any amount of extra
  ocean heat would have

## What is not worth further effort

- The coupled fixed point of the outer loop
- The last ±1.5 °C on any individual coast
- The N subpolar gyre's 137 vs canon's 190 (canon is a guess; the model is a derivation)
- Any further refinement of the northern seas' internal structure

## Recommended next move

Freeze the v23 chain as the physical baseline, quote the band, and spend the remaining effort on
**L6 precipitation → L7 Köppen → L8 hydrology → L9 biomes**, which is where a reader's eye and a
writer's questions actually land — then build the globe and the overlays. One optional experiment
before freezing: re-run the loop with 0.3 under-relaxation for three passes. If it settles, the
band shrinks; if it does not, freeze anyway on the rule above.
