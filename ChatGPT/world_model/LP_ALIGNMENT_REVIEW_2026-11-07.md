# LP alignment review and fastest path to production - 7 November 2026

Status: review and plan only; no code, producer, control or evidence file was changed by this review. It aligns with the
[LP production integration plan](LP_PRODUCTION_INTEGRATION_PLAN_2026-11-07.md) and does not replace it or approve any
allowance. Review method: README review prompt; findings cited exactly; unverified items listed at the end.

## What was verified

- **The latest working code is already on GitHub.** All manifest candidates - `l3_source_support_v26`, `l3_uplift_field_v34`,
  `l3_mountain_lem_v63`, `l3_seam_grade_v15`, `l3_glacial_v12`, `l3_plains_stage_v126`, `l3_mountain_interiors_v14`,
  `l3_drainage_integrity_v14`, `l3_spike_grade_v1`, `l3_sea_cliff_collapse_v1`, `c1_terrain_routing_qa_v4`,
  `c1_dem_anchors_v8`, `run_pilot_v3` - are tracked and byte-identical to `origin/main` (afd06555). Nothing in the 25 m
  producer line needs to be "gotten onto" the repo; the gap is **binding and evidence**, not missing code.
- **Local suite on the actual working tree: 204/204 pass** (27.2 s). `production_readiness`: manifest valid,
  69 code identities checked, production **not ready** - the correct verdict: 11 blockers open, all 105 district
  subclass bindings unverified. CI at afd06555 is green on Windows and Ubuntu.
- **Runner-binding extraction** (`runner_bindings_v1.py` on runner v59 + manifest v1, alias `uplift=stageC`):

| Manifest stage | Candidate | Runner v59 actually binds | Status |
|---|---|---|---|
| controls | source_support **v26** | v26 | matched (stage id unaliased) |
| uplift | uplift_field **v34** | v34 (line 1475) | **matched** |
| mountain_carve | mountain_lem **v63** | v63 among options v63/62/61/45/44 (line 1502) | conditional option |
| seams | seam_grade **v15** | **v7** (line 1510) | mismatch |
| glacial | glacial **v12** | **v10** (line 1513) | mismatch |
| plains_fit | plains_stage **v126** | **v11** at stageF; `--fine-review` max **v95** (lines 1517, 1756) | mismatch |
| interiors | interiors **v14** | **v11** (lines 1533, 1540) | mismatch |
| spikes / sea_cliff / routing_qa | v1 / v1 / v4 | same files | matched (ids unaliased) |
| drainage | integrity **v14** | **v6** (line 1530) | mismatch |
| comparison | dem_anchors **v8** | - | **absent from runner** |
| gis_export | gis pilot **v3** | - | **absent from runner** |

  The manifest's own `runner_gap` block already records this and forbids an automatic largest-version switch.
  The `--fine-review` scope ladder selects plains v95/94/93/78/75/58 by approved scope string; v126 appears nowhere
  in the runner. The hold text (lines 72–76) still says **"250 m"**, superseded by the 1 November 25 m ruling.
- **Evidence closure is the weakest link.** The manifest's `reused_evidence` names the 7 Nov qualifications
  (soft-profile join, receiving-continuation readback), but 514 files under `evidence/LP_R04_20261025/` are untracked,
  plus 21 evidence dirs under `model_update_review_20261009/`, 339 hash-store files (`code_store`/`source_store`),
  527 `_scratch` files and the 6 Carrand postpass tools (of which `prepare_…verified_v1`==`v2` and `verify_…v1`==`v2`
  are byte-identical pairs - the owner should confirm which is final before committing).
- **Governing records are newer locally than on GitHub**: 13 modified files (decision queue, state manifest, ODS,
  RUN_LEDGER +62 lines, 2,505 insertions) are uncommitted, so the committed plan's allowance accounting cannot be
  reconciled from the clone.
- Newer-than-candidate files exist with no recorded status: `l3_uplift_field_v35`, `l3_mountain_lem_v64`
  (and `l3_mountain_lem_v42` is absent from the sequence). They must be classified, not adopted by suffix.

## Fastest path to full LP terrain + hydrology production

The integration plan's five steps remain the spine. This orders the concrete repairs in front of them and names owners.
Phases 0–1 run in parallel; nothing below authorizes a terrain launch.

**Phase 0 - make the repo the single source of truth (hours; no science, no author review needed beyond D01/D08 confirmations).**
1. Author/Codex commits the 13 modified governing records and pushes the ODS LFS object (audit D01).
2. Commit the replay-relevant local evidence: the LP_R04 7-Nov qualification records the manifest cites, the 21
   model_update_review evidence dirs, the recovery `driver_at_failure.py` (D10), the hash stores after
   filename==SHA-256 verification (D07), and the postpass tools after the owner resolves the identical v1/v2 pairs
   (D09). Follow D22: replay-relevant JSON < 10 MB into Git; large arrays stay local, hash-bound.
3. Fast-forward the local checkout to afd06555 (MODELS.md only).
4. Classify `_scratch` per D08 and record v35/v64/missing-v42 status in the work record (one line each:
   candidate / probe / withdrawn).

**Phase 1 - coverage binding (plan step 1; 30 min owned execution; the first author-facing product).**
Map the 105 legacy instances to current subclasses and authored controls; bind 6–12 qualified references per affected
subclass from the approved banks; report uncovered subclasses and exact authored overlaps **before** anything launches.
Sonnet runner work from a written runbook; the integrator reviews.

**Phase 2 - chain integration (plan step 2; 60 min owned execution; the core code change).**
One new runner version (v60 - v59 stays byte-identical as the record) that:
- binds the manifest candidates per stage (seam v15, glacial v12, plains v126, interiors v14, integrity v14) behind
  explicit flags with **bit-exact null paths** to the v59 behavior, per producer swap, proven on windows;
- adds the two missing stages (comparison = dem_anchors v8; gis_export = pilot v3) as post-stages;
- reads spacing and hold wording from the manifest (`land_spacing_m`), retiring the hard-coded 250 m text;
- ships with **manifest v2**: stored stage-alias map + `runner_binding` block so the extractor reports zero
  unresolved stages, plus the environment lock (D11/D13); v1 stays immutable; CI points at v2 only after validation;
- extends the suite with the diagnosed defects as fixtures: the last-diffusion pit lifecycle, the floor repairs,
  before/after hydrology checks around every height-changing stage.
Builder work on Sonnet in scratch per R118; integrator promotes; no Opus without the author's per-task yes.

**Phase 3 - measured work units (plan steps 3–4; 180 min owned).** Select ≤6 complete LP units across distinct code
paths with ≥1 shared fitting/drainage interface; run the **first unit alone**, validate the 30-min/unit forecast from
its real timing and peak memory, take the author's field review, then the rest. Two diagnosed retries maximum;
failures preserved and charged.

**Phase 4 - independent closure (plan step 5; 90 min owned).** Saved-array readback (not producer self-reports),
whole-unit and shared-interface drainage accounting of every positive branch, authored-obligation and repetition
checks, 25 m GIS export readback with sample-centre/datum/CRS verification, interrupted/resumed identity, and the
coverage matrix (passed / blocked / untested). Then the release dossier for the author.

**Pending author decisions (unchanged from the plan):** the 8 h / 8-attempt / 12-layout allowance under Operating Law
§8; evidence-commit scope confirmation (D22); D08 scratch disposition; and any concrete authored-feature overlap the
coverage pass uncovers. Earth-gap reconstruction and temporary-course perfection remain stopped. Green CI and green
bindings are code verification, not terrain acceptance.

## Not verified by this review

Producer internals (v15/v12/v126/v14/v63) were not line-reviewed; evidence folder contents were matched by name and
manifest citation, not re-parsed; no terrain was executed; the repair-plan grep used exact version tokens and could
miss paraphrased mentions; the concurrent Codex worktree was not entered.
