# Author rulings — 2026-09-22 (R51)

Recorded by the integrator (S9). Authority: the author's confirmations of
2026-09-22.

Author verbatim:

> *"Q1/4 make sure current derived figures are locked to current version
> canon, if future work calls numbers into question we will revisit.
> Suggestion accepted for Koppen.
> Q2 recommendation accepted, c as final path, a first, then back to be if a
> or c implies the need.
> Q5 tiled pyramid suggestion accepted"*

---

## R51-1 — CANON LOCKED: 620 Ed, 24 deg, a = 1.526 AU and every derived figure

**19 edits across `canon_final/`**, each marking the superseded value rather
than deleting it:

| figure | new | superseded |
|---|---|---|
| year | **620.0 Ed = 531.43 local days = 1.6974 Earth years** | 616.5 / 528.4 |
| orbit | **1.526 AU** (the a that yields 620 Ed at M* 1.233 Msun) | 1.52 |
| obliquity | **24 deg** — tropics 0-24, polar circles **66-90** | 21; 0-21; 69-90 |
| sidereal day | **27.947 Eh** (solar 28.0) | not previously stated |
| seasons (Ed) | **153.2 / 159.3 / 156.8 / 150.8** | 152.3 / 158.4 / 155.9 / 149.9 |
| moon | sidereal **22.852**, synodic **23.726 Ed = 20.337 ld**, **26.131/yr** | 22.85 / 23.73 / 20.34 / ~26.0 (re-derived, REPRODUCED) |
| tropic belt width | **2,736 mi, 69% wider than Earth's** | 2,394 mi, 48% |

**Recorded prominently: the prior 616.5 Ed was NOT an error.** Kepler on
M* = 1.233 Msun and a = 1.52 AU gives 616.43 Ed exactly. 620 Ed is a change
to the ORBIT, not a correction of a mistake.

**Tides stand unaltered** — the year change moves the synodic month by under
0.02%.

**Flagged for re-derivation, not silently rescaled:** the midnight-sun
(67.9 deg) and polar-night (70.1 deg) band starts are 21-deg-derived; at
24 deg the polar circle moves to 66 deg and both bands GROW.

## R51-2 — Koppen basis ACCEPTED

Model on the **16-phase seasonal axis** (38.75 Ed = 33.21 local days per
phase); **classify on twenty 30-Earth-day windows plus a weighted 20-Ed
remainder**, both derived from the same seasonal solution. A 38.75-day phase
is 29% longer than the Earth month Koppen thresholds assume, so the two jobs
take different axes. Written into `canon_final/01` as a new "Calendar and
model time bases" section, together with the **rate warning** that
1 Cearoi year = 1.6974 Earth years.

## R51-3 — L5 WINDS RE-RUN at the new obliquity

`c1_l5_winds_v2.py` -> `rf1/l5_winds_20260922_v2/`. ITCZ migration
**+/-13 deg -> +/-15 deg**, re-derived at 24 deg on the same damping ratio
(0.62 x tilt). v1 preserved.

**What moved and what did not:** the **annual** field is unchanged, because
the Hadley terminus comes from Omega*a and is obliquity-INDEPENDENT. Only
the **seasonal envelope** moved - at N summer solstice the westerly peak now
reaches **57.5 deg** (was 55.5) and the summer calm belt **39.6 deg** (was
37.5). That is the stronger seasonality 24 deg implies, showing up exactly
where it should.

## R51-4 — Q2 ridge-test sequence AUTHORED

> *"c as final path, a first, then back to be if a or c implies the need"*

**Order: (a) friction sensitivity first** - cheap, runs on the repaired
port, bounds the magnitude; **(c) the thermal chain as the final decision
path** - the question is about warmth, which needs temperature; **(b) the
depth-aware f/H steering extension only if (a) or (c) shows the barotropic
steering is load-bearing.** Recorded so the ridge is not sited on a proxy.

## R51-5 — Q5 tiled pyramid ACCEPTED

The stitched world becomes a **tiled pyramid at 259.4 px/deg**
(93,368 x 43,766 equivalent, ~707 m/px) - the density that preserves the
densest native sheet (Maris). Native sheets remain the detail source;
**physics stays on the coarse plane and is downscaled**; a
**32,768 x 15,360 (~2 km/px)** intermediate is produced for flat overlays
and the globe.

---

**Consequent debt:** the midnight-sun/polar-night bands need re-derivation
at 24 deg; the tiled pyramid and the 32,768 intermediate need building; the
L4 port should consume winds v2, not v1.
