# Cëaroi — prior-work survey (2026-09-22)

**Integrator-maintained. Status: REPORTED, awaiting the author's direction.**

Produced under the new **master prompt §3a** (search for prior work before
building; analyse, report, wait). It exists because this session rebuilt L4
currents and L5 winds from scratch without checking, and a mature solved
cascade was sitting in the repository the whole time.

Reporting format is §3a's: **what it is · when it is from · what it would be
used for · whether it conflicts, and how.**

---

## 1. The big find — `modeling/cearoi_model/`

### What it is

A complete, heavily iterated physical cascade: **165 scripts, 75 data
arrays, 60+ JSON reports, and a `VERSION_LOG.md` that records every version,
what changed, why, and what it cost.**

| layer | scripts | what they do |
|---|---|---|
| L3 | `l3_elevation_v13`, `l3_bathymetry_v13`, `build_bathy_v14_full`, `build_bathy_v15` | elevation + bathymetry on the g9 grid |
| L4 ocean | `l4_ocean_v13 → v20_islands` | **barotropic Stommel + Godfrey island rule**, direct sparse LU, 86 island constants |
| L4 thermo | `l4_thermocline_v13 → v20` | 1.5-layer reduced-gravity thermocline |
| L4 transport | `l4_advect_relax_v18 → v20` | steady advection-relaxation for the advective heat anomaly |
| SST | `sst_overturning_v13 → v20`, `sea_temperature_v20`, `q_ocean_v20` | SST with overturning + advective terms, held to a PW transport budget |
| EBM | `ebm_v13 → v20`, `ebm_2d_v19/v20` | 1-D and 2-D energy balance |
| L5 | `l5_winds_v13 → v20` | wind belts and stress |
| L6/L7 | `l6_precip`, `l6_precip_v23`, `l7_koppen` | precipitation, monsoon closure, Köppen |
| diagnostics | `diag_advection_v17`, `diag_velocity_v17`, `diag_maris_v19`, `investigate_subpolar_gyre`, `interrogate_pw_ceiling` | the audit tools that caught the defects |

The reasoning quality is high. Headers state what a version does *not* fix;
`VERSION_LOG` records errors found by diagnostics and the physics behind each
correction (e.g. v26's monsoon asymmetry, v19's double-counted zonal mean).

### When it is from

**2026-09-13 to 2026-09-15** — versions v13 through v26, plus a v24 re-run
chain with hashed provenance (`chain_v24_PROVENANCE.json`).

That date matters: it is **before the map redraw**. The new extraction chain
starts 2026-09-17 (`_world_land_red8.npy`) and 2026-09-18
(`refit_drymatched_20260918`).

### What it would be used for

**Adopt the method and the constants; do NOT adopt the results.** Concretely:

1. **`l4_ocean_v20_islands.py` — re-point, don't rewrite.** It is the same
   Stommel + island-rule method this session rebuilt, but with two things
   this session's version lacked and needs:
   - **depth-dependent friction** `r = R_B/H_m + R_EDDY + R_CHAN·w_fd`,
     with `R_B = 4.3e-3`, `R_EDDY = 2.0e-7`, `R_CHAN = 0.0`;
   - a **656×1312 solve grid** (~47 km cells) on which that friction gives a
     Stommel layer of ~151 km = **3.2 cells, resolved**.
   Changes required: point it at bed v5 and the 481×1024 world frame, and
   re-derive `H_m` from the new bathymetry.
2. **The SST/thermocline/overturning chain** (`l4_thermocline_v20`,
   `sst_overturning_v20`, `sea_temperature_v20`, `q_ocean_v20`,
   `ebm_2d_v20`) — the layer the author asked for as "heat budget
   transport". Re-point at the new geography.
3. **Constants worth mining regardless**: `h₀ = 318 m` derived (Earth
   benchmark 357 m); `g′(φ)` latitude-varying with an Arctic-halocline
   floor; `B_sea = 15 W/m²/K` (the value at which sill hydraulics and basin
   absorption agree, 1.23 vs 1.27 PW); the form-drag law `K_FD = 0.13,
   N_FD = 6`.
4. **`VERSION_LOG.md` as a defect register** — it lists failure modes already
   paid for once. Reading it before re-running would prevent repeats.

### Where it conflicts — and how

**The conflict is geography, and it is severe.**

| | prior chain (g9) | current build |
|---|---:|---:|
| grid | 2625×5250, full sphere −90…+90 | 481×1024, ±84.375 |
| land | **162.23 M sq mi = 30.27%** | 155.13 M sq mi = 28.90% |
| **south polar (Polnaria)** | **14.81 M sq mi** | **4.33 M sq mi** |

1. **Polnaria is the breaking conflict.** The prior chain ran with a
   **14.81 M sq mi** south-polar ice continent — which is where canon's 14.4
   figure came from. **R44-5 ruled that the drawn sheet is the truth at
   4.33 M sq mi**, about 30% of that. Every southern number in the prior
   chain — ice-albedo, the ACC's thermal isolation, the southern sea-ice
   limit (41–48°S), the E-share of the Köppen split — rests on a boundary
   condition that the redraw removed. **Those results cannot be carried
   forward as values.**
2. **Continental distribution.** R44-4 replaced canon's per-continent areas
   because the redraw moved them by −37% to +56% individually. The prior
   chain's regional SSTs and precipitation are keyed to the old positions
   and sizes.
3. **A conflict where the PRIOR work is right and current canon is wrong.**
   `VERSION_LOG` states: *"R_CHAN = 0 (the ACC reproduces with no form-drag
   brake, contra canon's calibrated 1.47e-6)"*. `canon_final/03` still
   carries 1.47e-6, from the retired 30-hour build. **The prior work
   supersedes canon here.** This session also mis-stated it twice — first
   asserting canon used "Sverdrup+Munk with a form-drag brake", then basing
   a solver-upgrade recommendation on it. Both corrected 2026-09-22 in
   `rf1/l4_currents_20260921_v1/report.json` and the manifest; the Munk
   recommendation is withdrawn.
4. **The prior geography did not match canon either** — 30.27% land against
   canon's stated 28.50%. So the old chain was already running 6% heavy on
   land before the redraw.

**Net:** the prior chain is the right *machinery* and the wrong *world*. Its
transports (ACC 210 Sv, gyres 102/68/137) are the benchmark this session's
rebuild failed to reach, but they were achieved on a planet with three times
more southern ice.

---

## 2. Other material found

| what | when | use | conflict |
|---|---|---|---|
| `v3_new_world/modeling/` — 204 scripts, 946 arrays | 2026-09-17 → present | the current chain; already in use | none — this is current |
| `ChatGPT/physical_model/outputs/` — 90 scripts, 219 arrays incl. `s7_readiness_audit`, `district_transition_audit` | 2026-09-18 → 20 | audit evidence, already adopted via R25/R32 | none; immutable records |
| `reference/` — 5 scripts, 55 arrays | mixed | `CEAROI_PLANETARY_REFERENCE.md` is the constants source already cited | none |
| `modeling/intermediates/l2_type.npy`, `l2_tectonics.json` | pre-redraw | **the superseded 5-arc/3-hotspot L2** | **conflicts with R42-2/R44-1** (3 island-bearing arcs + 4 island-less; one hotspot). Do not read as current |
| `Claude outputs/` — 6 scripts | early | superseded v6 terrain (R3: "not approved") | already ruled out |
| `_archive-legacy/`, `working/` | legacy | no scripts or arrays; prose only | none |

---

## 3. What I recommend, for the author to direct

1. **Re-point `l4_ocean_v20_islands.py` at bed v5** rather than developing
   this session's `c1_l4_currents_v1.py` further. The method is identical;
   the prior version has the friction formulation and grid that make it
   work.
2. **Re-point the SST/overturning chain** behind it — that is the heat
   budget asked for.
3. **Mine, don't inherit, the prior numbers.** h₀, g′(φ), B_sea and the
   form-drag law travel; SSTs, Köppen splits and regional climate do not,
   because Polnaria changed by a factor of three.
4. **Correct `canon_final/03`'s R_CHAN = 1.47e-6** to 0, citing the prior
   work — pending the author's word, since it is a canon edit.

**Open question for the author (ADQ-36):** the prior chain's southern
results were computed with a 14.81 M sq mi Polnaria and the current build
has 4.33. Re-running will change the southern heat budget substantially and
probably warm the far south. Under §2c that is *positive* drift and would
normally be reported and accepted — but it is large enough, and Polnaria is
load-bearing enough, that it should be a decision rather than an
observation.
