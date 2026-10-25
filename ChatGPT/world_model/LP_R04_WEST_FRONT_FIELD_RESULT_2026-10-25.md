# LP-R04 west-front exact-Carry field — result, 25 October 2026 MDT

**Cycle boundary:** the author answered the [written field-only preflight](LP_R04_WEST_FRONT_FIELD_PREFLIGHT_2026-10-25.md) verbatim: **“Yes, points exhausted for field build (Recommended)”**. This authorized one Stage C v34 field and its independent readback, not terrain fitting or a wider LP run. The author separately directed **“Correct readback now (Recommended)”** after the first checker's alias mistake.

## Producer and saved artifact

Prelaunch checks matched the pinned C34, source-support v13, Carry profile and unchanged base-field SHA-256s; all three selected payloads and their group controls rehashed against the verified rollout. The direct Python 3.13.9 interpreter imported NumPy 2.5.3, SciPy 1.18.1 and Numba 0.67.0; C: reported 720,565,125,120 free bytes and the available-memory counter 33,518,108,672 bytes. Output, work and log paths were fresh.

Stage C v34 built crop **y3328 x4000 h128 w352** from `108:tile_13_31`, `109:tile_13_32` and `109:tile_13_33`. The one tracked command took **88.367 seconds wall**; the producer table reports 87.077 seconds within its import. The [field](../../v3_new_world/modeling/intermediates/rf1/uplift_field_20261025_lp_r04_wfront_crop_v34/lp_uplift_field.npz) is **250,327,473 bytes**, SHA-256 `9bc2d5ca5402ecdf392c52e8a9c90819287fee89dc46e4d0d7b0d198d783b2e5`, **18,107,983 bytes below** the 268,435,456-byte cap. The [table](../../v3_new_world/modeling/intermediates/rf1/uplift_field_20261025_lp_r04_wfront_crop_v34/lp_uplift_table.json) registers exactly the intended crop and three native tile boxes, `review_only=true`, `source_pre_fit=true` and `terrain_complete=false`. The [log](../../v3_new_world/modeling/logs/lp_r04_wfront_field_v34_20261025.log) retains the producer's tile selection and field-size line. No Stage D growth or final elevation was made.

## Independent readback and correction

The first separate-process checker verified the saved field/table hash and began tile comparisons, then stopped on `KeyError: 'source_reference_m is not a file in the archive'`. The checker wrongly assumed all output field names equal payload field names; the payload stores this field as `reference`. It ran about **19 seconds**, wrote no acceptance report and altered no array. Stage C and the prior P5 terrain remain valid. The author chose the immediate §2.5 correction; this reopened only one short readback.

The corrected checker derives the 21 same-name core fields and **29 aliased fields** from the existing source profile's native and land-priority roles. It independently reopened the NPZ, table, source payloads, producer controls and verifier controls. The [fsynced readback report](evidence/LP_R04_20261025/west_front_field_readback_v1.json), SHA-256 `bb64bd3caae48d9f84035923cc9f284461e67d35e6576a5c0c78ad7aa1f629e7`, records **passed=true** after **25.893 seconds**: ZIP CRC, saved hash and bytes, exactly one owner on each of **45,056** crop cells, all source/control hashes and verifier flags, correct array names and dtypes, and **50 fields × three tile overlaps = 150 byte-exact value comparisons**, with no mismatch. The report preserves `review_only=true`, `terrain_complete=false`. This is complete **input-field** qualification, not a front-landform acceptance.

A post-field source screen found 23,716 unprotected class-4/5/6/11 cells and **23,667** with positive uplift; the remaining 49 eligible cells have zero uplift. All positive-uplift cells have finite ceilings (3,230.04–6,959.90 m), all start heights in this crop are finite, and no class-9, protected or outlet cell enters the crop. The inherited `region_id=8` occupies 4,004 cells, corresponding to the eighth LP binding, LP-8, as western raised-transition context. These are input facts, not final morphology or drainage proofs.

## Next boundary

Before a Stage D front test, bind this exact field hash and the **23,667 positive-uplift** cells, specify a local west-front relief/transition test and matched physical-scale reference, then write the separate §2/§3 preflight and obtain the author's points-exhausted confirmation. Deep/core and eastern hinterland fields remain unbuilt. The full LP sheet, coast/fjord/hydrology checks and GIS release remain under the [continent readiness handoff](LP_CONTINENT_READINESS_AND_AUDIT_HISTORY_2026-10-24.md).

**§7 wall-clock spent:** 88.367 s field build, about 19 s failed checker, 25.893 s corrected checker, plus source/preflight/record checks.
**§7 compute and disk consumed:** one 250,327,473-byte field, 18,404-byte table, 195-byte log and 534-byte readback report; work folder has no retained files. No terrain solve.
**§7 files added:** four saved product/evidence files and this result record; preflight, source-binding record and decision queue were updated.
**§7 product value:** the first R04 front sample now has an exact Carry input whose source identity and full local field content independently pass, ready for a separately gated terrain test.
