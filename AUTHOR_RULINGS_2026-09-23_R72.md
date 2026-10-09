# Author rulings, 2026-09-23 (R72)

Recorded by the integrator. Chain: R70 → R71 → **R72**.

## R72-1: The Codex project catalogue, reviewed and verified

**What it is.** `ChatGPT/project_catalog_20260923/` (INDEX, ARCHIVE_PROPOSAL,
MODEL_CONSOLIDATION_PROPOSAL, PROMPT_GUIDE) is a read-only stewardship review. The integrator
verified its factual claims at source, and **all tested claims held**:
- **Direct-path reads:** `c1_l4_ocean_ebm_couple_v3.py:184` (core), `c1_l4_air2d_v4.py:151`
  (coupling), `c1_l7_koppen_v3.py:159` (L6), `c1_l5_winds_v6.py:190` and
  `c1_ocean_north_read_v1.py:43` (stitch).
- **Missing freeze entry:** the adopted thermal core is absent from v15.
- **Winds v6:** fixed output directory (line 113), and its lag is read from the default-freeze
  air2d (line 216).
- **File count:** the complete record says 437, but the final manifest has 444.
- **Terrain-freeze library drift:** 198/200 match; metric and noise changed in S10.

**The catalogue is adopted as a NAVIGATION AID.** It is not an authority. The manifest and the
rulings chain still govern.

## R72-2: The author's rulings

**"Correct records + M0 dossier."**
- **Records corrected:**
  - `CEAROI_S10_COMPLETE_RECORD_2026-09-22.md` §2 (loader coverage, the thermal core, replay not
    turnkey, exact star 2.21943), §4 (444) and §7 (mistakes 22–25)
  - `CEAROI_CURRENT_STATE_MANIFEST.md`: a compact **⭐ CURRENT** box at the top; the older rows are
    labelled history
- **M0 done:** `v3_new_world/modeling/releases/R71/DOSSIER.md` + `dossier.json`
  (`scripts/c1_release_dossier_r71_v1.py`), built from the artifacts themselves:
  - 17 consumed artifacts, including the thermal core, the lag seed `l4_air2d_20260922_v3_r69_w4`
    and its ancestry, each with its read route (loader vs direct path)
  - the exact parameters (L 2.21943, greenhouse 1.065 / target 14.3968 °C, lags 123.889 /
    107.609 Ed, B_SEA 15, storm 0.5)
  - a 26-file local code closure
  - the runtime
  - the terrain-freeze drift, with the S8-backup originals located
  - the held fields and limits
- **Freeze v16** (`c1_climate_stage_freeze_v6.py`): v15 + `thermal_core` + `lag_seed_air2d` +
  22 code-closure entries, **39 inputs**. The loader now points at v16; 15/15 fixtures pass, and
  both new entries load.
- **Not done (M1):** the replay wrapper. Reproduction is still not turnkey.

**"Plan the R7 + b1 cold bundles."** The bundles are prepared **without moving or deleting
anything**:
- full member manifests with sha256 and a project-wide reference scan
  (`scripts/c1_archive_bundle_manifest_v1.py` → `v3_new_world/modeling/archive_plans/`)
- a plan: `archive_plans/R7_b1_COLD_BUNDLE_PLAN.md`

**Copying to an external destination and any removal each need a further author decision.**

## R72-3: The archive copy, destination "F: Elements", plain copy (author)

The copy was made with `scripts/c1_archive_copy_verify_v1.py`, 2026-09-22 23:16 → 23:31 local, to
`F:\Cearoi_cold_archive\S10_R72\{A1_heights_r7_20260918, A2_b1_terrain_build}\`. Original
project-relative paths are preserved, and each bundle has a `_bundle_docs/` folder (manifest,
references, plan, R72).

**Verification: ALL VERIFIED.**

| bundle | files | size | result |
|---|---:|---:|---|
| A1 | 317 | 45.38 GiB | every member re-hashed on F:, **0 mismatches** |
| A2 | 679 | 37.91 GiB | every member re-hashed on F:, **0 mismatches** |

**Sample restore:** four members were copied back to scratch and re-hashed, all correct. The
`.npz` files open with their fields intact (e.g. `lp_elev_r7_aux.npz` rough 7572×8192;
`alturasia_erosion_regions_v4-pretaper.npz` cls/acrit/diff 8192×8088). The scratch copies were
deleted.

**Report:** `F:\Cearoi_cold_archive\S10_R72\VERIFICATION_REPORT.json`, mirrored at
`v3_new_world/modeling/archive_plans/COPY_VERIFICATION_REPORT.json`.

**The project's working copies are UNTOUCHED.** Removing them to free 83.3 GiB on C: is a
separate author decision (plan §4 step 5: leave a `README_ARCHIVED.md` stub at each original root;
never rewrite frozen manifests).


## R72-4: M1, the R71 replay (2026-09-23)

The author: *"m1"* (consolidation step M1).

**Built.** All numerics are unchanged.
- `scripts/c1_l5_winds_v7.py`: v6 plus `--tag`, `--freeze`/`--purpose`, and `--lag-entry`
  (default `lag_seed_air2d`).
- The scenario `releases/R71/scenario_r71_replay_v1.json`.
- The runner `scripts/c1_replay_r71_v1.py`. It uses per-stage experiment freezes
  `climate_stage_freeze_20260923_exp_replay_rp1_{1..6}` and compares array by array.

**Result: EXACT REPLAY.**
- All seven stages are **byte-identical** to the adopted R71 generations: winds, ocean, thermal
  core, coupling, air2d, L6, L7.
- That is 74/74 arrays, and every `.npz` SHA-256 equal.
- Compute is about 5.5 min. Report: `releases/R71/replay_rp1/REPLAY_REPORT.md`; derivation 40.
- The R71 release is reproducible with one command.
- Production is unchanged (freeze v16). The `*_rp1` generations are replay evidence.

**Host finding, reported to the author.**
- Replaying needed four attempts. The failures were:
  - an access violation during imports;
  - interpreter memory corruption mid-solve;
  - a `MemoryError` with 44 GB free;
  - a corrupted import.
- In isolation, a heavy scipy import crashes **3 of 30** fresh processes.
- The machine has an i9-14900F. Windows also logs `ntdll` crashes in system services and WHEA
  events.
- The suspect is Raptor Lake instability. **This is not proven; testing the hardware is the
  author's call.**
- The model is not at fault. The exact match rules out a silently corrupted result.
- **Standing practice until resolved:** retry faults, and re-run anything to be adopted until it
  matches bit-exactly.

**Debt noted** (derivation 40):
- The freeze tool v6 stamps override entries with a stale "D08" authority string. The fix is a
  v7 with `--authority`.
- The four direct-path reads remain (M2).
