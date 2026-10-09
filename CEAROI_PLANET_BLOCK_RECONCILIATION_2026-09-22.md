# Cëaroi — planet calculator block vs canon: reconciliation

**Integrator, 2026-09-22 (S10). Status: REPORTED, awaiting the author.**
**Nothing has been edited in canon.**

Source supplied by the author: the **planet tab** of the worldbuilding
calculator spreadsheet, named as the source of record for planet, star, moon
and system physical characteristics.

Required by master prompt **§3b** (audit and ask at every completion) and
**§3c** (check before asserting physics). This is a **configuration-level**
conflict, not a map-derived one — so §3b's "invalid until re-derived" clause
does not apply; what applies is the ordinary canon-precedence question of
**which source is authoritative**.

---

## 1. The block is internally consistent. It checks out.

Every derived figure on the tab reproduces from mass, radius and density to
within display rounding:

| check | computed | sheet | agreement |
|---|---:|---:|---|
| mass 3.261 M⊕ → kg | 1.94753e25 | 1.94747e25 | +0.003% |
| R from M and ρ = 4.000 | 10,514.3 km | 10,512.07 | +0.021% |
| R/R⊕ | 1.64999 | 1.650 | exact |
| ρ from M and R | 4.0025 g/cm³ | 4.000 | +0.06% |
| **gravity** | **11.763 m/s² = 1.1995 g** | 11.751 / 1.198 | +0.10% |
| **escape velocity** | **15.726 km/s = 1.4059 v⊕** | 15.73 / 1.406 | −0.03% |

**The tool does not enforce rocky consistency.** It computes radius from mass
and density, with **density a free input**. That is how the ADQ-39 block
arose without anyone making an error — there was never a check to fail. This
*confirms* the R52-1 licence framing at its source rather than undermining it.

## 2. It disagrees with canon on five figures

| figure | **sheet** | canon | canon is |
|---|---:|---:|---|
| Mass | **3.261 M⊕** | 3.306 M⊕ | **+1.38%** |
| Density | **4.000 g/cm³** | 4.057 | **+1.43%** |
| Gravity | **1.198 g / 11.751 m/s²** | 1.215 g / 11.92 | **+1.42%** |
| Escape velocity | **15.73 km/s** | 15.84 | **+0.70%** |
| Bond albedo | **0.31** | 0.31506 | **+1.63%** |
| Mean surface T | **286 K = 13 °C** | 14.2 °C (invalid, map-derived) | **+1.2 °C** |
| Radius | 10,512.07 km | 10,512 km | ✅ agree |
| CMF, tilt, rotation, tropics, polar circles | 36%, 24°, 28 h, 0–24°, 66–90° | identical | ✅ agree |

**Both blocks are self-consistent — they just sit on different densities.**
Canon = (R 1.650, ρ 4.057) → M 3.306. Sheet = (R 1.650, ρ 4.000) → M 3.261.
The sheet's density looks like a deliberate round number; canon's looks like
the value that was current when the canon block was written. **Whichever is
adopted, the other's derived figures must be swept.**

## 3. Canon's GEOMETRY is correct — and it settles D3

At R = 10,512.07 km: circumference **41,041 mi**, surface area
**536.2 M sq mi**, 1° latitude **114.003 mi**. Canon prints 41,042 / 536.2 /
114.01. **Exact agreement.**

**D3 is therefore resolved against the build.** `cearoi_metric_v1.py` carries
`RADIUS_KM = 10509.0`, from `CEAROI_V3_CONSTANTS.md`'s "6,530 mi". But
10,512.07 km = **6,531.9 mi** — the constants document rounded 6,531.9 down to
6,530, and the build inherited it. **Every distance in the build is 0.029%
short.** Cosmetically nothing; but it is a known-wrong constant in the one
library everything else imports, and it should be corrected at source.

## 4. What the 1.38% mass difference actually moves

**Mostly nothing. Two things matter.**

| quantity | effect | verdict |
|---|---|---|
| **Relief ceiling** (∝ 1/g) | 25,128 → **25,475 ft**; illiriac 27,641 → **28,022 ft** | ✅ **rises.** Approved heights v14/v15 sit *further below* it. **No terrain re-run implied.** |
| Scale height (∝ 1/g) | 6.87 → **6.96 km** | negligible; touches refraction and so D05 at the 0.01° level |
| Surface pressure | 1.15 → **1.134 atm** *if column mass held* | **author call** — hold the pressure or hold the column mass |
| Equilibrium tide (∝ 1/M_p) | spring 1.84 → **1.865 m**, neap 1.48 → **1.500 m** | within the ±3% rounding tolerance (R23) |
| β, Hadley terminus | **unchanged** — both depend on rotation and radius, not mass | ✅ the one climate survivor is safe |
| **Lunar month and the calendar** | sidereal 22.852 → **23.007 Ed**; synodic 23.726 → **23.894 Ed**; **months/year 26.131 → 25.948** | ⚠ **this is the one that bites** |

**The calendar consequence, stated precisely.** An earlier draft of this
section said R51-2 locked "the calendar and the Köppen classification basis"
on 26.131 months. **That was wrong and is corrected here.** R51-2 fixed the
model and classification bases on the **620-Ed year** — sixteen 38.75-Ed
phases, and twenty 30-Earth-day Köppen windows plus a weighted 20-Ed
remainder. The year comes from **stellar** mass and is untouched by a change
to the planet's mass.

**So the Köppen basis and the 16-phase model axis are SAFE.** What moves is
the **lunar** count alone: **26.131 → 25.948 months per year**, a 0.7% shift
in a figure from R51-1's moon table. It still matters — the intercalation
dispute and almanac-priesthood story beat rest on the year and month not
dividing evenly, and they still do not — but it does not disturb the climate
work.

## 5. The temperature does NOT follow from canon's star — unresolved

This is the substantive finding, and **it cannot be closed without the star
and orbit tabs.**

The sheet gives **286 K = 13 °C** from **Bond albedo 0.31** and **greenhouse
1.15**. Working backwards, 286 / 1.15 → the sheet's equilibrium temperature
must be **248.70 K**, which needs **S = 1,257.5 W/m² = 0.924× Earth**.

But canon's star and orbit — **F3V, 2.310 L☉, a = 1.526 AU** — give
**S = 1,350.1 W/m²** and **T_eq = 253.2 K**. Carried through greenhouse 1.15,
that is **18.0 °C, not 13 °C.**

**To produce the sheet's 286 K, the star tab must carry either**
- **L ≈ 2.152 L☉** at a = 1.526 AU, **or**
- **a ≈ 1.581 AU** at L = 2.310 L☉.

Canon records a deliberate brightening of Anas to 2.310 L☉ and a deliberate
move to 1.526 AU (R51). **The likeliest reading is that the sheet's star tab
predates one or both.** But that is inference, not evidence — **the star and
orbit tabs are needed.**

### 5a. A definition mismatch, which is NOT a disagreement

Canon prints **"greenhouse 1.658"**; the sheet prints **"Greenhouse Effect
1.15"**. These are **the same kind of quantity expressed two ways**:

- canon's 1.658 is the **flux ratio** σT_s⁴/σT_e⁴
- the sheet's 1.15 is the **temperature ratio** T_s/T_e
- 1.658^0.25 = **1.1347**; 1.15⁴ = 1.749

So canon's greenhouse is **1.1347 in the sheet's units** — *weaker* than the
sheet's 1.15, not stronger. The two documents are not contradicting each
other about physics; they are using one word for two quantities. **This
should be disambiguated in canon regardless of which block wins**, because it
is exactly the sort of thing that later reads as an error.

## 6. An unflagged R51 consequence: insolation moved and canon did not follow

**Found while checking the above.** R51 moved the orbit **1.52 → 1.526 AU**.
Canon still prints **"insolation 1,361.2 W/m² = 1.000× Earth"** and
**"effective T −19.9 °C"** — both computed at **1.52**.

| | pre-R51 (1.52 AU) | **R51 current (1.526 AU)** | delta |
|---|---:|---:|---:|
| insolation | 1,360.8 W/m² (0.9998×) | **1,350.1 W/m² (0.9920×)** | **−0.78%** |
| T_eq at canon albedo | 253.19 K = −19.96 °C | **252.69 K = −20.46 °C** | **−0.50 K** |

Carried through canon's own greenhouse, the global mean **14.2 °C → ~13.63 °C**.

**§2c: this is positive drift — it moves TOWARD the 13.9 °C design goal, not
away — so it is reported, not flagged.** It also narrows the gap to the
sheet's 13 °C, which is suggestive but not conclusive.

**Kepler is confirmed independently:** a = 1.526 AU about a 1.233 M☉ star
gives **620.07 Ed** against canon's 620.0. The orbit change itself is sound.

## 7. F07 is worse than the audit recorded — and partly different in kind

`modeling/cearoi_model/scripts/ebm_v20.py:89-90` carries:

```
L_STAR, A_AU, M_STAR = 2.215, 1.52, 1.220
OBL, ECC = 21.0, 0.0167
ALB_CANON, T_CANON = 0.31506, 14.20
```

`fmin` at line 187 then tunes **two free parameters** — the ice-free albedo
and the OLR intercept **A** — to reproduce **both** targets.

**Two findings the audit did not separate:**

1. **The star and orbit constants are stale too, and for a different
   reason.** L 2.215 (canon 2.310), a 1.52 (canon 1.526), M★ 1.220 (canon
   1.233), obliquity 21° (canon 24°). These are **configuration**, not map —
   they did not go stale in the redraw, they went stale in a canon update.
   **Re-pointing the chain at the new map would not fix any of them.** This
   belongs in F08's input graph as a versioned schema check.
2. **The two calibration targets are not the same kind of thing.**
   **T_CANON = 14.20 °C is map-derived** and invalid under §3b — it is the old
   cascade's own output being fed back as its target. **ALB_CANON = 0.31506
   may be authored** — the sheet carries **0.31**, which would make 0.31506 a
   refinement of an author-set assumption rather than a map product. If so,
   fitting to it is a legitimate **declared scenario constraint** (F07's own
   permitted alternative), while fitting to 14.20 °C is not. **This needs the
   author's word.**

---

## 8. Questions

1. **Which block is authoritative** — the sheet's (M 3.261, ρ 4.000, g 1.198)
   or canon's (M 3.306, ρ 4.057, g 1.215)? The loser's derived figures get
   swept either way. **Note the calendar consequence in §4** before choosing.
2. **The star and orbit tabs are needed.** The planet tab's 286 K does not
   follow from canon's F3V / 2.310 L☉ / 1.526 AU, which give 18.0 °C.
3. **D3 / the radius** — confirm 10,512.07 km and correct
   `cearoi_metric_v1.py`'s 10,509.0 at source.
4. **Bond albedo 0.31** — authored input, or superseded by canon's 0.31506?
   This decides whether F07 removes the albedo target or declares it.
5. **Surface pressure** — hold 1.15 atm, or hold the atmospheric column mass
   and let pressure follow gravity?
6. **Is 13 °C a target?** Canon's design goal is ~13.9 °C. The sheet's 286 K
   is a zero-dimensional estimate with a prescribed greenhouse, not a model
   result — it is a **sanity anchor**, and should not become a fitting target
   the way 14.20 °C did.

---

# ADDENDUM — the star tab (supplied 2026-09-22), and a correction

## 9. CORRECTION to §7, made before it could mislead

§7 said `ebm_v20.py`'s star constants were "stale against canon." When the
star tab arrived carrying **L 2.215 / M 1.220 — exactly `ebm_v20.py`'s
values** — I said that reversed part of the F07 diagnosis. **That was
premature and is withdrawn.**

The analysis below shows the sheet's star tab is itself the **pre-brightening
snapshot**. So `ebm_v20.py` matches an old snapshot, and **canon has since
moved on from both.** The original F07 diagnosis stands unchanged: the star,
orbit and obliquity constants in the legacy chain are stale and must be
updated when the chain is re-pointed.

## 10. Canon's star is the SAME calculator model at a higher mass

| figure | sheet | canon |
|---|---:|---:|
| Class | F5.6V | F3V |
| Mass | 1.220 M☉ | **1.233** |
| Luminosity | 2.215 L☉ | **2.310** |
| Radius | 1.120 R☉ | **1.126** |
| Temperature | 6,658 K | **6,706** |
| Age | 3.200 Gyr | 2.700 |
| Max age | 5.507 Gyr | 5.9 naive / **7.4–7.7 adjusted** |
| Habitable zone | 1.419–2.044 AU | **1.450–2.088** |

**Three independent checks confirm these are one model at two masses:**

1. **Mass–luminosity.** ln(2.310/2.215)/ln(1.233/1.220) = **3.96** — the
   standard main-sequence **L ∝ M⁴**. Canon's star is not an anomaly; it is
   the same relation at a slightly greater mass.
2. **Effective temperature.** 5772·L^0.25/R^0.5 gives **6,706 K** for canon
   (prints 6,706) and 6,654 K for the sheet (prints 6,658). Both reproduce.
3. **Habitable zone.** Canon's 1.450–2.088 scaled by √(2.215/2.310) = 0.9792
   gives **1.420–2.045** — the sheet's 1.419–2.044 **exactly**. And the
   sheet's max age is **10 Gyr × M/L = 5.508**, against its printed 5.507.

**Conclusion: the sheet's star tab is the pre-brightening snapshot.** Canon
records the brightening as a deliberate design act — raising luminosity to
restore Earth-normal insolation for the reef band — and it is internally
consistent. **Canon's star is the later decision.**

## 11. The two authored overrides, re-confirmed by the author

> *"we had decided in an earlier step this is a fast spinning energetic star
> that came from exotic star formation. As such expected life span is longer
> due to mixing of the stars atmosphere with core at the high rotation which
> will sustain, leading to more energetic UVa/b as well which will help
> defend the illirium presence/creation on cearoi, combined with leftover
> exotic matters from the exotic star formation cradle of cearoi itself"*

This is **canon's existing star block, re-affirmed**, and it names exactly the
two places canon deliberately departs from the calculator:

- **Lifetime.** The sheet's 5.507 Gyr is the naive M/L value. Canon's
  **7.4–7.7 Gyr** adds rotational mixing (+20–25%) and metal-rich opacity
  (+5–10%). **The calculator cannot model this; the override is correct and
  the sheet should not be read as contradicting it.**
- **UV.** Canon's **2× UV-A, 2.3× UV-B**, supporting illirium. Checked across
  the 48 K temperature difference between the two star blocks: the UV-B
  spectral radiance per unit total flux differs by only **+2.14%**. **The UV
  claim is robust to the star choice** — it does not depend on resolving this.

Rotational mixing also *raises* luminosity for a given mass, so the narrative
is consistent with canon's brighter star rather than in tension with it.

## 12. The orbit tab is stale too — and this is the last open piece

Working back from the planet tab's own 286 K at greenhouse 1.15 and albedo
0.31: T_eq must be 248.70 K → S = 1,257.5 W/m² → at L 2.215 that is
**a ≈ 1.548 AU → a year of 637.1 Ed**.

**Canon explicitly retires that:** *"Stale, do not reuse: 616.5 Ed / 528.4 ld;
638.5 Ed / 547.3 ld."* So the sheet's orbit tab holds the **retired
pre-R51 configuration**, and the planet tab's 286 K is downstream of it.

**The 286 K / 13 °C is therefore an artifact of a stale star and a stale
orbit — not a design target.** It should not become a fitting target the way
14.20 °C did.

### The year does not discriminate; the climate does

| route | year | insolation | T_eq | ×1.15 GH |
|---|---:|---:|---:|---:|
| **(a) canon** M★ 1.233, a 1.526 | **620.07 Ed** ✅ | 1,350.1 W/m² (0.992×) | 253.15 K | +17.98 °C |
| (b) sheet star, a 1.520 | 619.69 Ed ✅ | 1,304.8 W/m² (0.959×) | 251.00 K | +15.50 °C |

**Both reproduce R51's locked 620-day year**, so the calendar cannot
distinguish them. They differ by **−3.35% insolation and −2.15 K** at
equilibrium — which is a real climate difference and matters to the arid
question (ADQ-33).

## 13. The rule being applied, stated so it is not arbitrary

The sheet wins the **planet** block; canon wins the **star**. That is
consistent, not selective: **take the later deliberate decision, identified by
whether a recorded reason exists for the change.**

- **Planet:** no ruling records a reason for density 4.000 → 4.057. The
  sheet's round 4.000 reads as the intended value. **Sheet wins.**
- **Star:** canon records the brightening with a stated purpose (Earth-normal
  insolation for the reef band) and the author has re-affirmed the
  exotic-formation overrides. **Canon wins.**

**Consequent action:** the spreadsheet is currently in a **mixed state**. To
make it the source of record again it should be **regenerated with stellar
mass 1.233 M☉ and planet density 4.000 g/cm³**, after which every tab agrees
with canon and the 286 K figure will correct itself.
