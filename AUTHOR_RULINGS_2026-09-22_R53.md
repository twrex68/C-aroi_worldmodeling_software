# Author rulings — 2026-09-22 (R53)

Recorded by the integrator (S10). Authority: the author's session statements
of 2026-09-22, supplying the worldbuilding calculator's **planet** and **star**
tabs and answering the reconciliation questions in
`CEAROI_PLANET_BLOCK_RECONCILIATION_2026-09-22.md`.

Chain: R51 → R52 → **R53**.

---

## R53-1 — The PLANET block: the sheet ADOPTED, canon swept

The calculator's planet tab is authoritative for the bulk block. Canon is
swept to match. Every superseded value is marked, not deleted.

| figure | **new (sheet)** | superseded (canon) | delta |
|---|---:|---:|---:|
| Mass | **3.261 M⊕** | 3.306 | −1.36% |
| Density | **4.000 g/cm³** | 4.057 | −1.40% |
| Gravity | **1.198 g = 11.751 m/s²** | 1.215 / 11.92 | −1.40% |
| Escape velocity | **15.73 km/s = 1.406 v⊕** | 15.84 / 1.416 | −0.69% |

**Derived figures swept with it:**

| figure | **new** | superseded |
|---|---:|---:|
| Relief ceiling, gravity-only | **25,475 ft** | 25,128 |
| Relief ceiling, illiriac ×1.10 | **28,022 ft** | 27,641 |
| Atmospheric scale height | **6.96 km** | 6.87 |
| Sidereal month | **23.007 Ed** | 22.852 |
| Synodic month | **23.894 Ed = 20.480 ld** | 23.726 / 20.337 |
| Synodic months per year | **25.948** | 26.131 |
| Spring / neap tide | **1.865 / 1.500 m** | 1.84 / 1.48 |
| Roche limit / Hill sphere | **24,225 / 3,220,367 km** | 24,336 / 3,235,112 |

**The relief ceiling RISES.** Approved heights v14/v15 sit *further below* it.
**No terrain re-run is implied** — this is headroom, not a violation.

**Unchanged and confirmed mass-independent:** radius, circumference, surface
area, degree-distance, the 620-Ed year, obliquity, rotation, CMF, **β and the
Hadley terminus**, and **R51-2's Köppen and 16-phase model bases**. A
correction to an earlier integrator draft: R51-2 fixed those on the *year*,
which comes from *stellar* mass — **only the lunar count moved.**

**The calculator does not enforce rocky consistency** — it computes radius
from mass and a **freely-set density**. This confirms the R52-1 licence
finding at its source: there was never a check to fail.

## R53-2 — The STAR block: CANON STANDS, the sheet regenerated

> *"Canon's star stands — regenerate the sheet at 1.233"*

**F3V · 1.233 M☉ · 2.310 L☉ · 1.126 R☉ · 6,706 K** is authoritative. The
sheet's star tab (F5.6V, 1.220, 2.215) is the **pre-brightening snapshot** and
is to be regenerated at 1.233 M☉.

**Three independent checks establish these are ONE model at two masses**, not
a disagreement:

1. **Mass–luminosity exponent** ln(2.310/2.215)/ln(1.233/1.220) = **3.96** —
   the standard main-sequence L ∝ M⁴.
2. **Effective temperature** 5772·L^0.25/R^0.5 gives **6,706 K** for canon
   (prints 6,706) and 6,654 K for the sheet (prints 6,658).
3. **Habitable zone** — canon's 1.450–2.088 scaled by √(2.215/2.310) gives
   **1.420–2.045**, the sheet's 1.419–2.044 **exactly**. The sheet's max age
   is likewise **10 Gyr × M/L = 5.508** against its printed 5.507.

**The two authored overrides stand, re-affirmed by the author:** the fast
rotator from exotic (r-process) star formation, whose rotational mixing
extends the lifetime from the naive **5.507 → 7.4–7.7 Gyr**, and the elevated
**2× UV-A / 2.3× UV-B** supporting illirium. The calculator cannot model
rotational mixing, so the lifetime override is correct rather than
contradicted. **Checked: the UV claim is robust** — across the 48 K
temperature difference between the two star blocks, UV-B spectral radiance per
unit total flux differs by only **+2.14%**.

**The sheet's ORBIT tab is stale too.** Working back from its own 286 K at
greenhouse 1.15 and albedo 0.31 gives a ≈ 1.548 AU and a **637.1-Ed year** —
essentially the 638.5 Ed canon explicitly retires. **R51's 1.526 AU /
620.07 Ed stands.**

**The rule applied, so it is not arbitrary:** *take the later deliberate
decision, identified by whether a recorded reason exists for the change.* No
ruling records a reason for density 4.000 → 4.057, so the sheet wins the
planet. Canon records the brightening with a stated purpose, so canon wins the
star.

**(impl)** The spreadsheet is currently in a **mixed state**. To be the source
of record again it should be regenerated with **stellar mass 1.233 M☉ and
planet density 4.000 g/cm³**, after which every tab agrees with canon and the
286 K corrects itself.

## R53-3 — D3 CLOSED: the radius is 10,512.07 km

The sheet and canon agree exactly, and canon's derived geometry reproduces:
circumference **41,041 mi**, surface area **536.2 M sq mi**, 1° latitude
**114.003 mi**.

`cearoi_metric_v1.py` carries **`RADIUS_KM = 10509.0`**, inherited from
`CEAROI_V3_CONSTANTS.md`'s "6,530 mi" — but 10,512.07 km is **6,531.9 mi**.
The constants document rounded down and the build inherited it. **Every
distance in the build is 0.029% short.** To be corrected at source.

## R53-4 — Bond albedo: 0.31 KEPT, and the model computes its own

> *"keep .31, but compute from model to see if they differ significantly, more
> for defensibility then anything else"*

**0.31 is an authored scenario input and is retained as such.** Under F07 it
is **declared, not removed** — the audit's own permitted alternative.

**In addition, the cascade computes its own Bond albedo** from the realized
land, ice, ocean and cloud distribution and **reports both side by side**. If
they diverge materially that is a finding to bring back, not an error to
suppress. This is defensibility: the authored value is stated as a choice, and
the model's independent value shows what the world would produce on its own.

**The 14.20 °C target is NOT retained** — it is unambiguously the old
cascade's own output fed back as its own target, and is map-derived and
invalid under §3b.

## R53-5 — Surface pressure: DEFERRED — **now CLOSED by R53-11, hold 1.15 atm**

The 1.36% gravity drop must go somewhere: hold **1.15 atm** and the
atmospheric column mass rises, or hold the column mass and pressure falls to
**1.134 atm**. Carried in the F08 input graph as an **open scenario
parameter**; it blocks nothing in steps 0–5.

**Checked and cleared:** via scale height this couples to refraction and so to
the D05 polar bands — the band starts shift by **0.013°**, below the 0.05°
tolerance. **D05 stands either way**; recheck only if the column-mass option
is taken.

---

## R53-6 — THE TUNING TARGET, AUTHORED. This supersedes "hit 13.9 °C."

> *"the real goal was to produce a slightly cooler earth, the slightly
> increased greenhouse effect flattens the temperature gradient slightly but
> not wildly from earths. this leads to tropics and deserts with less extreme
> average and peak temperatures which reads more comfortable to a
> european/north american, broad subtropics, continental, temperate, and
> oceanic climate, and a large scandinavia type climate at the north of LP.
> targets given were ~1 degree c cooler then earth, but the above narrative
> description is the tuning target"*

**This is the acceptance criterion for the entire climate cascade.** The
number is the sanity check; **the pattern is the target.** A run that lands on
13.9 °C with Earth's gradient has FAILED; a run that misses the mean by half a
degree with the right gradient and the right zone mix has PASSED.

### The intent, quantified

Canon's latitude profile is map-derived and invalid **as values**, but its
**shape encodes the intent** and survives as a test. Measured against Earth's
zonal means:

| lat | Cëaroi | Earth | diff |
|---:|---:|---:|---:|
| 0° | 24.1 | 26.0 | **−1.9** |
| 20° | 21.0 | 25.0 | **−4.0** |
| 30° | 16.9 | 21.0 | **−4.1** |
| 40° | 12.0 | 14.5 | −2.5 |
| 60° | 1.1 | 0.0 | **+1.1** |
| 70° | −3.3 | −8.0 | **+4.7** |
| 80° | −5.4 | −16.0 | **+10.6** |

**Cooler in the tropics and subtropics, warmer at the poles** — equator-to-60°
drop **23.0 °C against Earth's 26.0**, i.e. **3 °C flatter**. That is
"slightly but not wildly" exactly. **The author's narrative and canon's
profile describe the same world**, which means the shape is a recoverable
target even though the numbers must be re-solved.

### The acceptance scorecard

| # | criterion | test |
|---|---|---|
| **T1** | ~1 °C cooler than Earth | global mean ≈ **13.9 °C** (Earth ≈ 14.9). A sanity band, not a fitting target. |
| **T2** | gradient flattened slightly, not wildly | equator-to-60° drop ≈ **23 °C** (Earth 26). Accept roughly 21–25; **reject a drop at or above Earth's**, and reject a runaway flat world. |
| **T3** | tropics and deserts less extreme in **average AND peak** | tropical zonal mean ≈ **2–4 °C below Earth's**; and **peak** land temperatures, not just means — this needs the seasonal extremes, not the annual field. |
| **T4** | broad subtropics, continental, temperate, oceanic | Köppen **C and D shares clearly dominant** over B; report **Cfb/Cfa/Dfb separately**, not lumped. |
| **T5** | **a large Scandinavia-type climate at the north of LP** | northern LP resolves to **Dfb/Dfc/Cfb** — mild for its latitude, ice-free access, real growing season. |
| **T6** | reads comfortable to a European / North American | the §2b habitability read-out, plus the F13 comfort diagnostics: heat/cold duration, growing season, drought season. |

**T5 is the direct acceptance test for the D08 ridge experiment.** R47-3's
standing instruction — *the ridge moves if it deflects warmth away from the
Sironia/Maris coasts* — now has a named target: **northern LP must come out
Scandinavian.** The ridge is judged against that, not against a transport
number.

**T3 bears on ADQ-33.** "Deserts with less extreme temperatures" is a
different requirement from "less desert." The arid-drift flag should be
decided against **BW area AND desert severity**, reported separately.

### R53-6a — A tension flagged, not resolved

**The stated mechanism is not present in canon's numbers.** The author names
"the slightly increased greenhouse effect" as the cause of the flattening. But
canon prints **greenhouse 1.658 against Earth's 1.653 — +0.3%**, which is
Earth's greenhouse to three figures. Canon *also* carries **CO₂ at 965 ppm**,
about **2.3× Earth's**, which should give a clearly stronger greenhouse.

**So canon's flatter profile is not explained by its own greenhouse figure.**
Either the 1.658 is wrong, or it was fitted and silently absorbed the
discrepancy (which is exactly the F07 pattern). Other mechanisms genuinely
available on Cëaroi and worth testing rather than assuming:

- **β = 0.518× Earth** (28-hour day) — weaker Coriolis, more efficient
  poleward heat transport; canon's own `03` already reports gyre transports
  several times Earth's;
- **~71–73% ocean fraction** — greater thermal inertia;
- **CO₂ 965 ppm** — a real greenhouse increase the 1.658 does not reflect.

**Action: reconcile the greenhouse figure against the CO₂ figure at the EBM
step**, and report which mechanism actually produces the flattening rather
than assuming it is the greenhouse. Under §3c a deviation is a finding only
when the *scaling* breaks — here the scaling appears to break, and that is
worth knowing before the cascade is tuned.

---

**Open after R53:** the orbit/system tab (to confirm a = 1.526 AU directly
rather than by inference); the surface-pressure choice (climate gate); the
greenhouse/CO₂ reconciliation (EBM step); and from R52 — ADQ-31, ADQ-32,
ADQ-33, ADQ-26, **Gate A**, and gate 10.

---

# ADDENDUM — the orbit and atmosphere tabs, and a retraction

Author, supplying the orbit/atmosphere tabs and the reading convention:

> *"where the greenhouse effect and much else is given as a multiple of earths"*

## R53-7 — RETRACTION: the sheet DOES close on its own temperature

An earlier integrator finding said the planet tab's 286 K "does not follow
from the sheet's own tabs" and showed a 2.65 K internal gap. **That was my
wrong parameterisation and is withdrawn.**

With the Earth-multiple convention the sheet closes **exactly**:

| step | value |
|---|---:|
| Cëaroi T_eq (L 2.215, a 1.520, A 0.31) | **251.00 K** |
| Earth's greenhouse increment, sheet basis | **30.43 K** |
| × 1.15 | **35.00 K** |
| T_surf = 251.00 + 35.00 | **286.00 K** ✅ |

The greenhouse is a **temperature increment expressed as a multiple of
Earth's**, not a ratio and not a flux factor. The spreadsheet is coherent
across all four tabs.

## R53-8 — The R53-6a tension is VINDICATED, and canon is the error

The convention makes the flag sharper, not weaker:

- **the sheet** says Cëaroi's greenhouse is **1.15× Earth's** — "slightly
  increased", exactly the author's stated mechanism for flattening the
  gradient;
- **canon** prints *"greenhouse 1.658 (Earth 1.653)"* = **1.003× Earth's** —
  i.e. Earth's greenhouse to three figures.

**Canon and the intent disagree, and canon is wrong.** The CO₂ figures point
the same way and confirm it independently:

| | CO₂ | partial pressure | vs Earth | forcing | ΔT (no feedback) |
|---|---:|---:|---:|---:|---:|
| **sheet** | **565 ppm** | 0.000650 atm | **1.55×** | +2.33 W/m² | ~+1.9 K |
| canon | 965 ppm | 0.001110 atm | 2.64× | +5.20 W/m² | ~+4.2 K |

**Canon's atmosphere block carries more CO₂ but no more greenhouse — it is
incoherent. The sheet is coherent on both.** With water-vapour feedback the
sheet's +2.33 W/m² plausibly reaches the ~+4.6 K that 1.15× Earth's greenhouse
implies.

**(impl) Sweep canon to the sheet on both: CO₂ 565 ppm, greenhouse 1.15×
Earth**, replacing the 1.658/1.653 flux-ratio statement with the Earth-multiple
convention and the composition sweep (N₂ 77.7435 / O₂ 21.25 / Ar 0.95 /
CO₂ 0.0565, summing to exactly 100%).

## R53-9 — ECCENTRICITY: canon wins, and it is load-bearing

The orbit tab carries **e = 0.0067** (perihelion 1.510 / aphelion 1.530 AU,
which checks to e = 0.00658). Canon carries **0.0167**.

`CEAROI_PLANETARY_REFERENCE` rev 5 records the change with a reason:
*"orbital eccentricity rises from 0.0067 to 0.0167 (Earth's own value), with
perihelion fixed at solar longitude 337.5°."* **The sheet predates it.**

**Reproduced, and decisive:**

| e | N spring / summer / autumn / winter (Ed) | spread |
|---|---|---:|
| 0.0067 (sheet) | 154.3 / 156.7 / 155.7 / 153.3 | 3.5 |
| **0.0167 (canon)** | **153.2 / 159.3 / 156.8 / 150.7** | **8.6** |
| canon prints | 153.2 / 159.3 / 156.8 / 150.8 | 8.5 |

**Canon's season lengths reproduce at 0.0167 and not at 0.0067.** The
perihelion asymmetry that *"sustains the southern ice dome"* is entirely a
product of the raised eccentricity. **Canon stands; the orbit tab is stale on
e as well as on a.**

## R53-10 — The orbit tab confirms the star/orbit pairing, and R = 10,512.07 twice over

- **Period.** a = 1.52 with **M★ 1.220** gives **619.69 Ed** against the tab's
  printed 619.702 — but with M★ 1.233 it gives 616.42. **The star and orbit
  tabs are a matched pre-brightening pair**, confirming R53-2 directly rather
  than by inference. Canon's 1.526 AU at 1.233 M☉ → 620.07 Ed stands.
- **Horizon distance.** √(2Rh) at h = 1.83 m gives **6.2028 km** against the
  tab's 6.203. **An independent confirmation of R = 10,512.07 km** from a
  completely different formula. **D3 is doubly closed.**

## R53-11 — SURFACE PRESSURE: R53-5 is now ANSWERED — hold 1.15 atm

The atmosphere tab carries **Atmospheric Pressure 1.15 atm as an INPUT**, and
its density closes on it: mean molar mass **28.983 g/mol** at 1.15 atm and
286 K gives **1.4202 kg/m³** against the tab's printed 1.420.

**So 1.15 atm is authored. Hold it; the column mass adjusts to the lower
gravity.** O₂ partial pressure checks too: 0.244375 atm = **1.166× Earth's**,
against canon's stated 1.17×.

**R53-5's deferral is closed.** The D05 recheck it was conditional on is not
needed — the band starts stand as derived.

## R53-12 — TWO NEW QUESTIONS THIS OPENS

### (a) Which Earth baseline does the multiple run against?

The sheet's greenhouse multiple is defined against an Earth of **ΔT 30.43 K,
surface 284.1 K = 10.95 °C**. The standard Earth global mean is **288 K =
14.85 °C** with **ΔT ≈ 33 K**. The difference is not cosmetic:

- on the sheet's basis, 1.15 × 30.43 = **35.0 K**;
- on the standard basis, 1.15 × 33 = **37.95 K** — **+3 K warmer**.

And it inverts the goal itself: **in the sheet's own frame Cëaroi at 286 K is
1.9 K WARMER than its Earth; in the standard frame it is 2.0 K COOLER.**
*"About 1 degree cooler than Earth"* **flips sign depending on which Earth is
meant.** This must be fixed before any target is set.

### (b) Canon's star makes the world ~2 °C warmer than the sheet's 13 °C

On the **same** 1.15× greenhouse increment of 35.0 K:

| star | S | T_eq | T_surf |
|---|---:|---:|---:|
| sheet (L 2.215, a 1.520) | 1,304.8 | 251.00 K | **286.0 K = 12.85 °C** |
| **canon (L 2.310, a 1.526)** — adopted at R53-2 | 1,350.1 | 253.15 K | **288.15 K = 15.00 °C** |

**R53-2 adopted canon's star, which puts the zero-dimensional estimate at
~15.0 °C — about 1.1 °C ABOVE the ~13.9 °C goal**, and 2.2 °C above the
sheet's 13 °C. The brightening that was done to restore Earth-normal
insolation for the reef band also pushes the mean past the target.

**These are zero-dimensional estimates, not EBM results, and the real albedo
will move them.** But the star choice is now locked and is expensive to
revisit later, so the tension is recorded here rather than discovered at the
EBM step.
