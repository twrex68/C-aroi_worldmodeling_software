# Orchestration and acceptance

The objective is satisfactory, varied and physically defensible topography that respects the author's geography and supports hydrology, climate and worldbuilding. The objective is not an unlimited terrain-engine research project. This plan keeps expensive work behind small, decisive proofs.

## 1. Reconcile before doing more work

The initial audit snapshot was 3 October 2026 at 13:59 MDT. A later snapshot at 14:29 MDT includes F124, band withdrawal, chain v3 and the in-progress ET m3. Complete measurements in this audit are of baseline/m1/m2, not m3. Read the current manifest, latest audit entries and actual artifacts before acting. A newer completed m3 may resolve some measured failures; it does not automatically resolve every source/design concern.

Do not kill the current run, create a duplicate job, reopen a rejected band experiment, or promote a generation merely because it is newer. Classify the current run as incomplete, completed awaiting QA, failed QA or accepted, with evidence. Preserve all existing candidates and failed runs.

Authority order for this work: current explicit author instructions and latest relevant rulings → current state manifest and dated handoff → applicable historical rulings → this proposal. Resolve actual conflicts by quoting the conflicting text and presenting a concrete choice. Do not revive superseded work orders or treat this audit as a new author ruling.

## 2. Work packages and ownership

| Package | Owner / input | Deliverable | Gate to next package |
|---|---|---|---|
| **W0 State and contract** | Integrator; current rulings, F123/F124+, arrays, this audit | One short current-state table, authority/exception map, input hashes, live-job ledger, contract draft | No ambiguous candidate pointer, no duplicate job, each hard rule has an exact scope |
| **W1 Honest review and final validator** | Integrator designs; scoped checker reads saved arrays | Final-surface basin/height/cliff/lone checks; common-scale plates and full machine-readable basin inventory | Known m2 failures are detected; report identifies exact final hash and distinguishes missing evidence |
| **W2 Reference and art direction** | Integrator/design role; matched reference cards and approved geography | Two or three low-cost ridge/valley layouts for the failed district, masks/graph schema, annotated comparison | Author selects character where a new artistic decision is needed; technical invariants already explicit |
| **W3 Bounded implementation** | Design role + integrator; chosen controls, E0–E5 runbooks | One versioned prototype; controlled experiment table; unchanged legacy path; measured resource envelope | Proposed method beats baseline on named failures, meets hard rules, and does not merely move the defect |
| **W4 Independent check / holdouts** | Fresh checker, not producer author | Recomputed metrics, downstream/catchment check, rotation/halo/resolution probes, visual review | No hard failure; evidence for transfer; exceptions are authored and located |
| **W5 ET pilot and promotion** | Authorized runner/integrator; frozen recipe and hashes | One complete pilot with all downstream stages and final acceptance dossier | All final hard gates + morphology review + author acceptance; no promotion on exit code alone |
| **W6 Controlled medium rollout** | One heavy job at a time | Each remaining sheet, preserved inputs/outputs, independent final checks and review plate | Stop at first newly relevant hard failure or unexpected pattern; integrate only accepted generations |
| **W7 Remaining ruled sequence** | Integrator-managed packages | R117 fjords → terrain-derived rivers → bathymetry → conversion → final layers/tuning and prescribed climate dependencies | Separate phase acceptance; no jumping ahead to hide unfinished terrain |

W1 and W2 can proceed while an already authorized pilot computes, because they are read-only or small design tasks. One heavy job still owns the compute resource. W3 can be skipped for a mechanism if m3 plus independent validation already meets the goals. Do not implement every recommendation merely because it appears in this audit.

## 3. Agent and compute discipline

Use the repository's exact role definitions, not inferred model aliases:

- `.claude/agents/cearoi-design-opus48.md`: design/small smoke-test role, configured `claude-opus-4-8`; R118 requires author permission for each new/resumed Opus workload. Earlier B/C permission is not blanket permission for a new design job.
- `.claude/agents/cearoi-runner-sonnet5.md`: written-runbook runner/checker, configured `claude-sonnet-5`; report facts, do not change gates or make design decisions.
- Mechanical bookkeeping may use the existing approved lightweight role where available. Verify the role/model exists in that Claude session; never silently substitute a more expensive one.

The integrator alone owns root governance, production integration and promotion. Agents receive a small input packet, a bounded task, allowed paths, exact outputs and stop conditions. They should not ingest the whole historical conversation. Avoid one worker generating code while another patches the same file.

The role files forbid direct production/root edits and report-file writes by workers. Have workers return reports in their final message; the integrator saves them. An authorized tracked command must have an explicit output scope and reconcile the role's restrictions before launch. Do not use an agent's broad shell access to bypass its no-write/no-install instructions. If a role cannot perform the assigned operation, reassign or resolve the narrow authority conflict rather than improvising.

For compute, choose worker count from measured peak memory per tile and actual available resources, not a fixed maximum inherited from another sheet. As a proposed rule, reserve operating-system/other-job headroom, then use `workers ≤ min(cpu_budget, floor(memory_budget / measured_peak_per_worker))`. Count parallel BLAS/OpenMP threads too. Chunk large tiles and checkpoint atomic state frequently enough to survive the documented host failures; estimate cadence from a measured chunk duration. Do not pause checkpointing on the largest tile.

Retries are for identified infrastructure faults. A repeated deterministic failure, red gate or missing dependency ends the job with a report. There must not be a nested retry cascade that launches many identical failed computations. External tools or packages require the existing R119 approval before installation; identify the exact tool and purpose in the ready-to-run brief.

## 4. Required runbook contents

Every compute task gets one concise runbook with:

1. Hypothesis or ruled objective, exclusions and source authority.
2. Exact code/input hashes, generation IDs, geometry, masks and exception IDs.
3. Exact command and environment; no “latest” or wildcard input selection.
4. New output generation and fresh work path; archive inputs are read-only.
5. Core scoring window plus catchment/halo context; units and reference scale.
6. Seeds, parameters and which single factor changes from baseline.
7. Resource estimate based on a measured case; checkpoint/resume behavior; timeout and retry policy.
8. Checks, expected artifacts, numeric tolerances and visual questions frozen before running.
9. Failure/stop conditions and what to report. No worker may relax them.
10. Actual elapsed time, peak memory, completed steps, output hashes and unresolved issues afterward.

Preflight should make the action concrete before any required approval: finish the design, commands, files, test plan and bounded cost estimate first. Do not ask the author repeatedly for routine read-only work or approvals already covering the exact job. Ask only for a new artistic ruling, new protected-feature change, installation, model workload or wide compute that the governing rules actually require.

## 5. Cache and generation validity

Replace “output directory exists” with an atomic completion record containing:

`schema_version, generation_id, status, input_hashes, code_hashes, environment_id, parameters, seeds, output_hashes, shape/dtype/units, completed_stages, diagnostics, final_surface_hash, acceptance_state`.

Write to a temporary record and atomically rename it only after all expected outputs are complete and readable. A restart verifies that manifest before reusing any stage. Failed or partial folders remain preserved and explicitly invalid; a new run uses a new generation or a documented compatible checkpoint. Moving a path must not change the scientific seed or create a false cache hit.

Changing Stage C invalidates dependent growth tiles unless an exact local-dependency proof says otherwise. Changing K or routing invalidates evolved terrain. Changing a fit can reuse raw growth when input geometry and growth signatures match. Changing a downstream water/height stage invalidates all affected final checks. A renderer-only change should not force terrain evolution. Record the dependency graph to make these decisions mechanical.

## 6. Acceptance has three separate parts

**Hard authored and integrity constraints:** pass/fail, with explicit known exceptions. **Morphology/reference checks:** diagnostic distributions and calibrated ranges. **Artistic acceptance:** an author judgment made on legible comparisons. None compensates for failure of another.

| Requirement | Authority / status | Exact proof needed |
|---|---|---|
| Authored extents and locks | Existing rulings and region masks | Exact protected-cell identity where required; authorized changes mapped by ID; no inherited broad exemption |
| Final height and relief | Existing regional/class rulings; new diagnostic tolerances proposed | Whole-region hypsometry and local profiles on final DEM; crest, base and prominence definitions explicit; do not substitute global max |
| District uplift | R94, R122, R125 | All ruled district land gets its base/profile and inland taper; drawn ranges stay higher; KT profile follows coast; axis choice does not dictate valley lines |
| Interior extent/floors | R121, R123, R124 | Accepted extent criteria and crest-based floor relation; mapped exit/fjord/Riftlands/Sil/water exemptions; Alturasia exemption retained; Farhold exempt |
| Sea cliffs | R107/R108 | No final qualifying sea cliff above 1,100 m after the last edit; exact shoreline adjacency and native/subgrid interpretation stated |
| Interior joins | R106, R121 | At most the ruled 10–15% extreme joins in the applicable plateau/cliff domain; plateau-core/width condition checked; don't apply an unrelated range statistic as the gate |
| Closed mountain basins | R117-9 | Complete final inventory; all >1,000 km² have an actual outlet unless explicitly exempt; ≤1 balanced large endorheic system per continent, not per sheet |
| Passes | R117-7 and latest specifics | Raised high-plain/saddle character and traversable long profile; the examples of 70/80% flanking crests are not an invented universal constant |
| Lones | Applicable lone/prominence rules and speck exemptions | Final prominence/shape in its actual surroundings; no spike/crater/moat after later edits; any speck exemption listed by feature ID |
| Selected fjords | R117-1, R120 | 40% of eligible shore-reaching systems by count, with prescribed larger-system preference; denominator, selection and branches recorded; thresholds and exact district rules preserved |
| Fjord profile/shore | R117-1 and related rulings | −100 m mouth target, maximum-depth shore transition within 100 m where required; actual variable canyon width; branch fork continuity; upstream +5 m per 8–15 km and natural termination shown |
| Rivers | R97, R121 | Terrain-derived connected network after fjords, successful ET≥1 / KG≥2 / LP≥1 super-river systems; provisional runoff labeled; later climate dependencies recorded |
| Comb exceptions | R122 | Only the named KT and Maris patches, each within its ruled approximate 1,500 km² limit; no global exception for “geology can be parallel” |
| Reference resemblance | R117-8 and author fidelity spec | Like terrain, equal physical footprint/effective resolution, matched masks and declared lighting; author review of hierarchy/character |
| Reproducibility | Proposed engineering gate | Same inputs reproduce declared tolerance; shifts/rotations/halos do not reveal processing artifacts beyond frozen tolerance |

The fjord size thresholds are not to be reselected by an agent: use R120's LP/Kethara 1,500 km², Kal Torith/Arisca-Ulthwain 500 km², tributary 200 km², and the later bindings/defaults for additional districts (ET 1,500; smaller sheets 500 in the current package). Verify the current exact selection contract before production. Denominators are eligible systems, not coastline length, carved area or raster cells. Numerical adequacy tests must not be used to widen/lengthen actual valleys to fit a coarse grid.

At approximately kilometre-scale cells, the 100 m near-shore condition needs a subgrid/vector or refined local representation. Specify that deliverable before claiming the gate passed. The 100 m depth regained at +5 m per 8–15 km corresponds to 160–300 km if uninterrupted; a real valley can terminate earlier at its mapped head. Do not invent a short terminal ramp to evade the grade.

## 7. Final validation order

1. Freeze the **actual final DEM hash** and associated bed/water/vector products.
2. Check geometry, finite values, masks, units and protected cells.
3. Recompute full depression/basin and lake/outlet state from that final product; independently check selected difficult basins.
4. Recheck heights, lones, cliffs, seams, passes and subgrid obligations after all modifications.
5. Measure morphology at the same scales as reference controls; include a held-out location.
6. Produce native-cell and common-scale renderings, context locator, profiles and change map. A beauty render is supplemental.
7. Record hard failures, uncertain evidence, approved exceptions and the author's visual decision separately.
8. Promote only the signed-off product and dependency hashes. A later edit invalidates acceptance for affected outputs.

When a correction breaks a previous gate, return the whole affected local dependency group to design. Permit one bounded corrective round in a pilot by default; further cycles need a revised diagnosis and plan, not another automatic B3/B4 pass. This limit is proposed process discipline, not a substitute for completing authorized work.

## 8. What the author should receive at each decision

One page: the problem, two or three comparable outcomes, a clear recommendation, the hard-rule status, the full-region effect and the remaining uncertainty. Every terrain plate needs a locator, meaningful scale, declared height/color convention, before/after/reference labels, and a caption asking a specific design question.

For artistic choice, ask about landscape character: trunk hierarchy, valley breadth, quiet uplands, asymmetry and memorable forms. For technical approval, show the exact run scope and expected cost. Do not ask the author to discover bugs by scanning hundreds of crops or to ratify a scalar gate as a visual judgment.
