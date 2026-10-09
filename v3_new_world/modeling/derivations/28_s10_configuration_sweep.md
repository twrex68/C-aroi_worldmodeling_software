# Derivation 28 — S10 step 0: the configuration sweep

**2026-09-22. Rulings R52, R53, R54. Debt closed: D03(partial), D05, D12(partial), D3.**

This records the S10 step-0 work: re-deriving what the R51 obliquity change
left flagged, adopting the worldbuilding calculator as source of record for the
planetary block, retiring the stellar brightening, and re-measuring canon's
hypsometry. No terrain was regenerated and the R47 ocean-solve hold was not
touched.

---

## 28.1 — D05: the polar bands at 24°

**Script:** `c1_polar_bands_v1.py` → `rf1/polar_bands_20260922_v1/`

The sun's centre sits `h0 = −(refraction 54.5′ + semidiameter 11.8′) = −1.106°`
below the geometric horizon at apparent rise/set. From the culmination
altitudes:

- midnight sun ⇔ `a_min ≥ h0` at summer solstice ⇒ **φ ≥ 90 + h0 − ε**
- polar night ⇔ `a_max ≤ h0` at winter solstice ⇒ **φ ≥ 90 − h0 − ε**

| | 21° (superseded) | **24° (R51)** |
|---|---:|---:|
| midnight sun starts | 67.894° | **64.894°** |
| polar night starts | 70.106° | **67.106°** |
| ring width | 2.212° | **2.212°** |

**Validation:** the formula reproduces canon's printed 67.9 / 70.1 exactly at
21°. Both bands move equatorward by exactly Δε; the ring width is set by
refraction alone and does not move.

**Land affected** (`world_stitch_20260921_v1`): midnight sun 5.52% → 7.64% of
land (+38.6%); polar night 4.37% → 5.96% (+36.5%). Overwhelmingly northern —
the new northern ring is ~7× the southern. Durations integrated on the real
orbit (e = 0.0167, perihelion 337.5°): at the north pole 321.9 Ed of midnight
sun and 298.1 of polar night, summing to the full year as they must; the south
gets 316.9 / 303.1, the perihelion asymmetry doing exactly what it was placed
to do.

⚠ **Percentages only.** Absolute areas await the D03 mask adapter; southern
figures are a floor pending D04's polar adapter.

## 28.2 — R53/R54: the calculator adopted, the brightening retired

The author supplied the calculator's four tabs. Findings, all verified:

- **The tool does not enforce rocky consistency** — it computes radius from
  mass and a *freely set* density. This is how the ADQ-39 block arose with
  nobody making an error, and it confirms the R52-1 licence framing at source.
- **Planet block adopted** (R53-1): M 3.261 M⊕, ρ 4.000, g 1.198, v_esc 15.73.
  The relief ceiling **rises** to 25,475 / 28,022 ft, so approved heights sit
  further below it — **no terrain re-run**. Only the lunar count moved
  (26.131 → 25.948 months/yr); the 620-Ed year is stellar-derived, so R51-2's
  Köppen and 16-phase bases are untouched.
- **Star: the brightening RETIRED** (R54-1). Three checks showed canon's F3V
  and the sheet's F5.6V are one model at two masses — L∝M^3.96, Teff
  reproducing from L and R, and the habitable zone scaling as √L to the sheet's
  printed values exactly. The reef case that motivated the brightening was
  re-run (28.3) and does not require it.
- **Eccentricity: canon STANDS at 0.0167** (R53-9). The sheet's 0.0067 is
  pre-rev-5; canon's season lengths reproduce only at 0.0167 (spread 8.6 Ed vs
  3.5).
- **CO₂ 965 → 565 ppm and greenhouse → 1.15× Earth's** (R53-8). Canon carried
  more CO₂ but no more greenhouse — incoherent; the sheet is coherent on both.
  The two documents were also using *one word for two quantities*: canon's
  1.658 is a **flux ratio**, the calculator's 1.15 a **multiple of Earth's**.
- **Surface pressure: 1.15 atm is an INPUT** (R53-11) — its printed density
  1.420 kg/m³ closes at 28.983 g/mol and 286 K. Hold the pressure; the column
  mass adjusts.

## 28.3 — R54-2: the reef case, re-run

**Script:** `c1_star_reef_test_v1.py` → `rf1/star_reef_test_20260922_v1/`

A North-type annual-mean diffusive EBM, `B·T − d/dx[D(1−x²)dT/dx] = Q(x) − A`.
**A sets the mean, D sets the gradient** — so the mean and gradient targets are
tuned by different parameters and are not in competition.

**Validated four ways:** insolation P2 coefficient −0.4767 vs literature
−0.477; the analytic `T₂ = Q₂/(B+6D)` reproduced by the numeric solve; Earth
calibration at D = 0.454 giving 15.71 / 27.03 / 1.01 / 26.02 against real
Earth's ~15 / ~26 / ~0 / ~26; and **reproducing the documented F7.4V failure**,
which is what licenses its verdict on the new star.

All three stars tuned to the same 13.9 °C mean:

| star | A | vs Earth | equator | drop | max SST | reef |
|---|---:|---:|---:|---:|---:|---|
| OLD F7.4V 0.754× | 147.97 | −55.33 | 22.28 | 19.25 | 26.04 | **FAILS** |
| **SHEET F5.6V 0.958×** | **195.88** | **−7.42** | **24.55** | **24.46** | **28.31** | **supported** |
| canon F3V 0.992× | 203.84 | +0.54 | 24.93 | 25.33 | 28.69 | supported |

**A METHOD BUG WORTH RECORDING.** The first build used a grid uniform in
*latitude* with a constant `dx`. Since x = sin(lat) is strongly non-uniform,
polar diffusion ran ~3000× too strong and returned a nearly isothermal Earth at
1.84 °C with a 0.09 °C gradient. **The model still converged** — it just gave a
flat planet. The grid must be uniform in x. Recorded in the script header
because the failure is silent.

**Greenhouse achievability** (R54-3): A ≈ 196 needs −7.4 W/m² against Earth,
and CO₂ at 565 ppm supplies only ~2.3, with pressure broadening at 1.15 atm
plausibly adding 0.8–2.2 — **a 3–4 W/m² shortfall at albedo 0.31.** It is
resolved by the albedo: at **0.2872** the star needs exactly Earth's
greenhouse, a reduction of only 0.023, and the new map independently predicts
a fall (Polnaria at 4.33 M sq mi against 14.4 removes most of the southern
ice). **A is therefore NOT fixed** — R53-4 has the cascade computing its own
albedo and reporting both. Fixing A in advance would repeat F07.

## 28.4 — D3: the radius, closed

`cearoi_metric_v1.py` carried `RADIUS_KM = 10509.0` from
`CEAROI_V3_CONSTANTS.md`'s "6,530 mi". The radius of record is
**1.650 R⊕ = 10,512.07 km = 6,531.9 mi** — the constants document rounded down
and the build inherited it. **Every distance was 0.029% short.**

Confirmed twice independently: canon's derived geometry (41,041 mi, 536.2 M sq
mi, 114.003 mi/°) reproduces at 10,512.07; and the calculator's horizon
distance √(2Rh) at 1.83 m gives 6.2028 km against its printed 6.203.

**Corrected at source.** All nine `test_cearoi_metric_v1.py` fixtures green,
including the byte-level polar-fill anchor: 151.5433 m (stored, at the old
radius) → **151.5563 m**, a delta of +0.013 m inside its 0.05 m tolerance. The
anchor reproduces 151.5433 *exactly* when the old radius is forced back, so it
is deliberately left unrestated.

## 28.5 — R52-4: hypsometry re-derived

**Script:** `c1_hypsometry_v1.py` → `rf1/hypsometry_20260922_v1/`
**PROVISIONAL** — the author's rider requires revisiting after the climate pass.

| figure | canon | **new** | delta |
|---|---:|---:|---:|
| land mean | 1,849 ft | **1,935 ft** | +86 |
| land median | 1,054 ft | **843 ft** | −211 |
| below 500 ft | 33.2% | **25.67%** | −7.5 |
| above 10,000 ft | 1.21% | **5.08%** | +3.87 |
| max elevation | 22,540 ft* | **26,809 ft** | (*superseded g9) |

**Higher mean, lower median, much fatter high tail — the distribution is more
bimodal: more low plain AND more high mountain.**

The tail was checked before being reported, because a non-decaying tail is the
signature of a bug: 4.27% of land cells lie above 3,048 m unweighted and 5.08%
area-weighted, the difference being that high ground sits at lower latitudes
(mean |φ| 37.2° vs 45.4°) where cells are larger. **The measurement is
correct.** Coarse 65-km cells flatten peaks, so the native tail is *heavier*
still — these are floors.

**§2b/§2c read — this is NOT negative drift:**

| band | Cëaroi | Earth |
|---|---:|---:|
| above 1,500 m | 9.38% | ~11% |
| above 2,500 m | 6.23% | ~6% |
| above 3,048 m | 5.08% | ~4.9% |
| above 4,000 m | 3.45% | ~1.5% |
| above 6,096 m | 0.28% | ~0.03% |

**Land in the habitable band (≤1,500 m) is 90.62% against Earth's ~89%** —
Earth-normal or slightly better. The fat tail sits **above 4,000 m**, terrain
uninhabitable at any of these figures. An initial framing of this as a §2c
flag was withdrawn on the numbers.

**Held, not measured:** the ice cap (climate-dependent, R52-4 rider); lakes
(needs the lake registry); mountain belts, dissected upland, passes and valleys
(district classes at native resolution, not measurable from a 65-km stitch —
per R44-0b their absolute areas stand and only their shares move, so the shares
were rescaled arithmetically).

---

## Debt status after derivation 28

| id | state |
|---|---|
| **D05** | **CLOSED** |
| **D3** | **CLOSED** |
| **D12** | partial — `CEAROI_PLANETARY_REFERENCE.md` still to sweep |
| **D03** | unchanged — the mask adapter is still needed; this work documents its effect |
| **D04** | unchanged — southern band figures are floors until the polar adapter lands |
| **F15** | partial — manifest pointers updated, full reconciliation outstanding |
| F03/F10 (bed v6) | untouched — next |
