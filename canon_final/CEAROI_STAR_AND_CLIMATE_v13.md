# Anas — new star block and the climate constants it implies

> **R69 (2026-09-22):** luminosity is now **2.2194 L☉** (+0.2%) and the greenhouse multiple is **1.065**; see `canon_final/01` and derivation 37. The 2.215 L☉ / 1.05 figures below are superseded and kept as the record.


**Author-supplied 2026-09-14. Supersedes the F3V / 2.310 L☉ regime, which is retired.**
Computed with `modeling/scripts/ebm_v13.py`; Earth calibrated first per the energy-balance method.

> ⚠️ **One reading needs confirmation before this becomes canon — see §3.** Everything else is settled.

---

## 1. The star, as supplied

| | |
|---|---|
| Class | **F5.6V** |
| Mass | 1.220 M☉ |
| Current age | 3.200 Gyr (max 5.507) |
| Radius | 1.120 R☉ |
| **Luminosity** | **2.215 L☉** |
| Density | 0.868 D☉ |
| Temperature | 6,658 K |
| **Greenhouse effect** | **1.05** (see §3) |
| **Atmospheric pressure** | **1.15 atm** |

Atmosphere:

| Gas | % | Partial pressure |
|---|---|---|
| Nitrogen N₂ | 77.7435 | 0.89405 atm |
| Oxygen O₂ | 21.25 | **0.24438 atm** |
| Argon Ar | 0.95 | 0.01093 atm |
| Carbon dioxide CO₂ | 0.0565 | **0.00065 atm = 565 ppm** |

Two things worth noting downstream: **pO₂ is 0.244 atm against Earth's 0.21** — 16% richer, which
matters for fire behaviour, metabolic ceilings and the illiriac-biology flags in master-prompt §2a.
And **CO₂ at 565 ppm is about 1.35× Earth's**, which independently supports the greenhouse reading
in §3.

## 2. What changes

Orbit **1.526 AU, obliquity 24°**, e = 0.0167 (**R51, 2026-09-22**; *superseded: 1.52 AU, 21°*).

| | retired (F3V) | **new (F5.6V)** |
|---|---|---|
| Luminosity | 2.310 L☉ | **2.215 L☉** |
| Insolation S₀ | 1,360.9 W/m² = 1.000 × Earth | **1,305.0 W/m² = 0.9587 × Earth** |
| Bond albedo | 0.31506 | 0.31506 (unchanged) |
| Absorbed flux | 232.9 W/m² | **223.5 W/m²** |
| Effective temperature | −19.9 °C | **−22.60 °C** (250.55 K) |
| Greenhouse factor g | 1.658 | **1.736** (pending §3) |
| **OLR intercept A** | 203.45 W/m² | **193.30 W/m²** |
| OLR slope B | 2.09 | 2.09 (unchanged) |

The star is **4% dimmer** and the greenhouse **5% stronger**, which very nearly cancel at the global
mean. Per the energy-balance method's headline finding, though, they do *not* cancel in shape:
lower insolation with more greenhouse gives a **flatter** equator-to-pole gradient.

## 3. ⚠️ "Greenhouse Effect 1.05" — which reading?

The number is ambiguous and the three candidate readings are not close. Computed against the new
star's absorbed flux of 223.5 W/m²:

| Reading | Global mean | Verdict |
|---|---|---|
| (i) g = 1.05 absolute (surface-to-TOA flux ratio) | **−19.52 °C** | snowball — impossible |
| **(ii) g = 1.05 × Earth's 1.653 = 1.736** | **+14.43 °C** | **lands on canon's 14.20 °C** |
| (iii) T_s = 1.05 × T_eff | **−10.07 °C** | far too cold |

**Reading (ii) is adopted pending confirmation.** Three things support it: it reproduces the canon
target to within 0.23 °C without any tuning; the previous canon block quoted greenhouse in exactly
this flux-ratio convention ("greenhouse 1.658, Earth's is 1.653"), so 1.05 sits naturally as a
multiple of Earth rather than an absolute; and the supplied atmosphere — 565 ppm CO₂, 1.15 atm total
with the pressure broadening that implies — is precisely an atmosphere that should run a little
stronger than Earth's, not twenty times weaker.

**If (ii) is wrong, everything below changes and the world freezes.** Confirm before this is locked.

## 4. Results — Earth calibrated first, then Cëaroi

Earth, with the method's own constants (D = 0.630, A = 205.5, B = 2.09, α = 0.30), exact numerically
integrated insolation rather than a Legendre approximation:

| | model | benchmark |
|---|---|---|
| global mean | 15.35 °C | 14.90 |
| tropical mean | 23.60 | 22.49 |
| equator | 24.98 | 24.09 |
| pole | −5.83 | −3.34 |
| 0 °C isotherm | 67.0° | 65.7° |

Within 1–2.5 °C on the same constants — the residual is exact-integration versus Legendre. Calibration
passes.

**Cëaroi on the new star** (D = 0.63, the pipeline's Earth-calibrated value):

| | retired regime | **new regime** |
|---|---|---|
| global mean | 14.01 °C | **14.29 °C** (canon target 14.20) |
| tropical mean | 22.37 | **22.31** |
| equator | 23.80 | **23.68** |
| pole | −7.74 | **−6.57** |
| **0 °C isotherm** | 62.9° | **64.8°** |

Annual-mean profile, new regime:

| lat | °C | | lat | °C |
|---|---|---|---|---|
| 0° | 23.68 | | 55° | 4.86 |
| 10° | 22.91 | | 60° | 2.20 |
| 20° | 20.58 | | **65°** | **−0.05** |
| 30° | 17.04 | | 70° | −2.08 |
| 40° | 12.40 | | 75° | −3.87 |
| 45° | 10.00 | | 80° | −5.01 |
| 50° | 7.30 | | 90° | −6.57 |

The gradient flattens exactly as predicted: the tropics barely move (−0.12 °C) while the pole warms
**+1.17 °C**, pushing the 0 °C isotherm **1.9° poleward**.

## 5. The answer for fjord carving

`CEAROI_L3_TOPOGRAPHY.md` §2b states *"the 0 °C isotherm sits at 73°"*. That was computed on the
retired F7.4V / greenhouse-2.187 regime and **is wrong under both the F3V and the new F5.6V blocks**.
The correct annual-mean figure is **64.8°**.

But the annual-mean isotherm is not what carves fjords — **the winter sea-ice line is**, and those are
different quantities. The drawn ice belt on the maps is **39.9–46.3°N / 41.0–48.3°S**, and L1
independently predicted a **±42.9°** winter sea-ice line from insolation alone, which is the
cross-check L3 recorded.

Under the new regime that winter line shifts poleward by roughly the same ~2° as the annual-mean
isotherm, to about **±45°** — which still falls **inside the drawn belt's 39.9–46.3° range**.

**So there is no conflict, and fjord carving is unblocked:** the drawn ice belt remains canon and is
still consistent with the model. The ±45° figure is an estimate scaled from the annual-mean shift; a
proper seasonal EBM with land/ocean heat capacity would pin it exactly, and should be run before L5
rather than before L3.

## 6. Pipeline constants are out of step — three ways

`modeling/scripts/00_constants.py` currently carries:

```python
S0     = 1361.2 * 1.02     # 1.02 x Earth
ALBEDO = 0.30
A_OLR  = 232.44
B_OLR  = 2.09
D      = 0.63              # in 01_ebm.py
```

None of the first three match canon even before the star change: canon rev 7 had S₀ = 1.000 × Earth
and albedo 0.31506. And A_OLR = 232.44 with those values implies a global mean of about 5 °C from the
EBM alone, not 14.2 — so the pipeline must be recovering the mean through later terms, which should be
made explicit rather than left implicit.

**Proposed replacement** (pending §3):

```python
S0     = 1305.0            # 2.215 Lsol at 1.52 AU = 0.9587 x Earth
ALBEDO = 0.31506
A_OLR  = 193.30
B_OLR  = 2.09
D      = 0.63
P_SURF = 1.15              # atm
PO2    = 0.244375          # atm
PCO2   = 0.00064975        # atm = 565 ppm
```

Not applied yet — `00_constants.py` feeds every pipeline step, so it waits on the §3 confirmation.

## 7. Other canon updates from this session

- **Radius standardised** on **6,530 mi / 41,030 mi circumference / 113.972 mi per degree /
  535.8 M sq mi surface** (author ruling: the L3 doc's 1.650 R⊕ did not hold enough significant
  digits). `CEAROI_L3_TOPOGRAPHY.md` §2b's 41,042 / 114.01 / 536.2 figures are superseded.
- **Riftlands floor** restated: a cracked and broken ancient seabed, **250 m below sea level ± 50 m**
  (−820 ft ± 164 ft), with the four Sil craters deeper and wider per canon. This replaces the
  −800 ft ± 200 ft figure and is consistent with it.
- **Lake depths** (author): see §8.

## 8. Lake depths — one reading to confirm

Author, 2026-09-14: *"average 300m meters max 800 meters. lake 5 (south central) average 250m max
600 m, lake 6 (east) average 300m max 650m."*

| Body | avg | max | source |
|---|---|---|---|
| Carrand Sea | 700 m | 1,500 m | existing canon |
| Northern great lakes (two) | 500 m | 1,000 m | existing canon |
| **Lake 4** (west, drains into the Carrand) | **300 m** | **800 m** | **this reading — confirm** |
| Lake 5 (south central) | 250 m | 600 m | author |
| Lake 6 (east) | 300 m | 650 m | author |

⚠️ The first figure was given without a label. It is read as **lake 4**, because that was the body
whose depth was asked for and because canon already fixes the two great lakes at 500/1,000. The
alternative reading is that 300/800 **revises** the great lakes downward — which would also change
the Carrand system's volume. Confirm which.

---

## ⚠ Status note added 2026-09-22 (S10, R54)

**This document was found AFTER the S10 star analysis was done, not before it.
That is a master-prompt §3a failure by the integrator and is recorded as such.**

What it means for R54:

- **R54-1 RESTORES a decision the author had already made here on 2026-09-14**,
  not a new one. This document already supplies F5.6V / 1.220 M☉ / 2.215 L☉ and
  already states that the F3V / 2.310 regime "is retired". Canon reverted to
  F3V at some point after; today's switch puts it back.
- **It independently corroborates the S10 work**: insolation 1,305.0 W/m² =
  0.9587× Earth (S10 got 1,303.9 = 0.958× at a = 1.5205); CO₂ 565 ppm and the
  full atmosphere; and the mechanism — *"lower insolation with more greenhouse
  gives a flatter equator-to-pole gradient"* — which S10 re-derived from
  scratch.
- **Its OLR intercept A = 193.30 W/m²** for the new star sits close to S10's
  independently computed **195.88** at albedo 0.31 (this document uses 0.31506).

**Two things it leaves open, which S10 does not settle either:**

1. **The greenhouse number has CHANGED in the author's own sheet.** This
   document records the supplied value as **1.05**; the planet tab supplied on
   2026-09-22 reads **1.15**. That is a change, not a transcription error, and
   the two are not interchangeable.
2. **§3's reading was never confirmed** — it says "Confirm before this is
   locked," and it was not. Its adopted reading (ii), *greenhouse = multiple of
   Earth's FLUX ratio*, gives 1.05 × 1.653 = 1.736 and lands on the old 14.20 °C
   target. **But that reading does NOT reproduce the current sheet**: 1.15 ×
   1.653 = 1.901 implies a surface temperature near 21 °C, whereas the sheet
   itself prints **286 K = 13 °C**. The reading that DOES reproduce the sheet
   exactly is *greenhouse = multiple of Earth's temperature INCREMENT*
   (1.15 × 30.43 K = 35.00 K above T_eq 251.00 K = 286.00 K).

### RESOLVED, 2026-09-22, by the prior work the integrator should have read first

A wider repo search found **`Claude outputs/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md`
(2026-09-16), the standing v3 build method**, which states the convention
outright in its EBM section:

> *"A bisected to the canon global mean **13.9 °C** (= airless −21.3 °C +
> **1.05× Earth's 33.4 K greenhouse**)"*

**The convention is the TEMPERATURE-INCREMENT multiple, against Earth's
standard ~33.4 K. Reading (ii) above — the flux ratio — is WRONG and is
withdrawn.** §3's warning that "if (ii) is wrong, everything below changes"
applies: the profile and isotherm figures in §4 and §5 were computed on it.

**Three further consequences:**

1. **The tab's printed 286 K corresponds to greenhouse 1.05, NOT the 1.15 it
   also prints.** At T_eq 251.00 K: 1.05 × 33.4 = 35.07 K → **286.07 K** ✅;
   1.15 × 33.4 = 38.41 K → 289.41 K ✗. The two fields on the supplied tab
   disagree with each other, and only 1.05 is self-consistent.
2. **The build spec already carries S₀ = 1304 W/m² (0.958× Earth) and
   obliquity 24°** — i.e. *the adopted star*. R54-1 therefore restores the v3
   design configuration; canon had drifted to the F3V brightening.
3. **It also specifies LATITUDE-DEPENDENT transport, D ≈ 0.42 in the deep
   tropics rising to 0.88 at midlatitudes**, explicitly to *"warm the equator
   for rainforest while preserving the comfortable band"*. The constant-D model
   used in the S10 reef test is a simplification; the design recipe already
   resolves the tropics-versus-gradient tension this way.

**It is also less load-bearing than stated above**, because the spec *bisects A
to the target mean* rather than asserting the greenhouse. The multiple is a
descriptive sanity figure; **A is solved**, which is independently what R54-3
concluded. What matters operationally is the **target mean, 13.9 °C**.
