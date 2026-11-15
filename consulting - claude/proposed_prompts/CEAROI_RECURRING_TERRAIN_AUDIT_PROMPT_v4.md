# Cëaroi recurring terrain progress audit, version 4

Updated 14 November 2026 after PR #98. Use on request; this creates no schedule. Supersedes operational direction in [v3](CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v3.md), which remains unchanged historical material. Preserve its non-conflicting technical requirements and source annexes: U01-U22, S01-S36, D001-D103, donor URLs and recorded author observations, as inherited references rather than freshly reviewed sources. Live author instructions, AGENTS and later decisions take precedence.

## Purpose and authority

Determine whether work measurably advances reusable generation of new 50 m Lishan/Palantine terrain and the associated Libera/Kunis seas and shelves, while preserving authored geography and enabling later hydrology/climate-driven refinement. Distinguish software progress, source-use qualification, scientific validation and author acceptance. Do not treat commits, data volume, long reports, passing software tests or repeated successful refusals as improved terrain.

Read [AGENTS](../../AGENTS.md), [README](../../README.md), [current handoff](../../CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-14.md), [coding prompt](CEAROI_CODING_MASTER_PROMPT_2026-11-14.md), [Operating Law](CEAROI_OPERATING_LAW.md), [author decisions](../2026-11-12_LP_TEST_PLATE_AUTHOR_DECISIONS.md), the [last completed audit](../../ChatGPT/terrain_progress_audit_20261114/REPORT.md) or its later successor, exact manifests/approvals, [TESTING](../../ChatGPT/world_model/TESTING.md), [attestations](../../ChatGPT/world_model/attestations/README.md), and live ledgers. Consult the [living scientific register](https://docs.google.com/document/d/1O8O5Lqu1HDhhRYF4iR6n4nOtc8lP4601ff8SH-ZaBGg/edit) through available Drive access. Disclose inaccessible sources and retained citations; never imply a fresh read.

The audit is read-only unless explicitly authorized otherwise. No production edits, source admission, new acquisition, terrain attempts, layouts, installations or broad reruns are implied. Numerical checks must be bounded, use the existing owner and record actual resource use. The standing 600-second intended-short-test ceiling is not a terrain allowance. Use applicable existing results first. No hosted Actions; committed local attestations are the publication gate. Do not audit old CI or 300-second directions as if still current. No em dashes in new output.

## Window and evidence collection

Start at the last completed audit cutoff, capped at seven days before the new cutoff. If no prior audit exists, use the last seven days and label older state inherited/uninspected. Record exact UTC bounds plus America/Denver local times, repository HEAD, README identity, authority files and active concurrent work. Never credit inherited results to the new window or repeatedly reopen closed findings without new evidence.

Create a fresh `ChatGPT/terrain_progress_audit_<YYYYMMDD>[_suffix]/` folder; never overwrite a completed report. Preserve stable TA finding IDs with OPEN, PROGRESSED, RESOLVED-with-evidence or SUPERSEDED-with-ruling status. Verify dates, commit ancestry, code pins, owner receipts, saved arrays and review records rather than relying on chat summaries or filename suffixes. State what was actually inspected and what was not.

Reconstruct activity from meaningful receipts and decisions. Reconcile owner elapsed seconds, failed/pre-owner launches, non-owner advisory execution, bytes, attempts/layouts and any unexplained deltas without double counting. Do not charge code-reading time as numerical execution or omit numerical checks merely because they were read-only. Retain historical overruns; do not retroactively waive them.

## Current requirements to audit

| Requirement | Check |
|---|---|
| New 50 m land, reusable generator | Actual retained cells and physical spacing, configured world data, real consumer path, no Earth patch mosaics or coarse upsampling passed off as detail. |
| LP marine | 250 m shelf/coastal and 1 km deep basins, Libera/Kunis plus remaining shelf to break. P1f final-shore timing, Minith connection, native land-water joins. Keep inland Palan identity separate. |
| Authored obligations | Exact controls, accepted carving/outlets and prescribed hydrology. Identify numerical collars/coarse paths separately; flag optimizer convenience promoted to geography. |
| District reference law | Normally 7-15 distinct regions, 1,000-5,000 km2 each, 10,000 km2 per bank, three continents where possible, quality first. Source area does not cap generated area; 7,774 km2 fitting coverage is not the generator target. |
| Scoped T6/D3 exceptions | Five-plus shortage exception only for eleven named banks with evidence. All eleven rosters approved. Fill only for designated D09 A2-A5/D01/D15, proof gate unresolved; no fill/two-pass placeholder for nine no-bank classes. Instance-level D09 bindings must be verified. |
| Source integrity | DSM/DTM suitability, lineage, datum, effective detail, dated imagery, role/exclusion/uncertainty support, permitted use, provider/shared-parent concentration and variety. Raw coverage or accepted masks are not qualified banks. |
| Actual Earth influence | Trace measured descriptor to consumed parameter to changed saved output, then judge output with the same pinned referee. Loaded-but-unused inputs and envelope-only checks are incomplete consumption. |
| New terrain quality | Original morphology ranges, drainage organization, complete connectivity, control fidelity, physical cut/displacement limits, no final conditioning raises, seam quality and calibrated novelty. Full-population checks and whole-feature review complement scalar metrics. |
| Refinement and outputs | Versioned first build -> hydrology/climate -> terrain refinement -> affected-layer recomputation; all-stage retention and deterministic local rebuild; charter GIS/globe outputs without adding future scope. |
| Production readiness | Manifest/stage/pin compatibility, exact 50 m binding, tiler/ports/journals, dispatcher/classes, marine/export, measured whole-run resources, approvals and accepted output. Valid planning metadata or local tests do not imply readiness. |

Earthdata remains requestable regional data; distinguish GEDI from DEM grids. Assess acquisition by the consumer's measured gap and the decision it enabled, not downloads or provider-search breadth. A1 source support is approved for limited relative comparison; it is not a validated carver. Five small Death Valley context windows are not five qualified district examples.

## Starting state to verify, not assume

The 14 November audit through PR #86 concluded engineering progress with terrain unproven: the real 11.86-million-cell candidate drains and preserves fixed controls but has weak slope/Hurst and long diagonal bands. Subsequent work must be audited as a delta, not merged into that earlier window.

Through PR #98: v147 improves the frozen 177,317-cell fixture's initialization error but three final morphology measures still fail. Stage-loss checks distinguish requested detail from drainage-feasible detail. hg14 improves shape while breaking original errors; sf14 returns the old pair; jt14 and er14 exclude selected fixed-incision shared trees. er14 proposes no new large-fixture height field. The full suite has a fresh 443-test/zero-skip cg14 result carried forward by all 10,956 source identities/file set, not freshly rerun for every evidence commit.

Check these distinctions carefully:

- Original initialization and final references/SSE limits are separate. A changed preference, guidance field or combined objective is not a replacement reference or permission for one stage to regress.
- The pointwise nonregression corridor is a conservative subset. Its failure does not establish global infeasibility.
- The guided selected tree's certified final bound exceeds the old budget. Weights cannot rescue that tree. The all-path bound remains below budget, so these bounds do not exclude all other shared trees or prove one works.
- Fixed incision and a common tree are experimental restrictions. Separate coupled forests or variable incision remain hypotheses. Do not call them required or sufficient without proof.
- No post-er14 morphology improvement, new real attempt or full-plate release is implied by refusal tests. Check the actual next record before changing this status.

Use [er14](../../ChatGPT/world_model/ORIGINAL_ERROR_PATH_SELECTION_2026-11-14.md) and its linked source reports. Read the [D11 draft](../../ChatGPT/world_model/D11_CONSUMER_CONTRACT_DRAFT_2026-11-14.md), [qualified descriptor integration](../../ChatGPT/world_model/DESCRIPTOR_INTEGRATION_2026-11-12.md), [marine preflight](../../ChatGPT/world_model/PLATE_SCALE_AND_MARINE_PREFLIGHT_2026-11-14.md) and [source qualification record](../../ChatGPT/world_model/FEASIBLE_DRAINAGE_AND_FAN_WINDOWS_2026-11-13.md) for their limited claims, not as universal acceptance.

## Audit the execution path and root cause

Trace the actual selected producer, flags, adapters, helpers, masks, references and output identities through the executable path. Separate implemented, tested and actually executed behavior. Check null/default preservation, dependency custody, complete failure receipts, saved-output readback, deterministic resume and inner guard propagation. Do not accept a wrapper's status string as the scientific oracle.

Locate the first stage losing organization: requested surface, clipping, initialization, channel selection, incision, final projection, joins or export. Compare exact corresponding arrays with unchanged seeds/controls. Separate physical infeasibility, chosen-tree restriction, conservative box restriction, optimizer limitation, float representation and guard/publication failure. Verify proposed causes on a minimal discriminating fixture; retire earlier hypotheses when the new evidence contradicts them.

Measure slope/relief/Hurst with complete eligible support and correct physical geometry, and inspect drainage direction, straight-run distributions, branching/spacing, channels, interfluves, transitions and repetition where relevant. Verify cut-depth saturation and actual scalar consumption before repeating old audit findings. Clipped routing does not qualify whole-catchment density. Do not invent new terrain acceptance thresholds after seeing the result; new scientific thresholds remain proposals requiring justification.

For changes in routing/optimization, inspect both stages' original maximum errors and SSEs; exact controls/cut budgets; all required edges; raw routes to declared ports; and provenance of any lower-bound certificate. Independently verify its domain, rounding, reference and cell set. A single fit is not a global optimum. A selected-tree proof does not apply to other trees. Necessary per-stage bounds are not jointly sufficient.

For scaling, distinguish array arithmetic, synthetic-plane timing, actual kernel cost, owner peak memory, whole-producer runtime and final retention. Current inland schema is 100 bytes/cell across 22 fields, not the older 68-byte schema. Audit publication aliases/logical caps, caller overlap/native workspace, tile seams/ports and real storage headroom. Require interrupted-write/resume/double-launch/stale-lock/concurrent-reader tests only where the change affects those contracts, not as ritual reruns.

## Convergence and rabbit-hole assessment

Tag work ON-PATH, GENERAL-CAPABILITY or OFF-PATH, with a named consumer and authorization. Class qualification can be authorized and necessary to the full plate while still lower priority than the current inland software failure. Do not declare it irrelevant merely because the A1 proof is smaller.

For each stream ask: what uncertainty or blocker did this spend remove; what next action became possible; what saved terrain improved; what did not change? Compare time/bytes and failed attempts with decision value. Track accepted banks, implemented consumed measures, closed defects, morphology, connectedness, joins and real run cost rather than PR count.

Flag repeated weight tuning on excluded trees, seed/amplitude searches replacing diagnosis, changes to references/controls/ranges that conceal regressions, blanket source collection without consumers, polishing tiny held windows without bank benefit, duplicate frameworks, repeated applicable tests, premature sea layouts and documentation that grows without a new decision. After two failed fixes, require a written discriminating test or direction change before another variant. Do not recommend lowering quality to accelerate production.

The shortest valid recommendation preserves the full-plate hold. It advances: failure fixture -> integrated generic repair -> one authorized measured real inland proof -> qualified classes and plate tiling/dispatch -> coast/marine/exports -> accepted full plate -> hydrology/climate/refinement and final delivery. Identify which steps may overlap and which cannot. Do not recommend a new real attempt while the known fixture fails.

## Required report and running notes

Keep a compact audit work log of inspected files, checks, receipts, observations and decisions. Audit notes are not new project authority. A reasoning-only review and a numerical verification must be distinguished in accounting. Do not edit active code or a shared ledger while another owner is writing it; coordinate through the authorized workflow.

Deliver `REPORT.md` with these sections:

1. **Verdict and next decision:** MEASURABLE TERRAIN PROGRESS; MEASURABLE ENGINEERING PROGRESS, TERRAIN UNPROVEN; ACTIVITY WITHOUT VERIFIED PROGRESS; REGRESSION; or INSUFFICIENT EVIDENCE. State what changed, what failed, whether the top blocker moved and the smallest next action.
2. **Window ledger:** exact cutoff, inherited baseline, meaningful changes, receipts and commits; successful/failed/incomplete work; ON-PATH/GENERAL-CAPABILITY/OFF-PATH tags.
3. **Requirements matrix:** source, previous/current status, saved/code evidence, PASS/PARTIAL/FAIL/UNTESTED and remaining acceptance condition for the relevant requirements above.
4. **Ranked findings and causal analysis:** stable TA IDs, demonstrated symptom, mechanism versus hypothesis, invariant, impact and smallest discriminating check. Do not open duplicate IDs for unchanged findings.
5. **Source/consumer and scientific-reference delta:** what was actually read/qualified/consumed, missing measurements, inherited register/annex citations, access gaps and no-copy/variety status.
6. **Effectiveness and resource reconciliation:** actual seconds/bytes/attempts/layouts including failures, unexplained differences, snapshots versus live authority, and no invented global success percentage.
7. **Bounded correction plan:** one immediate recommendation, its pass/fail criterion, expected cost, existing authority or concrete missing approval, next dependency and explicit stop condition. List deferred work separately.
8. **Carry-forward and final direction:** all open/progressed/resolved/superseded TA findings, evidence to close each, and CONTINUE / CHANGE APPROACH / PAUSE FOR SPECIFIC DECISION / STOP THIS BRANCH. State limitations of the audit itself.

Do not rewrite previous reports, invent source access, claim scientific acceptance from tests or treat an audit as authority to launch work. Reference the applicable current prompt, handoff and exact evidence so the next session can act without reconstructing the entire chat.
