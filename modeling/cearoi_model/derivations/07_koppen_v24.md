# L7 Köppen — v24

**Script**: `scripts/l7_koppen_v23.py` (run with `TAG=v24`) · **Benchmark**: `scripts/check_land_amplitude.py`
**Output**: `data/l7_koppen_v24.npz` · **Figure**: `figures/fig_l7_v24.png`
**Supersedes**: `derivations/07_koppen_thresholds.md` (v12)

---

## 1. Thresholds unchanged, for v12's reason

Köppen's numbers are calibrated against **vegetation**, not against a planet. Cëaroi's biosphere
is a canon Earth-analog, so the temperature at which tropical forest gives way to temperate
forest is a fact about plants. The candidate Cëaroi corrections — longer day, denser air, higher
gravity — are all second-order and less certain than the thresholds themselves.

## 2. Two basis corrections. Both change the answer; neither is a preference.

### 2.1 Aridity is a rate, so both sides must be per unit time

`P_ann < 20·T + 280` is an empirical PET proxy calibrated on Earth's 365-day year. Cëaroi's year
is 620 Earth days, so comparing a **Cëaroi-year** precipitation total against an **Earth-year**
PET threshold makes the planet look **1.72× wetter than it is**. v12 did exactly that. The
comparison now uses `P_earth_year` (mm per 360 Earth days) against the unmodified Earth
threshold — equivalently, scaling the threshold by 1.72. This **increases** arid land, and the
old figure was wrong in the direction of a friendlier world.

### 2.2 A month is 30 Earth days, so the year has 20.67 of them

Every count-of-months criterion is really a **duration**: "at least four months above 10 °C" is a
120-day growing season, which is what a plant experiences. v12 counted twelfths of a Cëaroi year,
so its "four months" was **207 days** — nearly twice what Köppen meant. Counts here are absolute
30-day months.

Monthly values (the 40 mm dry-month test, the 3× and 10× seasonal ratios) are per 30 days and
compare directly with Earth's. The annual value is the Earth-equivalent, because the annual tests
are PET tests. **Annual is therefore not the sum of the monthly values**; both bases are named in
every output.

## 3. Two defects found while checking the result — and the Earth benchmark that caught them

The first L7 run returned **E = 0.2%** of land and **D = 22.8%**. Polar land was reaching a
**+23.4 °C** warmest month, so almost nothing qualified as tundra. Rather than adjust anything,
the standing convention applied: benchmark against Earth first.

### 3.1 The land heat capacity failed Earth by 3×

`check_land_amplitude.py` runs the same seasonal land solve on **Earth's** parameters:

| C_land | 25–40° | 40–55° | 55–70° | 70–90° | Arctic warmest month |
|---|---|---|---|---|---|
| 2.0e7 (as used) | 38.7 | 52.6 | 63.8 | **71.6** | **+33.9 °C** |
| **6.0e7 (adopted)** | 16.3 | 22.2 | 27.0 | **30.5** | +11.1 °C |
| Earth observed | 18–22 | 25–30 | 30–35 | 30–35 | **+5 °C** |

At 2.0e7 the model gives *Earth* a 71.6 °C polar range. It failed the planet we can check. At
6.0e7 Earth comes back inside the spread of real continental interiors.

**Residual known bias**: the benchmark still gives Earth's Arctic a +11 °C summer against +5,
because a bare slab has no way to spend energy melting a snowpack. **E remains
under-represented**, and that is the largest single limitation in this layer.

### 3.2 Elevation was not in the temperature field at all

The local equilibrium over land was the zonal land profile with no height correction, so a
4,000 m plateau was as warm as the coast beside it and **no alpine climate could exist anywhere**
— on a planet where **24% of land sits above 1500 m**. A standard 6.5 °C/km environmental lapse
rate is now applied to the land side of the local equilibrium in `ebm_2d`, L6 and L7. Rows are
still pinned to the EBM's zonal mean, so highlands are cold *relative to* the lowlands they share
a latitude with and the energy balance is untouched.

Fixing these two moved **E from 0.2% to 11.2%** against canon's 10.8 — a number that was not
aimed at and landed within 0.4 points.

## 4. Where it lands

Area-weighted over land. Canon is shown as a **comparison, not a target**.

| class | v24 | canon | Δ | v12 (uncorrected bases) |
|---|---|---|---|---|
| A tropical | 17.4 | 24.4 | −7.0 | 28.0 |
| B arid | 43.1 | 41.8 | +1.3 | 39.4 |
| C temperate | 20.8 | 17.4 | +3.4 | 16.7 |
| D continental | 7.6 | 5.6 | +2.0 | 5.1 |
| E polar | 11.2 | 10.8 | +0.4 | 10.7 |

By the groupings that matter to the setting:

| grouping | v24 | Earth |
|---|---|---|
| true desert (BW) | **28.4%** | ~14% |
| steppe (BS) | 14.7% | ~14% |
| tropical (A) | 17.4% | ~19% |
| subtropical (Cfa/Cwa/Csa) | 14.4% | ~7% |
| oceanic (Cfb/Cfc/Cwb/Csb) | 6.3% | ~6% |
| continental (D) | 7.6% | ~21% |
| tundra/ice (E) | 11.2% | ~11% |

Largest classes: BWk 18.5, Aw 15.8, Csa 14.2, BWh 9.9, ET 8.7, BSh 8.4, BSk 6.3, Dfb 5.0,
Cfb 3.1, Csb 3.1, EF 2.5.

## 5. The structural absence — CLOSED in v26, see §8

**Csa (Mediterranean) is 14.2% where Earth's is 1–2%. Cfa (humid subtropical) is 0.3% where
Earth's is 4–5%.** Every subtropical margin on Cëaroi is summer-dry, and no China, south-east
US, or southern Brazil analog exists anywhere on the planet.

The cause is in L6, and it is v12's known limitation #2 carried forward: there is no convective
or monsoon closure. Summer land heating that draws moist maritime air inland is not represented,
so subtropical summers are dry by construction. This is the single largest missing mechanism in
the climate chain, and it is also the one that most affects the desert/subtropical balance.

## 6. Known limitations

1. **No monsoon** (§5) — the largest gap.
2. **E under-represented** — no snowmelt limiting on land (§3.1); Earth's Arctic summer comes out
   +6 °C too warm in the benchmark.
3. **No vegetation feedback** — Köppen classifies a snapshot climate, not a biome-climate equilibrium.
4. **Discrete boundaries, single-cell speckle** — real biomes have a minimum patch size.
5. **PET proxy is temperature-only.**
6. Everything inherited from the frozen chain, including the **±1.5 °C** northern coastal band.

## 7. Habitability bias, logged

None added at L7. The bias in the chain reaching this layer is L6's mid-latitude storm-track peak
(1500 mm/yr against Earth's ~1000), acting on the 9.5% of land between 40–55°.


---

## 8. After the monsoon (v26) — the adopted build

Three variants were run and are preserved in `reports/monsoon_variant_comparison.json`.

| | v24 none | v25 symmetric | **v26 asymmetric** |
|---|---|---|---|
| A | 17.4 | 13.7 | **16.8** |
| B | 43.1 | 51.9 | **45.3** |
| C | 20.8 | 15.9 | **19.1** |
| D | 7.6 | 7.1 | **7.6** |
| E | 11.2 | 11.4 | **11.2** |

The classes the monsoon was built to create, and the ones it was at risk of destroying:

| class | v24 | v25 | **v26** | note |
|---|---|---|---|---|
| Cfa humid subtropical | 0.26 | 0.84 | **2.78** | Earth ~4–5%; was effectively absent |
| Csa Mediterranean | 14.17 | 6.33 | **9.63** | Earth 1–2%; was absurdly large |
| Cfb oceanic | 3.13 | 0.22 | **4.73** | symmetric monsoon destroyed it |
| Dfb / Dwb continental | 4.99 / 0.00 | 0.15 / 4.85 | **3.95 / 1.33** | |
| BW true desert | 28.35 | 31.0 | **28.88** | |

**v26 is adopted.** It raises humid subtropical tenfold, cuts Mediterranean toward realism,
raises oceanic, and adds the continental monsoon classes, for **+0.5 points of true desert** and
+1.7 of steppe. The symmetric variant bought the monsoon classes by wrecking the oceanic and
continental ones, which is the wrong trade on any reading.

**Where the desert actually is — a hypothesis tested and rejected.** True desert at 28.9% is
double Earth's ~14%, and BWk (cold desert) alone is 18.8%. I suspected polar land was
misclassifying as cold desert because the Arctic summer bias (§3.1) keeps it above the E
threshold. **It is not:** polar land (>60°) classifies **78.3% ET/EF and 0.3% BWk**, with a
warmest month averaging +5.6 °C. BWk sits at **25–40°** (14.1 of its 18.8 points) — genuine
subtropical continental interior, on a planet carrying **27% of its land in that belt** against
Earth's 21%. The desert is geography, not a classification artifact.
