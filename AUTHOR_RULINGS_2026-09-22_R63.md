# Author rulings — 2026-09-22 (R63)

Recorded by the integrator (S10). Chain: R51 → … → R62 → **R63**.
Authority: R62's release of the ocean solve (*"release gate proceed"*).

---

## R63-1 — A boundary-condition defect found in the FIRST solve, and repaired

The first released solve (port v5, `l4_ocean_20260922_v5_base`) was
numerically perfect — relative residual **6.5e-13**, island rows **9.3e-13** —
and physically wrong:

```
psi along the north-pole row: mean +0.00 Sv, spread 0.000 Sv
```

ψ(north pole) − ψ(south cap) is the **net eastward transport across every
complete meridian** — the planet's total circumpolar flow. It was **exactly
zero**, not by physics but by construction:

- the pole row (89.86°N) is **ocean**, but `|cos lat| ≤ COS_SAFE` excluded it
  from the unknowns, so ψ sat at its initial **0 — the same value as the
  south gauge**. Two boundaries at one ψ carry no net flow between them;
- the **258 sub-floor landmasses** (< MIN_ISLAND_CELLS = 40) were likewise
  pinned to ψ = 0 *with the gauge*.

**The legacy `l4_ocean_v20_islands.py` carries both** (identical COS_SAFE and
MIN_ISLAND_CELLS lines), frozen and untouched per R57-2.

**Port v6** gives the polar hole and **every** landmass its own free constant
and circulation constraint; only the body containing the south pole is the
gauge. This is the standard regularisation of the coordinate singularity, not
new physics.

| | v5 (pinned) | **v6 (freed)** |
|---|---:|---:|
| net circumpolar transport | **0.0** (forced) | **+176.7 Sv** |
| ACC gate | — | **+132.2 Sv, 1,510 km at 345.2°E** |

**The gate lands where R47 put it** — *"the southern corridor constricts to
~1,480 km near 339°E"* — an independent check on geometry the solver never
saw.

**Declared as a modelling change, not only a bug fix.** Pinning sub-floor
islands was a legacy CHOICE (MIN_ISLAND_CELLS "below this an island cannot
steer basin-scale flow"); pinning them *to the gauge value* is what made it
wrong. Freeing them is the integrator's repair. **It is recorded here so the
author can reverse it**, and v5 is preserved as the evidence.

Two of my own diagnostics were also wrong in v5 and are fixed in v6: the ACC
"gate" chose the minimum *transport* (reporting an 8,307 km "channel") instead
of the minimum *width*, and the gyre de-duplication failed on segments that wrap
past 360°, listing one gyre three times.

## R63-2 — Step 6 (a) friction sensitivity: DONE. It bounds the magnitude.

| | R_B × 0.5 | **× 1.0** | × 2.0 |
|---|---:|---:|---:|
| net circumpolar | 234.7 | **176.7** | 113.6 |
| **ACC gate** | 175.2 | **132.2** | 84.8 |
| N subpolar (269–324°E) | 58 | **49** | 38 |
| N subtropical (260–30°E) | 71 | **59** | 46 |
| S subtropical (57–132°E) | 62 | **51** | 38 |

Every solve converged (relative residual ≤ 1.6e-11). **Over a 4× range of
friction the ACC varies about 2×** (roughly R_B^−0.4 to −0.6); the subtropical
gyres vary less (~R_B^−0.3), as a friction-independent Sverdrup interior
should. **The pattern is robust; the magnitudes are friction-bounded.**

## R63-3 — The early habitability read (R52-5), before the ridge decision

A barotropic ψ gives **transport, not temperature** — so the question it can
answer is which way the water arrives from.

| northern coast | sense (all three friction levels) |
|---|---|
| Sironia | **poleward** (74–79% of the coastal strip) |
| Kal Torith | **poleward** (72–77%) |
| Maris | poleward → mixed (49–68%, weak) |
| **L/P, WEST coast** | **POLEWARD, 75%** — the Norway-like side |
| **L/P, EAST coast** | **EQUATORWARD, 85%, −3.7 Sv/row** — a Labrador-type cold current |
| L/P, north coast | equatorward-leaning (41% poleward) |

**In plain terms.** If you settled the north of L/P, you would want its
**west coast**. Water there is broadly arriving from the south, the way the
North Atlantic Drift reaches Norway — the ocean is working *for* a
Scandinavian climate on that side. Its **east coast** is the opposite: a strong
current bringing water down from the Arctic, the way the Labrador Current chills
Newfoundland. Winters there would be harder, the sea icier, the growing season
shorter — not because of latitude alone, but because of which side of the gyre
the coast faces.

**Two honest caveats.** On the west coast most cells flow poleward but the net
strip transport is slightly *equatorward* (−0.44 Sv/row): a broad weak warm
drift with a narrow strong cold jet somewhere in it. And this is transport
direction, not temperature — the thermal chain (step 7) decides how warm.

**What this means for the ridge (D08).** R55-4 gave the ridge its job: buy the
north enough ocean warmth that the atmosphere's D_mid can sit near 0.70–0.75.
The authored ridge sits at ~340°E → 20°E; **L/P's warm west coast is at ~18°E,
at the ridge's eastern end.** The ridge is placed to strengthen exactly the
flow that is already doing the useful work — and the east coast's cold current
is outside its reach.

## R63-4 — A §3c item flagged, not resolved

§3c says β = 0.518× Earth should make *"gyre transports run several times
larger"*. **The barotropic subtropical gyres come out Earth-scale (46–71 Sv),
not several times larger** — and peak wind stress here is itself ~2–3× Earth's.
Not yet explained. Candidates: the corrected phase-integrated stress (lower
than the retired `taux_annual`), basin geometry, or a wider frictional
boundary layer (δ_S = r/β grows as β shrinks). **Flagged for the thermal step,
not asserted as a violation.**

---

**Open after R63:** step 7 (strip F07 calibration, port the thermal chain); the
v6 boundary-condition repair awaits the author's confirmation; resolution
sensitivity not yet run; F05 still open.

---

## R63-5 — CONFIRMED by the author: v6 is the baseline

> *"yes continue"* — in answer to *"Do you want v6 as the baseline, and shall I
> go on to step 7?"*

The v6 boundary-condition repair (polar hole and sub-floor landmasses freed
from the gauge) is **accepted**. `l4_ocean_20260922_v6_base` is the ocean
baseline of record; v5 is preserved as the evidence of the defect. Step 7
authorized.

## R63-6 — §3a analysis of the legacy thermal chain (step 7), held for the author

**The legacy chain was never a working chain.** VERSION_LOG v21/v22: *"NOT a
shippable version"* — once the stale `L4SRC` input was fixed, the outer loop
**does not converge** (basin ice falls monotonically, weakening brine rejection
and the overflow; *"nothing in the cycle restores it"*). v17–v20 only appeared
to converge because the frozen v13 streamfunction broke the loop. The
diagnosed root cause (basin-mean ice fraction and density contrast) was never
fixed.

| script | depends on | transfers? |
|---|---|---|
| l4_thermocline_v20 | ψ, old map | **method yes** — 1.5-layer LPS; h₀, g′ must be re-derived |
| l4_advect_relax_v20 | thermocline, EBM | **method yes** |
| ebm_2d_v20 | EBM, old map | **method yes** |
| sst_overturning_v20 | **brine, overflow** | **no** — Sea-Walls-specific |
| sea_temperature_v20 | **"each walled sea"** | **no** — Sea-Walls-specific. *(Corrected R64-2: the 3-sea structure DOES exist on the new map — annulus 16.77 M sq mi in three sectors of 5.64/5.92/5.21; "14 fragments" was a counting artifact.)* |
| q_ocean_v20 | **overflow sink at the mouth** | **no** — Sea-Walls-specific |

All seven hard-code the OLD map (`g9_land_v11b`, `g9_bathy_v15`) and
cross-reference v17/v18/v19 artifacts from inside "v20".

**The v3 build method (`CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md` §4.4) settles what
the portable core can and cannot do:** *"a barotropic + 1.5-layer model
structurally cannot make the Norway-style northern warming … the northern
coastal warmth is delivered by the Sea-Walls overflow parameterization."* It
also states *"every landmass/island gets its own ψ constant … or
circumpolar/throughflow is forbidden"* — **vindicating the v6 repair**, and
showing the ported 40-cell pinning contradicted the spec.

**F07 status for the EBM: satisfied by construction.** Pre (legacy): A and the
ice-free albedo fitted to reproduce 14.20 °C and 0.31506. Post (R55): A set by
the authored greenhouse 1.05 → 13.77 °C, a declared scenario constraint;
realized albedo reported (0.3017). The L6 precipitation rescale is step 9.
