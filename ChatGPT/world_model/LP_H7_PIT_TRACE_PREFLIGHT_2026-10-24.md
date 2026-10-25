# LP H7 bounded pit-trace preflight — 24 October 2026 MDT

**Authority and limit.** The author ruled verbatim, “No enclosed basin intended (recommended),” for the two marked closed lows of the complete Carry lone at LP 61.15°N, 72.34°E. The [saved-stage/engine trace](LP_H7_SAVED_STAGE_ENGINE_TRACE_2026-10-24.md), [physical plate](evidence/LP_H7_20261024/exact_carry_focus_five_h7_physical_comparison_v2.png) and [plate manifest](evidence/LP_H7_20261024/exact_carry_focus_five_h7_plate_manifest_v1.json) bind the exact source and the finding. This plan is for **diagnostic code and one bounded five-step replay**, not a terrain-math repair, 600-step qualification, full LP sheet or GIS generation. Under adopted operating law §2.3, the author replied verbatim, **“Yes, points exhausted (recommended).”** The bounded cycle is confirmed; no other launch is released.

## REUSE CHECK and selected change

The code inventory, generation registry, latest LP handoff, [Stage D v51](../../v3_new_world/modeling/scripts/l3_mountain_lem_v51.py), its parent-pinned patcher, [erosion v7](../../v3_new_world/modeling/scripts/cearoi_erosion_v7.py) and [erosion v6](../../v3_new_world/modeling/scripts/cearoi_erosion_v6.py) were checked. Stage D already owns the run, tile ledger and resume checkpoint; it can be extended in the same producer line. Erosion v6 already computes `new_interior_pits` per step and `new_interior_pits_final`; it need not be reimplemented. H7 v4 already measures full-feature closed depressions on saved arrays. No new runner, engine tree, depression solver or separate H7 assessor is needed.

Generate Stage D v52 from the exact v51 parent hash through one patcher. Add an **opt-in report-only** diagnostic argument that records each engine step's existing new-pit count and the saved heights at the two global F/R sample cells; accept sample points through an argument or JSON data file, never hardcoded in the producer. Preserve those values across ordinary chunking and checkpoint resume, using the current work directory and signature rather than a new harness. Keep the diagnostic off by default, with v52's null path bit-exact to v51. The option must not alter `z64`, erosion parameters, flow receivers, seed, masks, Carrand source values or the existing acceptance gate. The optional trace is a diagnosis of *when* pits form, not a proof of which physical suboperator creates them; a further engine-level observation may be needed before a math repair.

## Bounded qualification and stop rules

1. Verify the v51 parent hash, header REUSE CHECK, syntax and old single/disjoint/exact-composite review guards. Prove the flag-off null path on a saved small case with byte-equal arrays and gate semantics. Exercise the diagnostic path's one-chunk and resumed-chunk report merge on synthetic fixtures; if the resume schema cannot preserve it without changing old-path bytes, stop and redesign before an LP run.
2. Reuse the verified 250,454,163-byte Stage C field for **only** global y1592, x4400, h192, w192. Run v52 with the same installed LP flags, one worker, five steps and two diagnostic points: F y1646 x4542, R y1658 x4549. Write a fresh generation; preserve v51 and the full-native Carry untouched. The run is diagnostic despite the known H7 G2 anomaly, and may proceed only after explicit §2.3 confirmation for this bounded exception. Do not queue 600 steps.
3. Independently hash and read back start/raw/final/domain, the field identity and trace; require bit-exact v51 terrain arrays and unchanged existing gates. Compare the trace's final F/R values with saved-array values and its pit chronology with H7's pre-model/raw/fitted measurements. A numerical mismatch, source identity mismatch, partial completion, missing pit trace or another unanticipated anomaly stops the cycle. Never mark the run accepted from directory existence or green stage-local gates.
4. Inspect the physically scaled before/after crop. Then prepare a separate source-backed mathematical repair proposal for the responsible stage and representative natural/artificial controls. No blanket fill or broad threshold relaxation follows from this trace.

## §3 preflight

**G1 cost structure.** The exact v51 run took 48.6 s total, including one 10.3 s tile job, so about 38.3 s was field/driver setup and output overhead at this window. The field's 86.554 s construction is already paid and must not repeat. One v52 replay should be on the order of one measured 48.6 s run plus instrumentation overhead; the latter is unmeasured, so time the first bounded run and stop rather than extrapolating. A wrong premise wastes one small diagnostic generation and minutes, not a continent build. No batch is planned.

**G2 anomaly.** The 170.483 m footprint and 63.614 m ring finding remains a blocker for 600 steps and LP production. This one five-step replay is solely to measure its creation and requires the author's explicit bounded-cycle confirmation. New anomalies stop immediately.

**G3 recovery.** The prior five-step run produced only ~0.5 MB across seven outputs; the source field and all v51 arrays are retained and hash-bound. Use a fresh tag and work folder; if interrupted or write verification fails, retain partials, verify the source and relaunch under a new generation or the installed resumable path. Do not delete sole inputs. Checkpoint behavior is tested as a code-path regression, although this five-step single tile normally finishes within one chunk.

**G4 file estimate.** One patcher, one generated producer, one preflight/result record, one small trace report and the usual seven Stage D outputs imply roughly 11–13 new files, no agents and less than one hour of measured compute. The author still reviews this written plan because §2.3 applies even below G4 thresholds.

**G5 environment.** Before any run, check the configured `C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe`, NumPy/SciPy/Numba imports and version identities, available disk and exact saved source hashes. If a host event occurred, repeat the full G5 preflight and relaunch-path check.

**G6 completion.** Only a hashed, independently read back trace and byte-equal terrain arrays count. Neither the report-only trace nor a green Stage D gate is scientific H7 acceptance.

**What remains after this cycle:** identify the suboperator or post-fit mechanism responsible for the authored-unwanted lows, formulate a physical correction with units and natural-reference calibration, qualify it on bounded windows, then revisit the separate full-duration and full-sheet gates. The approved Carry is the retained input throughout.

**§7 wall-clock spent:** approximately 21:14–21:16 MDT to bind the author reply, inspect the reused code path and prepare this plan.

**§7 compute and disk consumed:** read-only source/document inspection; no new producer or terrain run, one small plan file.

**§7 files added:** this plan; the author queue and engine trace updated with the verbatim answer.

**§7 product value:** the next code change has a fixed, one-window diagnostic purpose and a source-preserving route to determine why an unintended LP basin appears.
