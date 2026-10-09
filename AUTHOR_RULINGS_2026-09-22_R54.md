# Author rulings — 2026-09-22 (R54)

Recorded by the integrator (S10). Authority: the author's session statements
of 2026-09-22, after the reef case was re-run at their direction.

Chain: R51 → R52 → R53 → **R54**.

**R54-1 SUPERSEDES R53-2.** The star decision is reversed on evidence the
author asked for and that did not exist when R53-2 was made.

---

## R54-1 — THE STAR: switched to the calculator's F5.6V

> *"Switch to the sheet's star"* — after *"Re-run the reef case first, then
> decide."*

| figure | **new (sheet)** | superseded (canon, R53-2) |
|---|---:|---:|
| Class | **F5.6V** | F3V |
| Mass | **1.220 M☉** | 1.233 |
| Luminosity | **2.215 L☉** | 2.310 |
| Radius | **1.120 R☉** | 1.126 |
| Temperature | **6,658 K** | 6,706 |
| Current age | **3.200 Gyr** | 2.700 |
| Habitable zone | **1.419 – 2.044 AU** | 1.450 – 2.088 |
| **Semi-major axis** | **1.5205 AU** | 1.526 |
| **Insolation** | **1,303.9 W/m² = 0.958× Earth** | 1,361.2 = 1.000× |

**The brightening to 2.310 L☉ is RETIRED.** The whole spreadsheet is now
internally consistent — planet, star and orbit tabs agree, and no tab needs
regenerating. R53-2's instruction to regenerate the sheet at 1.233 M☉ is
withdrawn.

**Orbit: a = 1.5205 AU, not the sheet's printed 1.52.** At M★ 1.220 the
sheet's 1.52 gives **619.69 Ed**, 0.05% short of R51's locked 620.0. Since
**R51-2's Köppen basis is twenty 30-Ed windows plus a 20-Ed remainder = 620
exactly**, the year is held at 620.0 and the semi-major axis carries the
rounding. The sheet's 1.52 is a display rounding of 1.5205.

**Eccentricity stays canon's 0.0167** (R53-9) — the sheet's 0.0067 is
separately stale, and canon's season lengths reproduce only at 0.0167.

## R54-2 — The evidence: the reef case re-run

Built as a North-type annual-mean diffusive EBM
(`c1_star_reef_test_v1`, `rf1/star_reef_test_20260922_v1/`), **validated
three ways before use**:

1. insolation P2 coefficient computed **−0.4767** against the literature
   **−0.477**;
2. the analytic two-mode solution **T₂ = Q₂/(B+6D)** reproduced by the
   numeric solve;
3. Earth calibration at D = 0.454 giving **mean 15.71 °C, equator 27.03,
   60° 1.01, drop 26.02** against real Earth's ~15 / ~26 / ~0 / ~26.

**And decisively — it reproduces canon's own recorded failure.** All three
stars tuned to the same 13.9 °C mean:

| configuration | A | vs Earth | equator | drop | implied max SST | reef |
|---|---:|---:|---:|---:|---:|---|
| OLD F7.4V 0.754× | 147.97 | −55.33 | **22.28** | 19.25 | 26.04 | **FAILS** |
| **SHEET F5.6V 0.958×** | **195.88** | **−7.42** | **24.55** | **24.46** | **28.31** | **supported** |
| canon F3V 0.992× | 203.84 | +0.54 | 24.93 | 25.33 | 28.69 | supported |

The old star comes out with the tropics at **22.28 °C** against canon's
recorded *"the tropical ocean capped at 23 °C and could not support reefs."*
**The model independently confirms the reasoning that motivated the
brightening — and then shows that reasoning does not extend to the sheet's
star.**

**Why the analogy failed:** the old star's problem was a **25% insolation
deficit** needing a greenhouse **55 W/m² stronger than Earth's**, which
flattened the profile to a 19.25 °C drop. The sheet's star is only **4%**
below Earth-normal and needs **7.4 W/m²**. Different regime entirely.

**It is also closer to the authored intent.** R53-6's **T2** target is a
~23 °C equator-to-60° drop, band 21–25: the sheet gives **24.46 ✓**, canon's
star **25.33** — at the very top edge. On equator, 60° and drop together the
sheet configuration is nearest canon's own intent profile (24.14 / 1.1 /
23.0).

## R54-3 — The greenhouse verification, as promised — and its result

The switch was offered conditional on verifying that **A ≈ 196 has a
physical source**. Done, and **reported honestly because it did not clear on
the first accounting**:

| contribution | W/m² |
|---|---:|
| CO₂ 565 ppm at 1.15 atm vs Earth 420 ppm at 1 atm (PP ratio 1.547) | **+2.33** |
| pressure broadening at 1.15 atm, strong-line regime (√1.15 = 1.0724) | ~+0.75 to +2.24 |
| **credible total** | **+3.1 to +4.6** |
| **required** | **+7.42** |

**A shortfall of roughly 3–4 W/m² at albedo 0.31.**

**It is resolved by the albedo, which moves the right way on its own.**

| albedo | A for 13.9 °C | vs Earth's A |
|---:|---:|---:|
| 0.3100 (authored) | 195.88 | −7.42 |
| 0.3060 (Earth's) | 197.18 | −6.12 |
| **0.2872** | **203.30** | **0.00** |

At **albedo 0.2872** the sheet's star needs *exactly Earth's greenhouse* — a
reduction of only **0.023** from the authored 0.31.

**And the new map predicts precisely that reduction, for reasons recorded
before this question was asked.** The canon validity audit states
independently: *"Polnaria at 4.33 M sq mi instead of 14.4 removes most of the
southern ice — less albedo, less thermal isolation."* **The 0.31 / 0.31506
albedo was computed on the old map with a Polnaria three times larger.**

**Verdict: not a blocker.** The shortfall is smaller than the albedo revision
the new map already implies, and **R53-4 already requires the model to compute
its own Bond albedo and report it against the authored 0.31**. So **A is NOT
fixed at 196** — it is whatever the realized albedo implies, and it is settled
at the EBM step with real numbers rather than assumed now. **Fixing A at ~196
in advance would be the F07 trap repeated.**

## R54-4 — What survives the switch, checked rather than assumed

| claim | status |
|---|---|
| **Illiriac UV justification** | **SURVIVES.** F5.6V at 6,658 K vs F3V at 6,706 K differ by only **+2.14%** in UV-B spectral radiance per unit total flux. It was the far cooler **F7.4V** that failed to provide the justification, not F5.6V. |
| **Extended stellar lifetime** | **SURVIVES and reproduces.** The sheet's naive 5.507 Gyr with canon's rotational-mixing override (+20–25%) and metal-rich opacity (+5–10%) gives **6.94–7.57 Gyr** against canon's printed **7.4–7.7**. |
| **Exotic (r-process) formation, fast rotation** | unaffected — narrative, not calculator output |
| **Nairus at 1.26 AU** | **outside the habitable zone** (1.419–2.044) — unchanged from canon |
| **Reza at 2.04 AU** | **inside, but now MARGINAL** — the outer edge moves 2.088 → **2.044**, and Reza sits 0.004 AU inside it. Flagged. |
| Moon, tides, Roche, Hill | unaffected — they depend on **planet** mass (R53-1), not stellar |
| β, Hadley terminus | unaffected — rotation and radius only |
| R51-2 Köppen / 16-phase bases | **preserved** — the year is held at 620.0 exactly |

## R54-5 — Canon sweep required

Beyond R53-1's planet sweep, `canon_final/01` and
`reference/CEAROI_PLANETARY_REFERENCE.md` now need the **star and orbit**
swept: class, mass, luminosity, radius, temperature, age, habitable zone,
semi-major axis and **insolation (1,361.2 W/m² = 1.000× → 1,303.9 = 0.958×)**.
The rev-5/rev-7 brightening narrative is **marked superseded, not deleted**,
together with the reason it is being retired — the reef case that motivated it
has been re-tested and does not require it.

**§2c note.** Insolation falls 4.2% and the world is marginally cooler at
fixed greenhouse. This is **not** negative drift: the mean is held at the
target by the greenhouse, the gradient moves **toward** the authored intent,
and the reef band is retained. Reported, not flagged.

---

**Open after R54:** whether to accept the 620.0-Ed-exact a = 1.5205 or the
sheet's printed 1.52 (619.69 Ed); the greenhouse/albedo reconciliation at the
EBM step; and from R52/R53 — ADQ-31, ADQ-32, ADQ-33, ADQ-26, **Gate A**, and
gate 10.
