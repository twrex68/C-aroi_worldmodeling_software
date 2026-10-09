# Author ruling R140 (2026-10-06): the districts accepted pending the comb/ring fixes; Kethara's northernmost lake is a BAY (5 km channel at the narrowest neck); the other KE lakes drain by terrain grade; KT gets visible secondaries/tertiaries and a proper re-carve; everything proposed returns fresh

Recorded by the integrator (S13 continuation, the post-crash follow-up session). Chain: … R138 → R139 → **R140**.
Source: the author's reply in session 2026-10-06, on the district confirmation plates (the standing per-district
"carve this in the pilot?" question from the R134/R135 deliveries).

## The author, verbatim

> *"for r138, the districts look good with the exception of still needing the fixes for artificial
> combining/patterns and inset mountains with rings. for kethara that northernmost lake is supposed to be a bay,
> carve a 5km channel in the narrowest land point. the other lakes have drainage to the nearest shore that the
> terrain grade indicates logically. KT you didn't add secondaries or tertiaries. and it appears lightly and
> illogically carved based on my markings. Show all proposed fresh for review."*

## R140-1 — the district compositions are accepted, conditional on the standing artifact fixes

- **"The districts look good"**: the five fjord-district compositions (`-b1` controls: ET, KE, AU-F1/2/3, LP, KT)
  are accepted as designs, **except** that the terrain they are judged on must carry:
  1. **the artificial combing/pattern fixes** — the medium-update combing scope (R120-2; the installed
     comb-repair producers: Stage C v23's texture machinery, driver `--fit-texture-preserve --ftp-guard`, now
     carried forward in the S13 producer line), and
  2. **the inset-mountains-with-rings fix** — defect **D47** (R129), fixed at source by Stage C **v25** + seam
     **v7** + driver **v43** (installed, null-proven, window-proven on the author's named sites 2026-10-06).
- *(impl)* Both fix sets are INSTALLED and apply when the sheets REBUILD; the confirmation plates were rendered on
  the F80 baselines, which predate them and still show the artifacts. No further code is owed for this item; the
  evidence the fixes work is `builder_V25PROOF`'s window plates (archived) and the fixes land visibly at the
  pilot/rebuild. The acceptance is recorded as conditional on that landing.

## R140-2 — Kethara's northernmost lake is a BAY

- **The northernmost Kethara lake is sea-connected: a channel is carved at the narrowest land point, 5 km.**
- *(impl)* Like the R135-3 clear-sea boxes, this is a **chain-input land/water-mask directive** recorded on the
  KE control (`r140_bay_channel`), never hand-carved into a preview: the lake's class becomes bay (sea-connected
  salt water at sea level), the channel crosses the narrowest land neck between the lake and the open sea.
  **[impl reading, flagged for an easy veto: "5 km" is read as the channel's WIDTH, crossing at the narrowest
  neck; the neck's measured length is reported on the review plate.]** Channel depth takes the fjord rule's
  treatment (R117-1 as amended by R136-2) [PROPOSED], shown on the plate. The lake's R12 interior-lake level
  semantics end (it sits at sea level); any R134 drainage-fjord pick serving THIS lake becomes moot and is
  reported.

## R140-3 — the other Kethara lakes drain by terrain grade

- **Every other KE lake gets drainage to the nearest shore that the terrain grade logically indicates.**
- *(impl)* This extends R134's 2-pick scheme to ALL lakes: for each remaining lake, the system routes a drainage
  valley from the lake along the descending terrain to the nearest logically-reachable shore (least-cost on the
  baseline surface, natural meander per R25-4), recorded as control features and shown per lake on the review
  plate. R134's two kept drainage fjords (KE_trunk_354 → lake 1, KE_trunk_573 → lake 3) remain the drainage
  routes for their lakes where they are what the grade indicates (reported per lake; the bay lake drops out).

## R140-4 — Kal Torith's subordinate structure must actually show

- The author: **"KT you didn't add secondaries or tertiaries."**
- **Fact-check (the integrator, against the staged control):** `control_KTF-b1_full.json` DOES carry
  2,304 authored strokes + **630 generated secondaries + 1,611 generated tertiaries**. The author's read is
  therefore evidence the delivered result is inadequate in effect: the ×3.3 sparseness multiplier (R135's
  flagged judgment call, never confirmed), the generated features' short lengths, their rendering on the
  confirmation plate, the sampled carve, or all four, leave them invisible.
- *(impl)* Diagnose which (density / length / plate rendering / carve), then regenerate at visible density —
  **[PROPOSED] a density decision panel at ×2.5 / ×1.5 / ×1.0 (the LP band) on the same KT window so the author
  picks by eye**, with the per-stroke branching-vs-length table (R136-1(3)) beside it.

## R140-5 — Kal Torith is carved too lightly and illogically against the markings

- The author: KT **"appears lightly and illogically carved based on my markings."**
- *(impl)* The KT carve previews ran through glacial **v7**, which (a) could not reach authored mouth depths in
  the shore zone and (b) used the below-local-upland datum — both fixed in **v9** (installed 2026-10-06). The
  re-carve runs exhaustively on v9 with the R136-2 depth contract (receiving-water datum, junction inheritance,
  100–125 m correlated mouths), and the review plate carries before/after long-profiles and a carve-vs-markings
  overlay so "lightly and illogically" is answerable panel by panel. Any residual placement disagreement with
  the author's strokes is diagnosed against the registered ink, not guessed.

## R140-6 — everything proposed returns fresh

- **"Show all proposed fresh for review":** every change above returns on NEW review plates (the KE plate with
  the bay channel + all lake drainages on visible lakes; the KT plates with visible subordinates, the density
  panel, and the re-carve evidence) before anything feeds the pilot. ET/AU-F1/F2/F3 and LP carry no new
  proposals from this ruling (LP's R138/R139 falls-and-raise round is already in flight and returns its own
  updated schematic); their standing plates remain the record unless the author asks for re-renders.

## Delivered (2026-10-06 night, the KE/KT builder; integrator hash-verified and STAGED; one plate in a fix round)

- **R140-2 (the bay):** the northernmost KE lake IS R134's lake 1. The narrowest neck: **crossing length
  3.865 km** (anisotropic Dijkstra over land cells); channel **width 5.0 km** (the flagged reading), depth
  **100 m below sea level [PROPOSED]** uniform (both ends open water, no inland head to backgrade toward).
  Recorded as the record-only chain-input `r140_bay_channel` (the clear-sea convention). **KE_trunk_354 (R143's
  accepted lake-1 pick) becomes a FJORD ARM meeting the bay** — reported, one additive field, byte-verbatim
  geometry; its trimmed stub already sits almost exactly on the computed neck. Flag: the partition producer's
  internal `lake_bodies` numbering collides with R134's window-local lake ids (same lakes, different numbers) —
  noted once in the control.
- **R140-3 (the drainages):** lakes 2/4/5/6 routed by least-cost descending paths — 376.5 / 6.6 / 1,449.6 /
  2,042.1 km. **Lakes 5 and 6's routes are genuinely long new topology (route/straight-line 1.5–1.6), flagged
  for the author's eye.** KE_trunk_573 stays lake 3's drainage (R143, unchanged).
- **R140-4 diagnosis — the author's "you didn't add secondaries or tertiaries" traced to TWO CODE BUGS plus two
  calibration effects:** (1) the confirmation-plate renderer had NO draw branch for tier `generated_tertiary` —
  all 1,611 tertiaries (72% of generated content) were never drawn on any plate; (2) the carve-sample selector
  only accepted features joining a TRUNK id, so no tertiary was ever carve-sampled; (3) the ×3.3 flat sparseness
  and (4) short Norway-median lengths at 1 px on a grey hillshade. **R141 regeneration (on the fjord-regions
  producer's own spine axis): secondaries 630 → 1,458, tertiaries 1,611 → 5,644**, zones 23/45/23 trunks,
  realized curve inside the ruled bands.
- **R145 applied to KT:** all 91 trunk mouths recomputed on trunk-length rank, propagated through all 2,213
  authored branches; machine-verified diff — every authored change confined to the depth/width/station keys,
  0 unexpected changes.
- **R140-5 (the re-carve): placement is EXONERATED** — the carve-vs-markings overlay shows the processed
  geometry tracking the raw ink tightly everywhere, so "lightly and illogically carved" is the v7 depth
  mechanism (shore-zone exclusion + wrong datum), already fixed in glacial v9. **The executed re-carve is OWED,
  blocked by an environment regression** (next bullet): at the prior measured ~10.7 s/run, KT's post-R141
  9,406 features ≈ **28 h single-threaded** — to run as a tracked, checkpointed chain once the environment is
  restored.
- **Builder addendum — ONE real v9 carve executed (KT_trunk_3, under the shim, 9m32s; a ~53× no-JIT slowdown
  confirming the exhaustive set is impractical without the real environment):** the engine does real work
  (~90–100 m of mid-valley deepening), the datum ran in receiving mode, BUT **the mouth station achieved
  −45.5 m against the −100 m design target under the DEFAULT `mouth_admit_margin_m=5`** — a live, quantified
  instance of exactly the open knob R136's v9 record flagged ("5 m too tight for cliff-ringed edges"). The knob
  pick is therefore not cosmetic: it decides whether authored mouth depths are reached on KT. Evidence plate
  staged: `PLATE_KT_trunk3_real_carve_profile.png` (97bb05ec…). The builder also extended the carve-lib feature
  export (`datum`/`receiving_level_m`) so v9's absolute-datum mode engages — carried in its workspace, to be
  reviewed/promoted with the re-carve chain.
- **ENVIRONMENT REGRESSION (integrator-verified, not the builder's claim alone): the production Python
  (`AppData\Local\Programs\Python\Python313`, the interpreter in every tracked run's PROVENANCE) lost numpy,
  scipy, numba, llvmlite and PIL from its site-packages in the crash/reinstall event** — the Oct 4 provenance
  records numpy 2.5.3 / scipy 1.18.1 / numba 0.67.0 / PIL 12.3.0 present; today all import-fail and their
  directories are gone (matplotlib's survives). No Python on the machine now has numba. The builder worked
  around it for RENDERING ONLY with a disclosed in-process identity-decorator shim (nothing installed, no
  site-packages touched; `PYTHONPATH` prepend per subprocess) and proved v9 runs under it (a no-control KT
  window run, all five gates true) — but un-JIT'd carve runs are not viable. **Restoring the R24-approved
  packages needs the author's install go (R15-11/R119-2).**
- **STAGED** in `S13_compositions/`: `control_KEF-b1_full.json` = r140 (2e2ee635…; prior staged kept as
  `_PRE_R140`, fde111c4…), `control_KTF-b1_full.json` = r141+R145 (558b61ab…; prior kept as `_PRE_R141`,
  00190d2e…), `diff_report_KE.json`, `diff_report_KT.json`, `PLATE_KT_r141_subordinates.png` (207dee1d…),
  `PLATE_KT_markings_overlay.png` (167db0a2…), `PLATE_KE_r140_confirmation.png` (**the corrected render,
  d49df043…** — the first version ran lakes 5/6 and their routes off the map frame; the fix round also added the
  bay-channel zoom inset and fixed the locator line, and **surfaced + fixed a real labeling bug: computing the
  R134 lake numbering over the expanded display box silently renumbered the lakes** — the labeling is now pinned
  to R134's original control window so the ruled "lake 1/3" identities are stable; all six lakes verified 1–6).
- Builder deliverables and scripts in the follow-up session's workspace `s13_ke_kt_work/`; pristine backups
  byte-verified against the staged sources.
