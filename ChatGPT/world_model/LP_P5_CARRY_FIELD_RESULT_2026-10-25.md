# LP P5 exact-Carry Stage C review field — result, 25 October 2026 MDT

**Cycle boundary:** the author answered, “Yes, points exhausted for the field build,” to the [bounded preflight](LP_P5_CARRY_FIELD_PREFLIGHT_2026-10-25.md). Only the one review-only Stage C field was built. Stage D, pass-route proof, the full LP sheet and GIS promotion were not launched. The approved Carry and prior generations remain unchanged.

## Producer and artifact

The launch-time recheck matched the preflight SHA-256s for C34, source support v13, the verified native source profile and the unchanged context field; the six source payloads had already matched their independently verified group manifests. Python 3.13.9 imported NumPy 2.5.3, SciPy 1.18.1 and Numba 0.67.0. C: had 719,694,151,680 bytes free and the available-memory performance counter reported 35,139,129,344 bytes. The alternate CIM memory query returned access denied, so its zero-valued fallback was **not** used as a measurement. The output path was fresh.

Stage C v34 selected group 101 tiles `12_33/34/35` and group 109 tiles `13_33/34/35` for native crop **y3192, x4304, h320, w256**. Its report records **76.142 s** and a **252,237,528-byte** [NPZ](../../v3_new_world/modeling/intermediates/rf1/uplift_field_20261025_lp_p5_crop_v34/lp_uplift_field.npz), SHA-256 `523f6aede4a11fd71775a52178bb64fbc1539b024a2f4156c32e7635f596b321`. The output is **16,197,928 bytes below** the 268,435,456-byte cap. The [field table](../../v3_new_world/modeling/intermediates/rf1/uplift_field_20261025_lp_p5_crop_v34/lp_uplift_table.json) registers the exact six-tile composite crop with `review_only=true`, `terrain_complete=false`, `source_pre_fit=true` and matching field hash. No Stage D growth, fit, pass route, hydrology or final elevation exists for this crop.

## Independent readback and correction

The first separate-process checker mistakenly sliced the **full-grid NPZ** with crop-local row/column indices. It stopped after 24.579 s with mismatches; it wrote no acceptance report and changed no field or source byte. Under operating law §2.5, the author answered, **“Correct and rerun now.”** This reopened only one roughly 25-second readback. The corrected checker used global coordinates for the field and crop-local coordinates only for its coverage count.

The fsynced [independent report](evidence/LP_P5_20261025/field_readback_v1.json), SHA-256 `22f057a9276b3680900595a7c0cde223cae9d312834ac99b2adca8b6ec59ff28` after newline normalization, passes: NPZ ZIP integrity; output hash versus table; all 81,920 crop cells covered exactly once; all six source tile payload hashes; **50 fields × 6 source overlaps = 300 exact value and dtype comparisons**, with zero mismatches; and the review-only/incomplete status. The corrected process took **24.410 s**. This is a complete bounded **input-field** qualification, not a terrain-model or pass qualification.

## Next gate

The P5 author hull and R04 centroid are in the registered crop, but neither two-sided approach nor catchment context has been demonstrated sufficient for a pass verdict. Before a Stage D test, inspect the source pass mask and growth-domain cells in this exact field, prove whether a wider context is needed, specify a route/grade test on the saved result, measure likely resource cost, and present separate §2/§3 gates. The held runner v24 still selects older C29/D45 and remains disabled. The 37 small group-53 basins are retained for H3/H11 hydrology review under the latest author ruling; this field has no finding about them.

**Read-only post-field screening:** the crop has 58,268 uplift-positive, unprotected class-4/5/6/11 cells, so it is an active Stage D family. The carried `pass_col` field is zero here because the pass is a **held class-9 corridor**, not a released plateau col. One 1,603-cell connected class-9 component lies wholly within the authored P5 hull and away from every crop edge; the hull also includes range, margin and plain cells. The existing Stage D `pass_geometry` reader, run without terrain growth, finds that component with `skip=null`, 198 flank contacts and two approach groups of 138 and 136 cells. Its padded bbox y3274:3402, x4362:4492 is wholly in the crop. This establishes **source-stage two-sided geometry support**, not a traversable final route or sufficient downstream catchment. The field's 22,304 positive-infinity ceiling cells are outside positive uplift; no active growth cell has a nonfinite ceiling. No source or output was edited by this screen.

**§7 wall-clock spent:** exact session start not captured; measured Stage C 76.142 s, failed checker 24.579 s, corrected checker 24.410 s, plus preflight, host and documentation reads.

**Compute and disk consumed:** one 252,237,528-byte field, a 35,337-byte table, and one small independent JSON report; no terrain compute or GIS export.

**Files added:** three product/evidence files (field, table, report) and this result record; the preflight and decision queue were edited.
**Product value:** a source-exact, independently reread Himalayan pass input is ready for a separately gated terrain qualification, while the accepted Carry and existing landscape remain unchanged.
