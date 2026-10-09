# S11 wind-model repair dossier (2026-09-24; R82-5 "repair first, then carve")

**Authority:** R82-5. The author: *"repair first then carve. make sure their are not other atmosphereic misses, eg
missing interactions of air over dry land, wet/vegetated land, over interior lakes, over seas, over coasts, over
large mountain ranges, the thermal mixing, etc. do not over engineer, but include aspects needed for a proper wind
model that supports the later models that use it."*

**State.** Winds **v10** is built, proven and run as an EXPERIMENT candidate (`l5_winds_20260924_v10_p3c`). Nothing
downstream has been re-run; the pass-3 chain is the pre-flight in §6 and waits for the go. Production is still R71-2 /
freeze v16 (winds v6, which carries the same two defects as v7).

**Generations (all tracked, PROVENANCE.json each):** v8 `null_p2c` (= v7 bit-exact), `p3a`; v9 `null7_p2c`, `null8_p3a`
(= v8 bit-exact), `p3b`, `p3b_surf`; v10 `null7_p2c` (= v7), `null8_p3a` (= v8 on every v8 key), **`p3c` (the candidate)**.
Scripts: `c1_l5_winds_v8/v9/v10.py` (+ patchers `_s11_patchers/make_winds_v9.py`, `make_winds_v10.py`),
`test_c1_l5_winds_v8/v9/v10.py` (5 synthetic proofs, all green), `c1_l5_winds_v8_null_check_v1.py`,
`c1_l5_winds_null_check_v2.py`, `c1_l5_winds_plate_v1/v2.py`. Plates: `Review/overlays and ai output/S11_winds_v8/`.

---

## 1. The audit against the author's list: what v7 had, what v10 does

| interaction | v7 (and adopted v6) | v10 | basis |
|---|---|---|---|
| land–sea seasonal thermal contrast | **absent** (G01, verified at source: the land weight was overwritten by an ocean mask, both land terms identically zero) | present: the anomaly of the chain's own 2-D, 16-phase air temperature (air2d) from its zonal mean, so land/sea, the correct lags and the snow season come from the solved field, not a parametric shadow | R81 lever C air2d; legacy `l5_winds_v20` convention |
| dry land vs wet/vegetated land | absent | land anomaly × (1 − 0.30·β), β = AET/PET per phase from L8 stage A (the same β L6 uses); wet land's summer warm anomaly damped by evaporative cooling. **Declared** (Bowen-ratio reasoning); sensitivity 0 / 0.5 in the report | `WET.kappa_wet` |
| interior lakes | absent | land anomaly × (1 − 0.5·f_lake): a deep lake damps the seasonal air range over it to about half the land's. **Declared** (Great Lakes moderation). Applied before the smoothing (v9 applied it after and printed a pressure step on every lake shore) | physics mask f_lake |
| seas | ocean anomaly zeroed; only the R70-12 subtropical highs | the coupled SST anomaly enters the pressure (a warm boundary current is a real driver); the subtropical highs unchanged | legacy v20 |
| coasts | parametric tanh(d_coast/900 km) | air2d's Earth-calibrated maritime transition (900 km) + the pressure response smoothed at the **deformation radius (500 km, declared)**; sea/land boundary-layer parameters blended by the cell's ocean fraction | L_R = NH/f |
| large ranges, thermal | a permanent orographic high (−6.5 K/km on the surface temperature, ~33 hPa on the plateaus) | the **sea-level-reduced** anomaly: a heated plateau is a summer low and a winter high (the Tibet pattern). The surface-frame alternative was run (`p3b_surf`): 25% less summer upslope flow, cold highs 6.5 vs 4 hPa; sealevel kept as the record (declared) | air2d `lapse_land` |
| large ranges, mechanical | none (a caveat in v3–v7) | **Froude blocking + deflection** on the 100-km terrain (the same smoothing L6 uses): the uphill component blocked by 1 − U/(N·Δh) and turned along the barrier, left of the flow in the north, right in the south (barrier jets); N = 0.011 s⁻¹ (Earth × √g). 83% of cells above 1,500 m block more than half the incident flow (Fr ≈ 0.1–0.3 for 3–6 km ranges, as on Earth) | Sheppard 1956; Smith 1989 |
| thermal mixing / the boundary layer | one turning angle 22°, one friction fraction 0.60, **the same clockwise rotation in both hemispheres (G02: up-gradient in the north)**, an f floor at 5° | the **linear drag–Coriolis balance** r u − f v = −P_x/ρ, r v + f u = −P_y/ρ: turns toward low pressure in both hemispheres by atan(r/\|f\|), pure down-gradient at the equator (no floor); sea 15° / 0.70 of geostrophic, land 35° / 0.45 | Wallace & Hobbs 2006 §7.2; Stull 1988 |
| the perturbation cap | 6 m/s, binding on 16% of cells per phase | 10 m/s, binding 1.6% per phase, 4.8% of cells in any phase, **all on the flanks of the subtropical highs at 15–35°, none from the thermal field** (§4) | reported, not tuned |
| outputs for L9 / the synoptic sheet | none | `p_thermal_phases`, `p_anom_phases`, `blocked_frac_annual_max`, `turn_angle_deg`, and `u_free/v_free_phases` (§3) | |
| grid conventions | — | cell centres on both grids (audit OA-11; L6 and the thermal core still use an edge convention for their source longitude, half a cell) | fixture t05 |

**Declined, recorded as debt (not over-engineering):** a gustiness term in the stress (the legacy W_GUST 5 m/s) would
raise the ocean stress 10–20% and reopen the L4 transport calibration; a latitude-dependent deformation radius; a
solved (rather than diagnosed) 2-D pressure field.

## 2. The ladder (v10 p3c; every rung adds one change; V0 = v7 bit-for-bit)

| rung | \|τx\| | \|τy\| land | \|τy\| ocean | seasonal reversal | cap binding | \|p_th\| max hPa | interior 45–65° swing hPa | subtropical heat low p10 hPa | uplift (surface) mtn | uplift (free) mtn |
|---|---|---|---|---|---|---|---|---|---|---|
| V0 legacy | 0.0789 | 0.0087 | 0.0097 | 0.244 | 16.0% | 29.2 | **0.0** | +0.4 | 194 | 194 |
| V1 G01 fixed | 0.0785 | 0.0092 | 0.0095 | 0.254 | 18.2% | 32.8 | 9.0 | −5.3 | 194 | 194 |
| V2 balance (G02) | 0.0734 | 0.0092 | 0.0095 | 0.257 | 15.3% | 32.8 | 9.0 | −5.3 | 127 | 127 |
| V3 sea/land BL | 0.0783 | 0.0084 | 0.0106 | 0.262 | 15.2% | 32.8 | 9.0 | −5.3 | 106 | 106 |
| V4 air2d thermal + L_R | 0.0782 | 0.0048 | 0.0136 | 0.266 | 1.7% | 8.4 | 7.9 | −3.9 | 184 | 184 |
| V5 wet + lake | 0.0782 | 0.0047 | 0.0135 | 0.269 | 1.6% | 7.1 | 6.0 | −3.6 | 184 | 184 |
| **V6 blocking = record** | 0.0776 | 0.0048 | 0.0135 | 0.271 | 1.6% | 7.1 | 6.0 | −3.6 | **68** | **184** |

Readings:
- **v7's "monsoon signal" was largely artefact.** Its land meridional stress came from permanent 30-hPa plateau
  highs (a lapse term on the surface temperature) driven the wrong way by the up-gradient turning. V2 alone removes a
  third of the mountain upslope flow; the air2d field removes the permanent highs. The repaired land stress is 45%
  smaller than v7's and now reverses with the season.
- **The seasonal coastal monsoon signal is stronger:** the range over phases of the meridional wind on tropical
  coastal land is 3.2 m/s mean / 7.5 p90 (v7: 2.1 / 4.6).
- κ_wet sensitivity (0 / 0.3 / 0.5): interior swing 7.4 / 6.0 / 5.3 hPa; heat low −3.9 / −3.6 / −3.4.

## 3. The rule L6 must follow (binding for the chain)

Orographic rain comes from the air that flows **over** the crest, above the dividing streamline; the blocked
surface layer goes around. So v10 writes two winds: `u_phases/v_phases` (the blocked surface wind, for L4 stress
and surface weather) and `u_free_phases/v_free_phases` (before blocking, for L6's uplift term u·∇h). L6 v11
(`_s11_patchers/make_l6_v11.py`, not yet built or run) reads the free wind for uplift and keeps the surface wind for
moisture transport (rain shadows by deflection). Measured on the uplift proxy: **free wind ≈ v7 (mountain −5%,
upland +4%, lowland +9%)**; the blocked wind would have cut mountain uplift 65%, a negative §2c drift that the rule
avoids. Nothing else in L6 changes; v11 on the p2c winds reproduces v10 exactly (its null).

## 4. Against the Earth anchors (reported, not tuned)

| quantity | v10 p3c | Earth | note |
|---|---|---|---|
| subtropical summer heat low, land p10 | −3.6 hPa | Saharan / Arabian −5 to −10 vs surroundings | ~½ of Earth |
| continental winter high, 35–55° land p90 | +4 hPa | Siberian +20 anomaly; N-American +8–10 | ~⅓–¼ of Earth |
| interior seasonal swing 45–65° | 6 hPa | ~30 (Siberian high → summer low) | ~⅕ |
| monsoon surface inflow | cap 10 m/s binds on 0% of the thermal field | 5–10 m/s (Somali jet excepted) | in range |
| cross-isobar angle | 15° sea / 35° land at 45°, larger toward the equator | 10–20° / 25–45° | by construction |
| blocked fraction on 3–6 km ranges | 0.7–0.9 | Fr 0.1–0.3 for the Alps/Himalaya | by construction |

**The thermal coefficient is the open number.** The legacy 55 Pa/K was never anchored. The two Earth anchors imply
~100–130 Pa/K for a *surface-air* anomaly (Siberia: +20 hPa for about −15 K; Sahara: −8 hPa for about +8 K), and a
hydrostatic 2-km cold layer gives ~125 Pa/K. That is **ADQ-67** (a constant change: the master prompt's
empirical-sweep clause applies, so the range and criterion are proposed and the sweep waits).

**The cap now binds only on the R70-12 subtropical highs' flanks** (21% of ocean cells and 12% of land cells at
15–35° in some phase). On Earth the eastern-boundary coastal jets do reach 10–15 m/s in summer, so this may be right;
it is reported as **ADQ-69**, not changed.

## 5. The L8-side repairs, scoped at source (the other half of "repair first")

| audit item | where | repair | version |
|---|---|---|---|
| G03 PET pressure | `cearoi_hydro_v3.py` l.57 `P0_KPA = 101.3`, used at l.128 in the psychrometric term | `P0_KPA = 101.325 × 1.15 = 116.52` (R53-11) as a named planetary parameter | hydro v4; water-balance driver v4; route driver v17 imports v4 |
| G04 terminal-lake budget | route driver v16, the wet-depression inflow / dry-floor / area solve (the audit's TH-02 counterexample: 9 vs 4.545 units) | a consistent wet/dry budget: rain on the retained wet area once, runoff from the dry floor, area solved against E − P on the wet area only | route driver v17 (+ router v4 if the solve lives there) |
| G06 ET lake 2 source | `AUTHOR_SUSTAINED` only relabels the deficit (l.194, 791) | insert the declared spring/aquifer inflow as a numeric source at the lake node (annual deficit + a declared 10% surplus so the lake spills fresh), constant over phases | route driver v17 |
| G05 residual-as-evaporation | mass line l.688 | keep, plus an independent per-lake ledger (inflow, rain, E, spill, source) printed per basin | route driver v17 |

Each gets a null regression (the new option off = the old generation bit-exact) before the chain uses it.

## 6. Pre-flight for pass 3 (waits for the go; master prompt §1)

**Scope.** (0) L8 repairs above (build + nulls, ~1–2 h); (1) the L4 loop on winds v10: ocean v7 → thermal core v3 →
coupling v3 (R71-2 constants) → air2d v5 (seasonal snow) → winds v10 again; compare the lags and the RMS change of the
thermal anomaly between loops; a third loop only if it moved; (2) L6 v11 (its null on the p2c winds first) → L7 v3 →
stage A v4 → L8 v17 on all eleven sheets; (3) the pass-2 comparison script on the result (deficit lakes, Köppen,
runoff, largest rivers, the wet 55–70° band), the habitability read, plates. **Cost:** each L4 loop 30–45 min; L6
~15 min; L8 ~1 h for eleven sheets; about 3–4 h wall, sequential tracked runs, plus retries on this host. Nothing is
adopted: everything runs under `_exp_p3_*` freezes; adoption as freeze v17 is the author's sign-off at the end.

**Assumptions, stated:** dP/dT stays 55 until ADQ-67 is answered (the sweep can run inside step 1 if answered
first); the subtropical highs stay as R70-12 (ADQ-69); the sealevel plateau frame stays (declared).

## 7. Questions (queued as ADQ-67…69)

- **ADQ-67** the thermal pressure coefficient: keep 55 / Earth-anchored ~110 uniform / asymmetric 55 warm–120 cold.
- **ADQ-68** go for pass 3 as pre-flighted (recommended), or sweep ADQ-67 first, or hold.
- **ADQ-69** the subtropical-high cap: keep and report (recommended), raise the cap, or revisit the R70-12 amplitude.
