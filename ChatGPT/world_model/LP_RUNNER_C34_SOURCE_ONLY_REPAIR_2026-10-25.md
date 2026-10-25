# Held runner v25: C34 full-native source-only selection — 25 October 2026

**Author direction.** The author replied “re[aoir amd cpmtomie” to the maintainer's question whether to repair the existing runner and continue. I interpreted this as **“repair and continue”** in the context of that immediately preceding question. This record covers the code repair and safe checks only. The full 1,920-tile source import, terrain growth, acceptance and runner release remain held under the [feasibility preflight](LP_FULL_NATIVE_C34_FEASIBILITY_PREFLIGHT_2026-10-25.md) and operating law §2–3.

**REUSE CHECK.** Searched the installed code inventory and latest LP handoffs, `c1_s12_medium_chain_v20`–`v24`, its v24 hash-pinned patcher, C29/C34 and source-support v9/v13, and the 384-tile import/retry proof. The existing runner already owns tracked execution, complete records and native retained-source retry. The repair is a parent-pinned **v24→v25** extension of that line, built by `_s12_patchers/make_medium_chain_v25.py`; no second runner or importer was created.

## Exact change

- In the opt-in `--verified-native-source` branch only, select installed `l3_uplift_field_v34.py` in all four runner bindings: input signature check, Stage C dispatch, recovery preflight and command construction. C34's full-import path still calls the profile-pinned `l3_source_support_v9.py`; Stage C math and approved Carry arrays were not touched.
- Add `--stop-after C`. A selected native source **requires** this option, and C-only stop requires a selected native source. This keeps the current runner from continuing into its older D45 branch after source assembly. No Stage D option, equation or producer was changed.
- Keep `RUN_ENABLED=False`, `--retries 0`, the existing no-overwrite/retained-source recovery branch, provenance checks, `REVIEW_PENDING` structural completion and subsequent independent-acceptance hold. A real source run still cannot start through this runner version.

The patcher requires the exact v24 SHA-256 `8e5f2825e4d163dede3ddf23c4ae118efd9aab2230bdb7c36b44caed9ebc2403`, exact replacement counts, Python AST parse, fsynced temporary publication and final readback. Generated v25 SHA-256 is **`9f63dffdd5615eb827d110418d055eaf41cfcf70f5a99d06b85f8162922d976e`**. The patcher source and generated runner both have REUSE CHECK headers.

## Checks and limitations

| Check | Result |
|---|---|
| Parent hash, expected edit sites, v25 AST, fsync/readback | Passed during patcher execution. |
| Ordinary LP dry plan, v24 versus v25, `--stop-after D` | Both exit 0; all four plan lines **exactly equal**. This is a control-flow null-path proof, not a terrain-array proof. |
| Native source dry plan with `--stop-after C` | Exits 0; selects C34, then reports the source-only stop. No output or work directory created. |
| Same native command without `--dry` | Exits 1 at the unchanged `RUN_ENABLED=False` hard hold **before signatures or producer launch**. No output or work directory created. |
| Native source with D stop; C stop without native source | Both refuse before a stage plan; no producer can follow those incompatible choices. |

**Not qualified by these checks:** actual tracked C34 execution, the runner's retry branch after a partial multi-GB import, automatic relaunch after a host event, full-LP peak resource use, 50-field independent readback, or downstream terrain. The earlier v9 384-tile same-command restart is retained evidence for the importer function, not a claim about v25's live process path. The unknown NUL-write cause remains a G2 signal. A source import cannot be called complete from this code repair.

**Post-commit recovery audit — new G3 blocker.** Inspection of `c1_tracked_run_v2.py` shows that its successful-run snapshot treats both the new final Stage C generation and its sibling `_work_..._verified_native` scratch directory as new output directories. It writes `PROVENANCE.json` into **each**. By contrast, `l3_source_support_v9.prepare_verified_native_retry` allows only `field.bin` and `field.tmp.npz` in that scratch directory. If C34 finishes and tracked provenance is written but the process stops before the runner writes `COMPLETE.json`, the same-command retry reaches this conflicting scratch provenance and refuses. The tracked wrapper would also hash the full raw slab as a separate output, adding an unmeasured ≥11.66 GB read. The [earlier post-table fixture](evidence/native_source_retry_posttable_20261019_CHECK.json) passed with provenance in the *output* directory; it did not exercise this tracked-wrapper scratch case. This finding is derived from the installed code paths, **not yet reproduced on a bounded tracked fixture**. The v25 hold prevented it from affecting approved data. A proposed same-line tracker extension would exclude only the declared native scratch sibling from provenance publication while retaining it in the run ledger, then v26 would select that tracker only for the native source branch. Ordinary v2 tracking and the v25 selection proof would remain unchanged. Operating law §2.5 now-or-next-cycle choice is pending; no recovery code has been changed.

## Next bounded gate

Before any full-source launch, define an externally enforced wall/memory/disk contract from measured evidence, a tracked process and host-relaunch strategy on the existing runner line, and a separate-process 50-field readback. The proposed 64 GiB disk reservation in the feasibility preflight is a screen, not an adopted limit; peak private memory is still unknown. Verify runtime, source/profile hashes and fresh generation paths immediately before a later run. Then give the author the exact cost and failure recovery contract and obtain §2.3 points-exhausted confirmation. After a verified source-only import, Stage D plan-only on full context is a **separate** decision; no erosion or LP sheet acceptance follows from this repair.

**§7 wall-clock spent:** minutes of code inspection, patching, five dry/hold/refusal checks and readback; exact start not captured.

**§7 compute and disk consumed:** no terrain or source data generation; only code and record files written.

**§7 files added:** v25 patcher, generated held v25 runner, this record; decision queue updated.

**§7 product value:** the existing runner now has a bounded source-only C34 route with an unchanged ordinary path, reducing the chance of accidentally launching older terrain stages when preparing LP's reusable exact-Carry source.
