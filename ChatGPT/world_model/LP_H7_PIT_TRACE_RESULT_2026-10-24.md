# LP H7 exact-Carry pit trace — bounded result, 24 October 2026 MDT

**Status:** the author confirmed this bounded cycle verbatim, “Yes, points exhausted (recommended).” The five-step, one-worker Stage D v52 diagnostic completed on the exact verified Carry crop. It changed no terrain array or erosion equation. The marked F/R enclosed basin remains unwanted by the author's separate ruling, so H7, 600 steps, the LP sheet and GIS output remain **held**. The [preflight](LP_H7_PIT_TRACE_PREFLIGHT_2026-10-24.md), [saved-stage finding](LP_H7_SAVED_STAGE_ENGINE_TRACE_2026-10-24.md) and [physical plate](evidence/LP_H7_20261024/exact_carry_focus_five_h7_physical_comparison_v2.png) establish its scope.

## Reuse and change

**REUSE CHECK:** the code inventory, registry, latest LP handoff, Stage D v51, erosion v6/v7 and existing H7 saved-file assessor were inspected. Stage D v51 already owned tile checkpointing, report assembly, exact Carry window guards and raw-to-native resampling. Erosion v6 already computed per-step `new_interior_pits`; its math and output were left intact. The [parent-hash-pinned v52 patcher](../../v3_new_world/modeling/scripts/_s12_patchers/make_mountain_lem_v52.py) extended the [same Stage D producer](../../v3_new_world/modeling/scripts/l3_mountain_lem_v52.py) with repeated `--pit-trace-point ID:Y:X`, tile checkpoint/metadata rows and final report rows. The diagnostic samples engine heights through the existing return-to-native-grid path in working float32 precision. It supports all existing isotropic branch directions, with a trace-off null path. No separate runner, engine or H7 classifier was added.

The patcher required parent v51 SHA-256 `fe8ad5a951e1c6fb81619af03caadf840b2b6ef8ac326deeb1c6252853580c18`. Generated v52 SHA-256 is `2e458d58858b906efc1ee0ff68dbf4288a75983d2f8d3202d7e9a27458801d75`; patcher SHA-256 is `4fd6e34ffd76a3212c50623d3b0e2b78ff5b790db07cf77dfd1378c4fb3c0336`. Both have a REUSE CHECK header. AST/syntax compilation passed. A synthetic fixture proved the rows-up native sampler against Stage D's own inverse formula, five ordered rows across an interrupted two-step checkpoint and resume, and trace-on/off array identity. Stage C's selected Carry field and Stage D's old single/disjoint/composite review guards were not edited. The actual five-step trace-on result below independently proves array parity with v51; a separate full numerical trace-off rerun was not made in this cycle.

One patcher assembly issue was caught before generating v52: replacing repeated call sites one at a time would have re-targeted the first inserted site. It was corrected by a five-part positional split, and the generated file was then syntax-checked and inspected at all five growth branches. No terrain run or saved output was wasted.

## Exact run and verification

Input: `uplift_field_20261024_lp_h7_crop_v34/lp_uplift_field.npz`, 250,454,163 bytes, SHA-256 `69b937953063eae9d46687d47991fd92d37b1b8b16926556e2e6ea49144e4478`. Window: global y1592, x4400, 192×192. Five steps, one worker, D8, all v51 installed LP options (transient uplift, `--upl-t 2:25,3:12`, family roughness v2, plateau-hill fit, pass and lone flags, uplift headroom/peak fit, region kinds, hill headroom, guarded texture). The two sample IDs were passed as data: F y1646 x4542; R y1658 x4549. Python 3.13.9, NumPy 2.5.3, SciPy 1.18.1, Numba 0.67.0; 724,579,033,088 free bytes on C: before launch. No post-crash environment change was detected.

The fresh [v52 generation](../../v3_new_world/modeling/intermediates/rf1/mountain_lem_20261024_lp_h7_crop_pittrace_v52/report.json) and retained one-tile checkpoint completed. Reported tile time was 16.2 s versus v51's 10.3 s; producer total was 55.7 s versus v51's 48.6 s. That ~7.1 s increase includes the five diagnostic native-grid Gaussian samples. The run contains 13,228 growth-domain cells, five groups, one tile and five actual engine steps. Existing built-in gates exactly equal v51's ten green gate values; green remains a **stage-local** reading, not H7 acceptance. The inherited region-time warnings were also present in v51's five-step configuration; this window has zero cells under non-default region-kind bindings.

An independent process read and hashed all four generated arrays against v51: `lp_lem.npy` `52b13610fe11f52bf422a60515328baae07617a74eda110ad711cc31b96ee54f`; `lp_lem_domain.npy` `28155dda0d1b4fcdd0b9e15b9e85a2dbd4479b7516a312a55d22cb412afe0cd1`; `lp_lem_start.npy` `4d7e8e1753238e07de499ed9cdf0ee998a50b96a9ccfa64644593d42266976b1`; `lp_lem_raw.npy` `8bfe8c567e33fe36e165cff6939841946e37d360ad29adb2ae061c7213d83085`. Each file is **byte identical** to v51. The v52 report SHA-256 is `651e479ae8278efd4a962ecd695447d8243c3a1faaed63d475f7a1908894e474`; its tile checkpoint SHA-256 is `9eed84028118cb7411006223c3839fad1e21ef2acf81b55ce700f10852a32f25`. Output and recovery inputs remain on disk; no approved Carry tile was touched.

## Observed chronology and its limit

| Engine step | Engine new interior pit cells, whole tile | F height on native grid (m) | R height on native grid (m) |
|---:|---:|---:|---:|
| 1 | 88 | 1223.060181 | 935.941467 |
| 2 | 100 | 911.926208 | 835.257568 |
| 3 | 101 | 849.156494 | 819.316650 |
| 4 | 97 | 803.849976 | 801.128845 |
| 5 | 98 | 781.177490 | 806.006897 |

The final trace values equal the saved **raw** float32 elevations at those cells exactly. Erosion v6's `new_interior_pits_final` is also 98. The engine's count covers the whole resampled growth tile, relative to its initial local-minimum mask. It is **not** the H7 closed-cell count of 192 in the lone footprint or 7 in the two-cell ring, and it does not say when F or R first became enclosed. It shows that new local pit cells existed after the first engine step and persisted at step five. The saved H7 start/raw/final comparison already shows the footprint had no closed cell at the start and that fitting changed the raw footprint depth from 165.442 to 170.483 m. This trace does not isolate incision, sediment routing or diffusion as the cause, nor establish a physical remedy.

**Next bounded work:** instrument the same engine line at suboperator boundaries or save a narrowly bounded per-step diagnostic surface so F/R closure can be assigned to an operation, then compare artificial and natural controls and derive a physical correction with units. That proposed math change needs a separate OL-2 question round, measured cost and null/regression gates. The approved Carrand Carry remains the input. No blanket depression fill follows from these counts.

**§7 wall-clock spent:** approximately 21:16–21:21 MDT for patch, checks, one replay and readback; documentation followed.

**§7 compute and disk consumed:** one 55.7 s Stage D producer run plus seconds-scale syntax/synthetic/readback checks; seven generation files (~0.52 MB), one ~0.15 MB tile checkpoint, two code files and this record. The 250.45 MB field was reused, not rebuilt.

**§7 files added:** one patcher, one generated Stage D producer, seven bounded generation outputs, one checkpoint and this result record; existing author queue and preflight updated.

**§7 product value:** the exact Carry window now has a reproducible per-step terrain diagnosis with unchanged map arrays, narrowing the unwanted-basin repair before any continent spend.
