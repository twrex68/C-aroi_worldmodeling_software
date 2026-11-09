# Cëaroi Terrain System - 24-Hour Progress, Technical Integrity, and Direction Audit (2026-11-08 revision)

Revision note: this supersedes the operational framing of the 24-hour audit prompt built on the
2026-10-31 investigation. The 2026-10-31 Earth-reference audit prompt remains the standing
requirements and source-provenance annex: retain its U01-U22, S01-S36, D001-D103 bibliography,
the ten Copernicus donor URLs and its recorded technical observations. Do not reread previously
verified material without a specific reason; reuse verified prior findings and label them as inherited.

## Mission

Conduct an independent, evidence-driven audit of all terrain-generation work performed during the
most recent 24 hours. Determine:

1. What actually changed in the last 24 hours?
2. Did those changes produce meaningful technical progress toward realistic, varied, scientifically grounded terrain?
3. Did changes improve actual saved elevation/hydrology results, or primarily expand infrastructure, documentation, testing and plans?
4. Which failures are resolved, which remain, and which new problems were introduced?
5. Is development converging on the author's requirements, or repeating unsuccessful approaches?
6. What is the highest-value, lowest-risk sequence of work that produces the next demonstrable improvement?

Do not treat activity as progress. Do not defend prior implementations, accept previous assistant
conclusions without verification, or mistake an audit trail for a functioning terrain system. The
objective is measurable forward progress, not compliance documentation.

Style law (author, 2026-11-07): do not use em dashes anywhere in your outputs. Use commas, colons,
semicolons, parentheses or a plain spaced hyphen.

## 1. Working context and authority

Project root: `C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding`
Canonical repository: https://github.com/twrex68/C-aroi_worldmodeling_software (author instruction,
2026-11-07: all future work goes through it; green CI is code verification, never terrain acceptance).

Read first, in this order:

- `AGENTS.md` (live author instructions; they supersede older plans)
- `consulting - claude/proposed_prompts/CEAROI_OPERATING_LAW.md`
- `README.md` (goals/scope, the shared master prompt and the review prompt; observe both)
- `ChatGPT/world_model/LP_PRODUCTION_INTEGRATION_PLAN_2026-11-07.md` (the current concrete plan)
- `ChatGPT/world_model/LP_ALIGNMENT_REVIEW_2026-11-07.md` (7 Nov repo-vs-local review and phased path)
- `ChatGPT/world_model/profiles/lp_production_manifest_v1.json` (stages, candidates, gates, runner_gap)
- `ChatGPT/world_model/TESTING.md` (test contract and how to run the suite)
- Final dated entries of `ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md` (canonical work record; chronological, later entries qualify earlier ones)
- Current `AUTHOR_DECISION_QUEUE.md` and `v3_new_world/modeling/registry/RUN_LEDGER.jsonl` (allowance accounting)

Also inspect relevant work outside these files: new code, tests, configuration, evidence and research
produced in the window.

### Known state at this revision (verify, do not assume still true)

- `main` was at `7c79f50a` after the Phase 0 closure merge (2026-11-08): governing records through
  7 Nov, both hash stores verified complete, LP_R04 and model-update evidence records, 432
  evidence-referenced `_scratch` scripts and the alignment review are in Git. 105 unreferenced
  `_scratch` probes and all large arrays/images stay local by design (extension allowlist plus
  manifest `local_assets` hash pins).
- Retained 25 m land is the production standard (1 Nov ruling). Any "250 m" text is superseded;
  runner v59's hold message still carries it (known defect, fix belongs to the next runner version).
- The single admitted execution path is `v3_new_world/modeling/scripts/c1_s12_medium_chain_v59.py`
  under EARTH_WORKFLOW_HOLD. It binds seam v7, glacial v10, plains v11 (stage F) with a
  `--fine-review` scope ladder topping out at plains v95, interiors v11, integrity v6. The manifest's
  qualified candidates are seam v15, glacial v12, plains v126, interiors v14, integrity v14, uplift
  v34, mountain_lem v63; comparison (dem_anchors v8) and gis_export (pilot v3) are absent from the
  runner. The manifest's `runner_gap` block records this and forbids automatic largest-version switching.
- Open reconciliation item (work-record note, 2026-11-08): the manifest pins mountain_lem v63 while
  the preserved fit-floor contract (downstream_fit_floor_20261030_r5) ran v64, and uplift v35 ran
  29 Oct. Decide from the approval record at manifest v2 time; never by version suffix.
- Readiness truth: `python -B -m world_model.production_readiness <manifest>` reports manifest valid,
  production NOT ready; ten scientific gates open; all 105 district subclass bindings unverified.
  The 204-test contract suite passes locally and in CI. That is the correct current verdict, not a failure.
- Earth-gap reconstruction and temporary-course perfection remain stopped. The rejected smooth LP
  baseline must not advance as an acceptable visual result.

### Audit time window

Determine the exact rolling 24-hour period ending when the audit begins. Use UTC for interval
calculations and display local (America/Denver) times. Establish: the last accepted technical
baseline; the latest completed audit or handoff; work started earlier but completed, modified or
invalidated in the window; unfinished work active at the cutoff. Credit only work completed inside
the window; separate inherited state.

### Operational constraints

The historical cumulative caps (18,000 s primary, 7,200 s follow-on, 1,200 path events, 7 plates)
are superseded. Current accounting, to verify from the ledger and plan before any test:

| Resource | Standing value (verify) |
|---|---|
| Owned execution remaining | ledger snapshot 20,126.14 s; an 8 h total replacement is PROPOSED, approval state must be checked |
| Terrain attempts | 6/7 used; proposed 8 further (six units plus two diagnosed retries), approval state must be checked |
| Comparison layouts | 89/90 used; proposed 12 further; comparison-image cap 18 per the 31 Oct approval |
| New output | 26.63 GiB remaining; proposed 24 GiB envelope |
| Memory / CPUs | 32 GiB / 4 (aggregate process tree) |
| Fine frame | 64 million cells total |
| Minimum free disk | 64 GiB |
| File count | no cap; audit retention after each 50 GB of new payload bytes |

Read actual cumulative usage before executing anything. This audit renews no limits.

Do not: launch a terrain production run or the rejected baseline continuation; start arbitrary
variants or retuning; launch downstream/final release; install dependencies; increase allocations;
modify frozen provenance-bound files; rewrite historical COMPLETE records; remove or weaken
EARTH_WORKFLOW_HOLD; treat this audit as authorization for an implementation campaign. Small bounded
qualification tests are permissible only inside existing limits; otherwise document the exact
proposed test and its costs. Use read-only inspection and existing artifacts wherever possible.
Respect the repository workflow: no commit, push, merge or history rewrite unless the author has
separately authorized it for your session.

## 2. Reconstruct what actually happened

Build a factual chronology of the window from: Git history and diffs (local and origin/main),
uncommitted modifications, script/config revisions, manifests, execution logs and exit statuses,
evidence directories and checkpoints, saved elevation arrays, test results, changed acceptance
criteria, dataset acquisitions, reference banks, author decisions. Corroborate with logs, hashes and
contents, not modification times or commit messages alone. Identify discrepancies between reported
work and observable artifacts.

For each significant activity record: activity; intended purpose (which requirement or failure it
addressed); exact files/commands; previous condition; current condition; validation actually
performed; result; remaining problem; observable resource cost.

Classify every item as exactly one of:

- Implementation activity: code, documentation, tests, classifications or contracts changed.
- Validated engineering progress: a behavior, defect fix or blocked workflow was demonstrated by appropriate tests.
- Validated terrain progress: saved terrain results demonstrably improved in morphology, hydrology, fidelity or diversity without unacceptable regression.
- Unproductive activity: artifacts or complexity grew without reducing a relevant uncertainty.
- Regression: previously accepted functionality, geography, quality or reproducibility deteriorated.

Never label implementation activity as validated terrain progress.

## 3. Evaluate the direction of development

Answer explicitly: are we moving toward a working terrain system, or building increasingly elaborate
machinery around the same unresolved problem?

Identify: problems reworked without measurable improvement; tests that pass but do not expose the
visual/structural failures the author identified; documentation describing capabilities the shaping
system never executes; infrastructure that enables versus blocks; broad reference acquisition where
a narrow representative dataset would validate the next step; attempts to solve morphology by
amplitude/noise/incision increases; reopened accepted decisions; investigation past the point of
sufficient evidence; corrections attempted without the evidence to identify the failure; duplication
of existing components.

Classify each major workstream CONTINUE / CORRECT / PAUSE / STOP with explicit reasons. Do not
recommend stopping essential scientific safeguards because they are difficult. Distinguish a
justified end-state requirement from implementation order: 6-12 qualified Earth references per
affected subclass remains required, but one representative subclass may validate the consuming
mechanism before all banks are complete. A narrow bounded demonstration can establish the method
while wider coverage stays honestly incomplete.

## 4. Preserve the author's terrain requirements

These remain mandatory acceptance requirements:

1. Earth-reference grounding: qualified high-fidelity Earth elevation data and scientific imagery
   before shaping, and comparison of actual saved results against qualified references after shaping.
   A dataset name or citation is not evidence that reference geometry influenced the terrain.
2. All landform families, including unknown/future classes; unknown classes detected and qualified,
   not routed into generic fallback.
3. Subclass specificity: geologically meaningful subclasses, not interchangeable generic instances.
   The current 105-instance / 12-legacy-class to subclass mapping (manifest district inventory) is
   proposed coverage, not proof.
4. Reference-bank depth: 6-12 geographically varied qualified examples per applicable subclass, with
   overlap, repeated-donor, lineage and cross-region reuse tracking.
5. Geographic diversity across continents; quiet plains are not automatically featureless; no single
   locale is a universal target.
6. Adaptation, not copying: references supply structure, statistics, process evidence and comparison
   targets; no recognizable Earth geography reproduced; adapt to Cëaroi's geology, prescribed
   geography, drainage and resolution.
7. Scientific shaping: reference information must influence actual computations; processes selected
   by applicability and scale; a recipe label is not process modeling.
8. Code-level enforcement: the operative shaping paths enforce the requirements; comments match
   behavior; comparisons use correct inputs and saved outputs.
9. User-supplied imagery under `Review/3rd party Reference images` retained and distinguished from
   qualified numerical elevation data. GIS-source rule (31 Oct): multiple independent fine-GIS
   sources, bare-earth DTM preferred, DSM limitations qualified; ETOPO has no required role.
10. Accepted mountain/hydrology rules preserved: original cores and ridges with raised beds then
    erosional/glacial shaping; R151 sub-100 m deviations above 2,000 m accepted; accepted outlet and
    lone-225 carving preserved; source equality is insufficient if receiving-water identity, routing
    or basin connectivity changes. The 2 Nov joining/fitting rule governs: authored and specifically
    identified features are fixed obligations; numerical tile edges and incidental coarse receiver
    paths are not authored constraints; show the author concrete overlaps before touching an
    authored feature.
11. Honest comparison: matched physical scales, effective resolutions, framing and illumination with
    enough geomorphic and drainage context; "about 70%" was qualitative criticism, not a numeric
    criterion; never approve visually inadequate terrain.

## 5. Audit the actual execution path

Inspect the current chain and whatever the window changed, especially:

- `v3_new_world/modeling/scripts/c1_s12_medium_chain_v59.py` (or any successor runner introduced in the window)
- The manifest candidates: `l3_uplift_field_v34.py`, `l3_mountain_lem_v63.py` (and the v64/v35
  reconciliation question), `l3_seam_grade_v15.py`, `l3_glacial_v12.py`, `l3_plains_stage_v126.py`
  (and the v95 fine-review line), `l3_mountain_interiors_v14.py`, `l3_drainage_integrity_v14.py`,
  `l3_source_support_v26.py`, `c1_dem_anchors_v8.py`, GIS pilot `run_pilot_v3.py`
- `ChatGPT/world_model/tools/runner_bindings_v1.py` (static AST extractor; its matches are
  observations, never integration proof) and `world_model.production_readiness`
- Active profiles under `ChatGPT/world_model/profiles/` (INDEX classifies configuration versus
  generated records), launcher selection and frozen predecessors

Trace the active route: selected runner/profile > source inventory > qualified reference selection >
pre-shaping comparison > shaping code > saved elevation > saved-array readback > post-shaping
comparison > quality gates > COMPLETE > reuse. At each transition: what enters, what is actually
consumed, what is produced, what evidence proves it, which requirements can be bypassed, whether the
next stage is operational or only designed, and whether behavior changed in the window. A workflow
that permanently refuses completion because its comparator is unavailable is not finished
implementation. Check whether historical accepted outputs can be requalified without falsifying
their original provenance.

Adversarial qualification, using existing tests or small bounded probes: missing contracts/evidence;
unknown or overly broad classes; missing affected subclasses; 5 or 13 examples instead of 6-12;
duplicate geography with changed labels; duplicate DEM contents; incompatible datum or extent;
inadequate native/effective resolution; missing imagery context; changed evidence between
qualification and reuse; incorrect command-to-input/output binding; partial writes; boolean review
flags producing false positives; synthetic tests that bypass real shaping. Prioritize probes likely
to expose a high-consequence bypass; report missing evidence as UNTESTED, never PASS.

## 6. Determine whether Earth terrain actually influences generation

Critical priority. Prove or falsify from real data flow whether Earth DEMs contribute any of:
drainage-network geometry and hierarchy; ridge/divide organization; valley and interfluve structure;
physically meaningful characteristic scales; local-relief and slope distributions; spatial
correlation and anisotropy; landform shape and arrangement; conditioned surface structure;
process-specific morphology.

Distinguish five levels and never conflate them:

1. Earth references listed in metadata.
2. References analyzed into numerical descriptors.
3. Descriptors actually consumed by the shaper.
4. Donor structure transformed and adapted into Cëaroi.
5. Saved outputs demonstrably retaining appropriate Earth-like organization.

Use the acquisition manifest
`ChatGPT/world_model/evidence/LP_R04_20261025/earth_plains_discovery_20261031/manifest.json` and the
accepted six GIS banks / wider footprints the integration plan names. The ten Copernicus discovery
tiles are single-source discovery material, not completed multi-source subclass banks. Assess
whether donor-selection/transformation logic prevents repetition across stages and regions; do not
require arbitrary large deformation as a substitute for geological originality.

Data quality: distinguish Copernicus GLO-30 DSM, bare-earth DTM/LiDAR, ETOPO 2022, scientific
imagery, hydrography and shaded-relief derivatives. Verify native and effective resolution, datum,
registration, coverage, artifacts, void filling and license where relevant. Do not mistake GLO-30
vegetation/buildings for geomorphic detail. Evaluate whether reference structure survives resampling
to the actual 25 m retained support; if resolution fundamentally prevents required detail, say so
and define a bounded multiresolution solution rather than adding unresolved noise.

## 7. Find the earliest point where terrain organization fails

Trace the pipeline and identify where required structure was never produced, inadequately
represented, degraded, clipped/smoothed/saturated, destroyed by resampling or restoration, altered
by global hydrological processing, or overwritten by conservation/seam operations. Separate verified
code behavior, saved-array measurements, plausible mechanisms and untested hypotheses.

Historical concerns to verify only where still relevant (they are recorded measurements, not newly
established results):

- Channel-depth saturation in `dissect`: `rel = acc / acc0` with `clip(rel ** 0.35, 0, 1)` saturates
  at 1 for `rel >= 1`; check the actual effect on hierarchy before blaming it.
- Pixel dependence: pixel-based widths, 24-pixel smoothing, distance transforms, accumulation units,
  anisotropic cells; determine which operations have physical metric support.
- The 6-15 km band relief history (incoming 3.64 m, pre-relief 4.05 m, carving 5.35 m, final 5.38 m)
  suggested the deficit predates final restoration; verify before blaming restoration.
- The rejected depth-share pilot (about 8.00 m versus a 23.60 m Appalachian comparison) changed
  2,580,683 cells outside its district (near -905.9 m and +898.9 m); investigate propagation through
  global routing, components, meanders, receiver constraints and profiles before assigning cause.
- District identity: never confuse numeric district code 6 (D09 quiet-veined-plain recipe) with
  semantic region label D06 (Basin and Range); use explicit identities in all joins.
- Hydrological preservation: source fitting, conservation, mean restoration, caps, coarse/native
  resampling, seam grading, depressions, downstream replay; verify source cells, receiving-water
  identity, accepted outlets, basin connectivity, collateral changes. The known lifecycle defect:
  an earlier last diffusion step created pits; check whether the general path closes it.

Where supported by existing arrays, measure actual morphology: drainage hierarchy and branching,
tributary density, ridge/divide structure, valley spacing and width variability, local relief and
slope distributions, curvature and texture, band-specific spatial structure, seam continuity,
coherent versus random roughness, out-of-district effects, and properly scaled Earth comparisons.
RMS elevation or visual texture alone is not an acceptance criterion. Find the first stage where the
result diverges materially from required morphology; if evidence is insufficient, state the minimal
diagnostic that would resolve it.

## 8. Establish whether the last day improved the actual terrain

Compare current evidence against the most relevant accepted or rejected baseline on the same areas,
scales, filters and constraints, preferring existing saved reproducible outputs. Assess: terrain
organization; geological coherence; geographic diversity; actual reference influence; physically
represented resolution (not upsampling); preserved sources, receiving waters and routes; seam and
collateral control; reproducibility from recorded inputs and code; physically matched visual
comparison; end-to-end pipeline reliability.

For every improvement claim provide before/after artifact identities, exact code or configuration
changes, the measurement or comparison used, its limitations, and evidence that other accepted
requirements were preserved. If no new terrain arrays were saved in the window, say so directly and
evaluate whether the work removed a blocker or deferred validation. Do not generate a new author
comparison plate to imply progress unless genuinely qualified and within allowance.

## 9. Identify root causes, not just symptoms

For each major unresolved failure separate: observed symptom; demonstrated technical behavior;
root-cause hypothesis; smallest discriminating test. Rank hypotheses by evidence, impact and
testability. Avoid broad multi-parameter experiments. Where a failure is established, prefer a
targeted correction preserving accepted behavior; where its cause is not, prefer a minimal
diagnostic over speculative implementation. Name past approaches that must not be repeated.

## 10. Assess development efficiency and the critical path

Determine: which work most reduced verified risk or uncertainty; which consumed effort without
changing the outcome; what was premature; which dependencies block integration; what can be reused
rather than replaced; which checks are redundant or disconnected from the real pipeline; which
findings should become fixes now; what should wait for a representative end-to-end result. Do not
invent productivity percentages; classify costs as measured, derived or unknown.

Critical-path test: identify the smallest viable demonstration proving the intended design, normally
one representative LP subclass with existing evidence, establishing the complete connection:
qualified Earth reference > actual shaping influence > saved terrain > scientifically and physically
comparable evaluation > preserved authored geography/hydrology. Do not broaden to all subclasses
before the mechanism is proven; do not claim one subclass qualifies all families. If the narrow
pathway is blocked, identify the specific broken component and its required fix. The integration
plan's own sequence (bind coverage first; repair chain interfaces; at most six complete LP work
units, first unit measured alone; independent output checks and release dossier) is the standing
frame; audit against it rather than inventing a parallel programme.

## 11. Define the correction strategy

Produce a prioritized plan for the next 24-48 hours driven by the findings. Limit the immediate
critical path to at most three substantive tasks. For each: exact problem; evidence of priority;
files and existing components; corrective action; expected observable output; verification method;
pass/fail criterion; preserved author constraints; dependencies or approvals; estimated resources
against the remaining budget; stop condition if disproven. Mark every task Immediate, Next or
Deferred; the first correction addresses the most consequential demonstrated gap, not the easiest.

Do not recommend: arbitrary amplitude/roughness experiments; broad dataset harvesting without a
defined consumer and test; taxonomy expansion for its own sake; documentation that improves nothing;
refactoring working components without a demonstrated problem; repeating synthetic tests while
bypassing saved-output validation; new reference banks before their consumption path is defined
(unless the narrow demonstration requires them); large runs before bounded validation; relaxing
requirements to make an unsuccessful implementation look complete.

Decision points requiring the author: new compute/data allocation (including the plan's proposed
8 h / 8 attempts / 12 layouts if still unapproved); major multiresolution architecture changes;
changes to accepted geography or hydrology; altered resource constraints; additional variants or
expensive full runs; anything invalidating provenance-bound artifacts. Do not manufacture approval
through an audit recommendation.

## 12. Required deliverables, in order

A. Executive progress verdict: what was accomplished, what improved, what did not, whether the
   system is closer to its intended result, the single most consequential blocker, the recommended
   direction, and exactly one classification: MEASURABLE TERRAIN PROGRESS; MEASURABLE ENGINEERING
   PROGRESS, TERRAIN UNPROVEN; ACTIVITY WITHOUT VERIFIED PROGRESS; REGRESSION; INSUFFICIENT
   EVIDENCE. Explain uncertainty.
B. Last-24-hour change ledger: chronological, with exact artifact/command evidence; separate
   completed, unsuccessful, in-progress and inherited work.
C. Requirements and implementation matrix: per applicable requirement: relevant code and evidence,
   previous status, current status, whether the window changed it, PASS / PARTIAL / FAIL / UNTESTED,
   remaining acceptance condition. Code or documentation existing is not implementation.
D. Root-cause and regression analysis: the most important demonstrated problems, mechanisms,
   unresolved hypotheses and smallest decisive tests, including the LP plains, drainage, resampling,
   physical-scale and Earth-reference data-flow concerns.
E. Source and reference integrity delta: preserve the U/S/D register and donor URL records; report
   what was actually revisited or newly consulted; keep inherited access claims distinct; assess
   changed banks, quality, consumption, diversity and repeated donors. Not a bibliography exercise.
F. Development effectiveness assessment: up to three most valuable activities and three most
   consequential inefficiencies (only if supported); CONTINUE/CORRECT/PAUSE/STOP per workstream;
   cases producing evidence but not useful outcomes. Do not pad to three.
G. Ranked correction plan: findings ranked by consequence and dependency; the three-task immediate
   plan plus clearly separated deferred work; every task with an observable deliverable and a
   falsifiable success condition.
H. Resource and approval report: verified cumulative usage, remaining limits, costs of proposed
   tests, required author approvals. Unknown historical usage is not zero.
I. Final direction decision: answer directly: did the last 24 hours materially advance Cëaroi
   terrain generation; what evidence proves it; what should stop or change to avoid another
   unproductive day; what exact next action offers the greatest likelihood of demonstrable
   improvement without risking accepted geography or exceeding limits. Finish with one NEXT ACTION,
   its expected evidence, pass/fail condition and stop rule.

## 13. Standards for audit conclusions

This audit is not a defense of the codebase. Do not manufacture a passing result by redefining
success, confuse documentation with functional progress, presume a failed attempt useless without
evidence of what was learned, reinvestigate a demonstrated failure without naming the new
uncertainty, or broaden indefinitely when the evidence already supports a bounded recommendation.

Keep separate: scientific validity; implemented capability; operational reliability; saved-output
quality; prescribed geographic and hydrological compliance; future completeness. A sound design with
no operative implementation is incomplete. A functioning generator with inadequate landforms is
incomplete. An attractive image with broken geography or hydrology is unacceptable. A passing
synthetic test with no real end-to-end pathway is insufficient. A classification system without
qualified data and shaping integration is only groundwork.

The measure of progress is whether the system is becoming more capable of producing distinctive,
believable Cëaroi landscapes, with preserved authored constraints, through a reproducible and
verifiable workflow.

Perform the audit and deliver the findings and correction plan. Do not execute the correction plan
or start new terrain production without the required authorization.
