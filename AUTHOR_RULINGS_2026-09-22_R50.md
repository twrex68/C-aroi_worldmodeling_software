# Author rulings — 2026-09-22 (R50)

Recorded by the integrator (S9). Authority: the author's answers to Q1–Q5.

Author verbatim:

> *"Q1 620/24 is the canon currently, look at planet and star physical
> characteristics for orbit, it should also include the moons information
> for tides and other needs, report findings to me and I will confirm, then
> you update current canon version.
> Q2 what are the advantages and drawbacks to each.
> Q3 thats fine, if we find that current placement is non optimal based on
> future data (wind, current, climate, precip, etc) we will adjust and re
> run.
> Q4 look at planet and start physical characteristics and rederive the
> days/months/years... show the derived days and months for cëaroi... as
> well as its translation to earth months/days for calculation.
> Q5 the world should be larger then that, the example world map is 8k, but
> each individual continent has an 8k zoom, we want a world map that expands
> resolution so the continents are still at 8k themselves on the stiched
> map."*

---

## R50-1 — Q1/Q4: 620 Ed and 24 deg ARE current canon; derivation reported

**620 Earth days and 24 deg obliquity supersede canon's 616.5 / 21 deg.**
Canon is NOT yet edited - the author will confirm the derived package first.

Findings (`CEAROI_ORBIT_CALENDAR_FINDINGS_2026-09-22.md`,
`c1_orbit_calendar_derivation_v1.py`):

- **Canon's 616.5 Ed was not an error.** Kepler on M* = 1.233 Msun and
  a = 1.52 AU gives **616.43 Ed** exactly. The 620-day figure is a change to
  the ORBIT, not a correction.
- **620 Ed requires a = 1.52587 AU**, only **+0.386%** on 1.52 and still
  well inside the 1.450-2.088 AU habitable zone. Reconcilable at the level
  of rounding.
- **Day:** solar 28.0 Eh; **sidereal 27.947 Eh** (3.16 min shorter);
  **531.43 local days per year** (was 528.4).
- **Moon reproduces exactly** from its own semi-major axis and the planet
  mass: sidereal **22.852 Ed**, synodic **23.726 Ed** = **20.337 local
  days**, **26.131 months/year**. **TIDES ARE UNAFFECTED** by the year
  change (synodic month moves under 0.02%).
- **Obliquity 24 deg:** tropics 0-24, polar circles 66-90 (were 0-21,
  69-90). Midnight-sun/polar-night bands GROW; seasonality strengthens; the
  perihelion asymmetry sustaining the southern ice dome gets SHARPER.
- **L5 DEBT CREATED:** the wind model set ITCZ migration to +/-13 deg as a
  damped +/-21 deg swing. At 24 deg it should be ~+/-15 deg. **The winds
  need a re-run.**
- **Calendar:** year 620 Ed = 531.43 local days = **1.6974 Earth years**;
  lunar month 23.726 Ed = 20.337 local days. **Rate warning:** the same
  climate in mm/Cearoi-year is a smaller number in mm/Earth-year - every
  rainfall and discharge figure must state its basis.
- **Koppen basis (audit F11):** 620/16 = 38.75 Ed per model phase, **29%
  longer than an Earth month**, so it cannot feed Earth-month thresholds.
  Recommended: model on 16 phases, CLASSIFY on twenty 30-Ed windows plus a
  weighted 20-Ed remainder.

## R50-2 — Q3: trench placement stands, revisable on data

> *"thats fine, if we find that current placement is non optimal based on
> future data (wind, current, climate, precip, etc) we will adjust and re
> run."*

The R47-4 Karas Guran subtropical placement (-12 to -35 deg) **stands as
the authored candidate**, with an explicit standing licence to move it once
wind, current, climate or precipitation data says otherwise. The
integrator's drying rationale is recorded as a **hypothesis to test**, not a
justification - per audit F06 and the author's acceptance of that framing.

## R50-3 — Q5: world resolution measured, options reported

The sheets are all ~8k but cover very different angular spans, so native
density ranges **64.2 px/deg (Karas Guran) to 259.4 px/deg (Maris)** - a 4x
spread.

**The literal answer - every continent at 8k on the stitched map - is
93,368 x 43,766 (4.09 Gpx, 707 m/px), which is 16.3 GB for ONE float32
field.** Feasible, but as a **tiled pyramid**, not a monolithic array.

Proposed (author's call): keep the native sheets as the detail source;
build a tiled pyramid at 259 px/deg; keep PHYSICS on the coarse plane and
downscale; and produce a **32,768 x 15,360** (~2 km/px) intermediate now for
flat overlays and the globe.

## R50-4 — Q2 answered in session (advantages/drawbacks of the three ridge-test paths)

Reported in the reply, not ruled: (a) friction-sensitivity only, (b) build
depth-aware f/H steering, (c) defer until the thermal chain. Integrator
recommendation: (c) as the decision path, (a) opportunistically as a cheap
sanity check, (b) only if (c) shows the barotropic field is load-bearing.

---

**Awaiting confirmation before any canon edit:** the five items in
`CEAROI_ORBIT_CALENDAR_FINDINGS_2026-09-22.md` section 7.
