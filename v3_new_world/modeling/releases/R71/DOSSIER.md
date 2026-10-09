# R71 release dossier (consolidation M0)

Generated 2026-09-22 by `scripts/c1_release_dossier_r71_v1.py` from the artifacts themselves.
Machine record: `dossier.json` (same folder). **R72.**

## Consumed artifacts

| id | path (rf1/) | read by the adopted chain | in v15 | sha256 |
|---|---|---|---|---|
| world_stitch | `world_stitch_20260921_v1/world_stitch_v1.npz` | loader (air2d/L6) AND direct path (c1_l5_winds_v6.py:190, c1_ocean_north_read_v1.py:43) | yes, hash matches | `c8c00b9fa0540417…` |
| physics_mask | `physics_mask_20260922_v1/physics_mask_v1.npz` | loader | yes, hash matches | `f91486d5a93263cd…` |
| bed | `bathymetry_20260922_v7/bathymetry_v7.npz` | loader | yes, hash matches | `1bd47102a29cfd85…` |
| passage_contracts | `bathymetry_20260921_v2/report.json` | loader | yes, hash matches | `0fae0c01f99fedc8…` |
| polar_handoff | `polnaria_world_20260919_v3/report.json` | loader (freeze member) | yes, hash matches | `1b2c23480626fd3b…` |
| winds | `l5_winds_20260922_v6/l5_winds_v6.npz` | loader | yes, hash matches | `83c133a4f5ecb3cd…` |
| lag_seed_air2d | `l4_air2d_20260922_v3_r69_w4/air2d_v1.npz` | loader, via the freeze in force when winds v6 ran (v8) -- NOT the v15 default | NO | `0a41c3a392483254…` |
| ocean_psi | `l4_ocean_20260922_v7_exp_sth/psi_annual.npz` | loader | yes, hash matches | `eb51d1bdb7df5f2f…` |
| thermal_core | `l4_thermal_core_20260922_v3_sth/thermal_core_v1.npz` | DIRECT PATH (--core, c1_l4_ocean_ebm_couple_v3.py:184) | NO | `59647383a480ff28…` |
| climate_coupled | `l4_ocean_ebm_couple_20260922_v3_r69_sth/coupled_v1.npz` | DIRECT PATH in air2d (--coupled, c1_l4_air2d_v4.py:151); loader in L6 | yes, hash matches | `1b4a862eb37b9340…` |
| air2d | `l4_air2d_20260922_v4_r69_sth/air2d_v1.npz` | loader | yes, hash matches | `32e80e090ce07fb5…` |
| precip | `l6_precip_20260922_v8_sth/l6_precip_v1.npz` | DIRECT PATH in L7 (--l6, c1_l7_koppen_v3.py:159) | yes, hash matches | `73c925506f853d2b…` |
| koppen | `l7_koppen_20260922_v3_sth/l7_koppen_v1.npz` | (output) | yes, hash matches | `6bb602ba15004cf3…` |
| lag_seed.coupling_R69 | `l4_ocean_ebm_couple_20260922_v2_r69_star1002_gh1065/coupled_v1.npz` | air2d r69_w4 --coupled | NO | `8d3e7f56509ab5ea…` |
| lag_seed.winds_v4 | `l5_winds_20260922_v4/l5_winds_v4.npz` | air2d r69_w4 via freeze v8 | NO | `ae1b2aebc3d2b999…` |
| lag_seed.ocean_v6 | `l4_ocean_20260922_v6_base/psi_annual.npz` | air2d r69_w4 land mask via freeze v8 | NO | `b70a479f06804213…` |
| core_R55_ancestor | `l4_thermal_core_20260922_v2/thermal_core_v1.npz` | coupling v2 r69 (lag-seed chain) | NO | `04ef4eedad9d4b6c…` |

## Exact parameters (read back from the reports)

```json
{
 "star": {
  "L_Lsun_exact": 2.21943,
  "expression": "2.215 x 1.002 (--s0-scale 1.002 on the R55 module value)",
  "L_canon_rounded": 2.2194,
  "a_AU": 1.5205,
  "S0_W_m2": 1306.552088031583
 },
 "greenhouse": {
  "multiple": 1.065,
  "target_mean_C": 14.396839177422134,
  "construction": "T_airless(S0) + g x 33.4 K; A bisected in the coupling",
  "A_final": 199.57652654970428
 },
 "coupling": {
  "D_mid": 0.8,
  "B_SEA": 15.0,
  "n_mouths": 1.0,
  "s0_scale": 1.002,
  "converged": true,
  "upwelling": {
   "enabled": false
  }
 },
 "winds": {
  "lag_circ_frac": 0.19982141705709744,
  "lag_land_frac": 0.17356329767102174,
  "lag_circ_Ed": 123.88927857540041,
  "lag_land_Ed": 107.60924455603347,
  "lag_source": "20260922_v3_r69_w4",
  "subtropical_highs": {
   "phi_deg": 25.3,
   "sig_deg": 10.0,
   "amp_Pa": 4260.844653593709,
   "season_frac": 0.4,
   "migrate_frac": 0.4,
   "basin_km": 1000.0
  },
  "contrast_Pa": 800.0
 },
 "air2d": {
  "lambda_air": 1.1111111111111112e-05,
  "U_ref": 10.0,
  "L_maritime_km": 900.0,
  "lapse_K_per_m": 0.0065,
  "C_ocean": 307329750.0,
  "C_land": 60000000.0,
  "D_mid": 0.8,
  "phases": 16,
  "steps_per_phase": 40,
  "orbits": 40,
  "polar_cap_elev_m": 500.0
 },
 "l6": {
  "storm_frac": 0.5,
  "constants": {
   "tau_rain_d": 9.1,
   "recycle": 0.4,
   "H_q_m": 2500.0,
   "itcz_amp": 15.0,
   "hadley": 21.3,
   "monsoon": [
    2.0,
    0.6,
    0.4,
    5.0,
    15.0,
    1500.0
   ],
   "lake": [
    0.3,
    300.0
   ]
  },
  "units_test": {
   "global_rate": 1478.0219012564592,
   "earth_global": 985.6262833675564,
   "land_rate": 775.0823803354049,
   "ocean_rate": 1764.7459806340667,
   "land_per_cearoi_year": 1334.8640994665307
  },
  "habitability_bias": "P_base mid-latitude peak 1500 mm/yr vs Earth ~1000 (legacy v12, kept, logged)"
 },
 "l7": {
  "calendar": {
   "windows": 21,
   "days": [
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    30.0,
    20.0
   ],
   "origin": "perihelion",
   "alignment_sensitivity_offset15": {
    "main_agree_pct": 99.25102202711825,
    "full_agree_pct": 96.6781628364012
   }
  }
 }
}
```

## Code closure (26 local files)

| file | sha256 | local imports |
|---|---|---|
| `c1_bathymetry_stageb_v7.py` | `7af5bd22bcbaf0a7` | cearoi_metric_v1.py, cearoi_noise_v1.py |
| `c1_climate_stage_freeze_v5.py` | `142068f22bd9debf` | - |
| `c1_greenhouse_tunes_v1.py` | `9a02b7aafced3978` | cearoi_metric_v1.py |
| `c1_l4_air2d_v3.py` | `ff962fc01f40111e` | c1_greenhouse_tunes_v1.py, c1_ocean_north_read_v1.py, cearoi_climate_loader_v1.py, cearoi_metric_v1.py |
| `c1_l4_air2d_v4.py` | `65925bcdfd436165` | c1_greenhouse_tunes_v1.py, c1_ocean_north_read_v1.py, cearoi_climate_loader_v1.py, cearoi_metric_v1.py |
| `c1_l4_ocean_ebm_couple_v2.py` | `8c9b3f9b0c03b87c` | c1_greenhouse_tunes_v1.py, c1_l4_overflow_v2.py, c1_ocean_north_read_v1.py, cearoi_climate_loader_v1.py, cearoi_metric_v1.py |
| `c1_l4_ocean_ebm_couple_v3.py` | `aeeef6f81215733e` | c1_greenhouse_tunes_v1.py, c1_l4_overflow_v2.py, c1_ocean_north_read_v1.py, cearoi_climate_loader_v1.py, cearoi_metric_v1.py |
| `c1_l4_ocean_repointed_v6.py` | `17013ce138ff0045` | cearoi_climate_loader_v1.py, cearoi_metric_v1.py, cearoi_passages_v1.py |
| `c1_l4_ocean_repointed_v7.py` | `63f2d8884fd315ab` | cearoi_climate_loader_v1.py, cearoi_metric_v1.py, cearoi_passages_v1.py |
| `c1_l4_overflow_v2.py` | `5bfa45ae54899312` | c1_ocean_north_read_v1.py, cearoi_climate_loader_v1.py, cearoi_metric_v1.py |
| `c1_l4_thermal_core_v2.py` | `32c7b65c5cb1abb9` | c1_greenhouse_tunes_v1.py, c1_ocean_north_read_v1.py, cearoi_climate_loader_v1.py, cearoi_metric_v1.py |
| `c1_l4_thermal_core_v3.py` | `d8cd630923c065a3` | c1_greenhouse_tunes_v1.py, c1_ocean_north_read_v1.py, cearoi_climate_loader_v1.py, cearoi_metric_v1.py |
| `c1_l5_winds_v4.py` | `b6e84bcfa1c6e7a7` | cearoi_climate_loader_v1.py, cearoi_metric_v1.py |
| `c1_l5_winds_v6.py` | `c13155e9db2bdec3` | cearoi_climate_loader_v1.py, cearoi_metric_v1.py |
| `c1_l6_precip_v8.py` | `669998bf815a1c2d` | c1_ocean_north_read_v1.py, cearoi_climate_loader_v1.py, cearoi_metric_v1.py |
| `c1_l7_koppen_v3.py` | `31ff534e05204a3a` | c1_ocean_north_read_v1.py, cearoi_climate_loader_v1.py, cearoi_metric_v1.py |
| `c1_ocean_north_read_v1.py` | `661125b8f7e9dc43` | cearoi_metric_v1.py |
| `c1_physics_mask_v1.py` | `5bd844e5eaf07127` | cearoi_metric_v1.py, cearoi_native_geom_v1.py |
| `c1_world_stitch_v1.py` | `721774be3ae7d6e4` | cearoi_metric_v1.py, cearoi_native_geom_v1.py, cearoi_render_v1.py |
| `cearoi_climate_loader_v1.py` | `41a6682dc07b7b59` | - |
| `cearoi_metric_v1.py` | `ecab189e46f2d92b` | - |
| `cearoi_native_geom_v1.py` | `657f19fe54774030` | cearoi_metric_v1.py |
| `cearoi_noise_v1.py` | `c68a536c9b8107dd` | cearoi_seeds_v1.py |
| `cearoi_passages_v1.py` | `a12a13a7ae423b4c` | - |
| `cearoi_render_v1.py` | `91fb8fdbc45b79c3` | - |
| `cearoi_seeds_v1.py` | `6a8b00124b199ecb` | - |

## Runtime

- python: 3.13.9
- numpy: 2.5.3
- scipy: 1.18.1
- pillow: 12.3.0
- platform: Windows-11-10.0.26200-SP0
- note: SuperLU is factorized ONE PER SUBPROCESS in air2d/L6 (in-process repeats segfault on this host)

## Terrain-freeze library drift

- `cearoi_metric_v1.py`: live `ecab189e46f2d92b`, S8-backup original `0244d8b15739aea0` (R53-3 radius (metric)); original in `backups/S8_2026-09-21/S8_docs_scripts_snapshot.zip`
- `cearoi_noise_v1.py`: live `c68a536c9b8107dd`, S8-backup original `be11a1dcdd9f24a8` (D13 periodic_x (noise; default path unchanged)); original in `backups/S8_2026-09-21/S8_docs_scripts_snapshot.zip`

## Held fields and known limits

- thermal core u, v, h (and g') are derived from the R55 temperature profile; the coupling re-derives T_env at R69 but holds these fields
- the winds lag is a one-way seed from air2d r69_w4 (a wind/air iterative closure is NOT modelled)
- B_SEA 15 is an accepted scenario value; its physical uncertainty is not settled (F08 contested)
- no seasonal snow/ice albedo in air2d; albedo held at the annual solution
- ocean barotropic, flat bottom; ACC depends on the constant-H island rule (D-ACC)
- coastal upwelling experimental (D-UPW); alongshore winds ~1 m/s vs Earth 3-6
- ocean rain not a model output; P_base mid-latitude 1500 mm peak is a logged habitability bias
- climate numbers not in canon (R52-5 one-pass rule)

## Replay status

NOT turnkey: M1 replay wrapper pending (winds v6 fixed output dir; lag seed must be passed; direct-path reads)

**Addendum 2026-09-23 (R72-4, hand-appended; `dossier.json` is unchanged because freeze v16 was
issued against it):** REPLAYED EXACTLY.

- Run: `python scripts/c1_replay_r71_v1.py` (scenario `scenario_r71_replay_v1.json`, tag `rp1`).
- Replay code: winds `c1_l5_winds_v7.py` (interface-only) and the runner `c1_replay_r71_v1.py`.
  These two are outside the 26-file closure above.
- Result: all 7 stages byte-identical to the artifacts listed here, 74/74 arrays
  (`replay_rp1/REPLAY_REPORT.md`, derivation 40).
- Remaining debt: the direct-path reads (M2). The runner passes the replayed paths to them
  explicitly.
