# Cold-archive plan: A1 (R7 height trials) and A2 (b1 terrain build)

**R72, 2026-09-23.** The author: *"Plan the R7 + b1 cold bundles."* This follows
`ChatGPT/project_catalog_20260923/ARCHIVE_PROPOSAL.md` (A1, A2) and its safe-execution sequence.

**Status (updated 2026-09-23, R72-3): COPIED AND VERIFIED** to
`F:\Cearoi_cold_archive\S10_R72\` (the author chose F: Elements, plain copy).
- Every member was re-hashed: **0 mismatches** (A1 317/317, A2 679/679).
- The sample restore passed.
- Report: `COPY_VERIFICATION_REPORT.json`.

**The working copies in the project are untouched.** Their removal (§4 step 5) is a **separate
author decision.**

## 1. The bundles

| bundle | roots under `rf1/` | files | size | member manifest (path, bytes, sha256, mtime) |
|---|---|---:|---:|---|
| **A1** R7 native-height trials | `heights_r7_20260918`, `_v2` … `_v11` (11 dirs) | 317 | **45.38 GiB** | `A1_heights_r7_20260918_manifest.json` |
| **A2** b1 earlier terrain build (includes `_pre-rerun/`) | `b1` | 679 | **37.91 GiB** | `A2_b1_terrain_build_manifest.json` |

Every member is hashed (SHA-256, full content) by `scripts/c1_archive_bundle_manifest_v1.py`.
The manifests are the verification standard for any copy.

**What they are.**
- **A1:** the R7 native-height trials (R7–R25 era), superseded by the repaired v13 bases and the
  approved v14/v15 heights (R37–R40).
- **A2:** the pre-R25 terrain build of the `l3_continent_rf1` / erode / fluvial pipeline,
  superseded by the v13 → v14/v15 production chain.
- **Both** keep the failed progression that the rulings R7–R25 describe, which is evidence.

## 2. Dependency check (`references.json`)

**Freezes: none.** No climate freeze (v1–v16, all experiment freezes) and no terrain/detail freeze
references either bundle.

**Current production code: none.** Neither bundle is reached by the R71 code closure
(`releases/R71/dossier.json`) or by the current terrain producers (`l3_heights_v13_v1`,
`l3_lp_repilot_v1`, `l3_detail_sheets_v1`, `l3_sil_craters_v1`, `c1_world_stitch_v1`).

**Legacy and audit code that still names them** (these would break if the data moved):

| bundle | code |
|---|---|
| A1 | `scripts/l3_render_heights_r7_v1.py`; `ChatGPT/physical_model/scripts/audit_s5_*.py` (4); one S5 audit source snapshot |
| A2 | `scripts/l3_continent_rf1.py`, `l3_erode_rf1.py`, `l3_fluvial_rf1.py`, `l3_erosion_regions.py`, `l3_b1_finalize.py`, `l3_b1_render.py`, `l3_b1_montage.py`, `l3_look_montage.py`, `l3_tile_look.py`, `_b1_diag_roughness.py`, two `_bak_l3_continent_rf1_*.py`, the `b2_*.sh` rollouts; `ChatGPT/physical_model/scripts/audit_native_v1.py`; two audit source snapshots |

**Documents** that mention the paths number 38 (A1) and 39 (A2). They are history and stay valid
as records if a README stub remains at each original path.

**Conclusion:** safe for cold storage. The only consumers are retired code and audits, which is
exactly the history the bundles preserve.

## 3. Destination options (measured 2026-09-23)

| drive | label | type | free | fit |
|---|---|---|---:|---|
| **F:** | Elements | fixed, likely an external USB disk | 9,775 GiB | **recommended** if it is external: genuine off-system cold storage |
| **D:** | Impact | fixed | 3,384 GiB | good if F: is not wanted; frees C: only after removal |
| E: | (removable) | removable | 97 GiB | too small (83.3 GiB needed plus margin) |
| C: | OS | the project disk | 898 GiB | a copy here frees nothing |

## 4. Execution sequence, when authorized (not yet)

1. **Copy** each bundle to `<dest>:\Cearoi_cold_archive\S10_R72\<A1|A2>\`, keeping the **original
   relative paths** (`v3_new_world/modeling/intermediates/rf1/...`). Place the member manifest,
   `references.json`, this plan, and the governing rulings (R7–R25 index, R72) beside it.
2. **Verify:** re-hash every copied member on the destination and compare against the manifest.
   The rule is **zero mismatches, and equal file counts and bytes**.
3. **Sample restore:** copy two generations back into a scratch folder (not their original
   paths), re-hash them, and load one `.npz` to confirm it opens.
4. **Report** the verification and restore results to the author.
5. **Only on a further explicit author decision:** remove the local working copies and leave at
   each original root a `README_ARCHIVED.md` holding the destination, manifest hash, date and
   restore instructions. Legacy scripts that name these paths are left unedited (they are
   history); the README tells a reader where the data went.

Frozen manifests are never rewritten to point at the new location.

## 5. What this does not do

- It does not touch `heights_v12_20260919_v4/`, which is still a named polar-handoff source.
- It does not touch any v13/v14/v15 height, district, partition or contract.
- It does not treat `_pre-rerun` or `_to_delete` names as permission to delete.
- It does not deduplicate. Equal sizes across R7 generations do not imply equal data; the
  per-member hashes show which are identical.

**Measured:**

| bundle | byte-identical groups | redundant bytes |
|---|---:|---:|
| A1 | 43 | **12.18 GiB** |
| A2 | 36 | **6.82 GiB** |

These are exact SHA-256 matches, typically carry-over files repeated across generations. An
archive copy could store each unique member once plus a mapping (~64 GiB instead of 83). That is
an **option for the author**, not applied: a plain tree copy is simpler to verify and restore.
