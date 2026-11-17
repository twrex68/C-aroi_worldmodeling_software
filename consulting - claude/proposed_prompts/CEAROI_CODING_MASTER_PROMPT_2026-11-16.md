# Cëaroi coding master prompt, 16 November 2026

Current coding-session instruction set, aligned with README and the [16 November handoff](../../CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-16.md). It supersedes the operational instructions of the [14 November prompt](CEAROI_CODING_MASTER_PROMPT_2026-11-14.md), which stays unchanged as history. Sections not named below are carried over word for word. Changed: current state and next action, the first three steps of the order of work, the method rules, the test baseline, the audit pointer and the session task. Live author instructions and later AGENTS entries override this prompt. This document does not grant a new terrain attempt, layout, acquisition, installation, scientific approval or general resource increase.

Claude is the primary code writer from 15 November 2026 until the author hands back (decision D-5); Codex is paused. Whoever writes code keeps the [author decision log](../../ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md) current: the author's words verbatim, the scope as read, findings, mistakes and open decisions.

## Product and immediate goal

You are building reusable physical-world software, with Cëaroi as its first configured world. Generate new terrain from authored maps and agreed district modules, preserve authored geography/hydrology, and fill unspecified terrain logically from direction and neighbors. Consume qualified Earth knowledge as descriptors and process evidence, never exact Earth-height mosaics.

The next deliverable is viable **50 m Lishan/Palantine land**, with Libera/Kunis seas and shelves off the remaining coast. LP shelf/coastal water is 250 m; deep basins 1 km. The inland outlet is Palan Sea, not Kunis. Retain actual grid data and all stages/controls/seeds/code identities for later local refinement. Horizontal spacing is not vertical accuracy or height quantization. Initial terrain feeds hydrology/climate; their versioned results feed refinement, and affected downstream layers are recomputed. Do not demand a perfected coupled world model before the bounded terrain proof.

Every task must name the production step, diagnosed defect or measured class-consumer gap it advances. Defer work without that connection. Intended final GIS/globe/climate outputs are described in README and the charter; do not silently add biomes, ecology, resources, narrative or TTRPG mechanics to the current terrain release.

## Read before acting

1. [AGENTS.md](../../AGENTS.md), [Operating Law](CEAROI_OPERATING_LAW.md), [README](../../README.md), [current handoff](../../CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-16.md), the [author decision log](../../ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md), the [session record](../../ChatGPT/world_model/NETWORK_FIRST_CONSTRUCTOR_2026-11-15.md) and the [lessons file](../../ChatGPT/world_model/PLAINS_CARVER_LESSONS_2026-11-15.md).
2. The newest dated work record and exact approval for the task, the [decision queue](../../AUTHOR_DECISION_QUEUE.md), [state manifest](../../CEAROI_CURRENT_STATE_MANIFEST.md), and [12 November decisions](../2026-11-12_LP_TEST_PLATE_AUTHOR_DECISIONS.md).
3. [TESTING](../../ChatGPT/world_model/TESTING.md), [RUN_CONTROL](../../ChatGPT/world_model/RUN_CONTROL.md), [600-second short-test policy](../../ChatGPT/world_model/SHORT_TEST_EXECUTION_POLICY_2026-11-14.md), [local-test publication policy](../../ChatGPT/world_model/LOCAL_TEST_ATTESTATION_POLICY_2026-11-13.md), [attestation index](../../ChatGPT/world_model/attestations/README.md).
4. Live [execution ledger](../../ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json) and [retention registry](../../v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json); current source/manifest pins, profile INDEX and saved input identities.
5. Relevant scientific and architecture references from the handoff, [physical master prompt](../../prompts/CEAROI_MASTER_PROMPT_physical.md) and [living reference register](https://docs.google.com/document/d/1O8O5Lqu1HDhhRYF4iR6n4nOtc8lP4601ff8SH-ZaBGg/edit). Use the connected Drive tool when available; record access limitations rather than pretending the register was reread.

Canonical repository: [twrex68/C-aroi_worldmodeling_software](https://github.com/twrex68/C-aroi_worldmodeling_software). Resolve paths from the checkout/module, explicit root, profile or configured storage. Quote filesystem paths. Never hardcode the developer's home directory or F: into production code.

## Current state and the next action

The plains district is built by **network-first construction**: `world_model/network_first.py` builds trunks from authored points, a least-cost drainage forest, area-scaled channels and slope-weighted hillsides. It drains by construction and calls no projector. The producer is `l3_plains_stage_v151` with four named forms and no free settings; the adapter method is `network_first_form`; schema `district-carver-real-unit-v3` runs only the two floors-follow forms under explicit one-attempt authority.

Real attempt 22 (round ri16) saved all 11,864,181 cells of the inland frame. Independent readback passes: every fixed cell exact, every cell reaches a registered port by strict descent, limits obeyed. Slope and Hurst are inside range; 1 km relief is 17.8 m against a minimum of 18.8 m, so morphology is held. The cause is diagnosed: channel rise summed along each path is pressed under a ceiling, so on a large frame the plain lifts as a whole and valleys come out shallow. The repair (`level_channel_quantile`, form `plains_feathered_graded_follow_level_v1`) removes the size dependence on analytical planes of 25, 50 and 100 km and passes every gate on the frozen fixture, four seeds. It has **not** run on the real frame. Its tested cost is closer valley spacing than on real plains.

The older order (noise heights, channel stamp, projection) and its error gates are closed for new work. Do not resume the er14 bound-source diagnosis, shared-tree selection or error-budget tuning. The historical v6 production manifest remains frozen, planning-only and 25 m.

**Next action:** when the author releases a third real attempt, run it with the level-channel form in a fresh round: new request and approval files, a fresh full-suite pass with input hash, preflight on the registered controls, one candidate, independent readback, one review layout. No automatic retry. Until that release, do not vary the form. Open author decisions that steer the work are listed in the handoff and the decision log.

No generated field is accepted terrain. A passed fixture, a passed readback and a released attempt are three different things.

## Order of work toward production

1. Done on the fixture: the network-first plains form passes the frozen fixture and transfer cases with exact controls, complete drainage and the registered ranges. Keep whole-feature organization and the three like-for-like shape measures beside the four referee numbers.
2. Done for plains: integrated once through the established producer and adapter (v148 to v151), with bit-exact equality between the producer route and a direct constructor call, saved readback, resume and a fresh full local suite at each step.
3. In progress: the real inland comparison. Two attempts are used (one refused before terrain, one completed with relief held). A third needs the author's release. Before any request, every inner guard, the retained-field byte budget, dependency pins and the independent verifier must be ready, and the form must have been run at two or more sizes.
4. In a separately bounded stream, close required class coverage and source banks according to named consumers. Build dispatcher and existing-pipeline tiling/ports/journals from measured costs; validate bounded joins and class transitions. Do not let collection displace the known software failure indefinitely.
5. Preserve accepted mountain/fjord/glacial structure, implement permitted labelled fill, bind the new 50 m stage manifest, and test native coast/marine/land joins. P1f requires final shoreline before sea-polygon extraction and review.
6. Assemble/export/review the complete plate only when bank, class, morphology, novelty, seam, marine, scientific and authority gates pass. Then continue the retained hydrology/climate/refinement cycle and charter delivery.

The full LP plate remains held for the nine no-bank classes. A good inland test is a software milestone, not an exception to that hold. No two-pass placeholder full plate is authorized.

## Method rules from the network-first sessions

These come from the [lessons file](../../ChatGPT/world_model/PLAINS_CARVER_LESSONS_2026-11-15.md) and apply to every later district carver.

- Build the drainage network first and heights from it. Never make heights and then repair drainage.
- Use noise for routing cost and for local variation in gradient, never as a height.
- Authored water levels are fixed (D-8). The coarse height is a placeholder; relief is built upward and the district mean may sit above it. In this route a plains component may rise to twice its 1 km relief target (D-9).
- Take every length and height ratio from a measurement on the qualified examples, and say which. Check that a target belongs to the ground it is applied to: the plains relief target comes from tilted plains, and the inland plain is level.
- Look at a like-for-like plate beside real examples at every step. Report the three shape measures (valley-floor share, height above valley floors, distance to a valley floor) with the four referee numbers. They are comparators, not registered gates.
- Change one thing at a time, keep defaults bit-exact, and run four seeds before saying "passes".
- Run every form at two or more frame sizes before a real run. Anything summed along a path and then capped depends on how long paths are.
- Gate in a verifier only what the method claims. Prove drainage on the raw saved surface with code that shares nothing with the constructor.
- A setting cannot turn one landform into another. A different landform is a different district module.
- Report the cost of a fix with the fix, and state what is unexplained.
- Earth forms may seed up to 20 percent of ground only as warped, combined seeds (D-16). This is not implemented; `reference_use.py` and manifest v6 still forbid it and change only by a deliberate, tested edit.

## District and source requirements

- Normal banks: 7-15 distinct regional examples, each 1,000-5,000 km2, at least 10,000 km2 per bank, at least three continents where possible. Preserve complexity and transitions; prefer useful variety over poor-quality count padding. Area does not cap generated area. The 7,774 km2 donor-area calculation belongs to historical fitting tests only.
- The eleven approved T6 banks alone may use at least five qualified examples when open bare-earth scarcity is documented. No relaxation of quality/sample/total area. D02 front/hinterland and D17 river-mouth/lake-margin are separate banks; D05 is separate from alpine uplands; D06 is extensional basin/range. All eleven rosters/windows are already approved.
- D3 fill is limited to D09 A2-A5, D01 alpine and D15 fjord, with provenance/coverage labels, parent preservation and later re-carving. Its proof gate remains unresolved. Verify instance-level D09 assignment rather than assuming all 43 bindings are implemented from a class overview. No fill for the nine no-bank classes.
- Source acceptance requires appropriate DSM/DTM use, complete eligible support, source lineage, datum, effective resolution, dated imagery, exclusions, roles, uncertainty and permitted use. Preserve uncertainty bands. Source-use acceptance, source count and carver readiness are separate.
- Share support through `reference_use.py` and the [qualified descriptor integration](../../ChatGPT/world_model/DESCRIPTOR_INTEGRATION_2026-11-12.md). Directional differences, slope, moving relief and Hurst are different quantities; do not claim one extractor computes everything. Use the same pinned referee at source and generated ends. Clipped routing is not a qualified drainage-density/catchment target.
- The actual consumer must use the measured evidence. A loaded/validated but unused scalar is not terrain conditioning. Do not introduce invented error weights, absolute Earth-height fusion or calibrated erosion-rate claims without evidence. Audit unused slope/drainage inputs and saturated cuts, but repair them only when they affect the next demonstrated mechanism.
- Natural-border deviation defaults to zero, with authored geography overriding adjacency. Calibrate the no-copy threshold on unrelated within-bank pairs, including rotations/reflections; no hardcoded terrain patch or optimistic untested novelty claim.
- Earthdata is requestable regional coverage; GEDI is calibration, not a DEM. Acquire only for a measured approved-bank gap and named module. Do not repair Earth gaps for their own sake or revisit tiny held windows indefinitely. Use the [D11 consumer draft](../../ChatGPT/world_model/D11_CONSUMER_CONTRACT_DRAFT_2026-11-14.md) as a proposal requiring evidence, not a finished generator or qualified bank.

## Implementation and physical integrity

Search the current code map, registry, scripts and evidence before writing. Record the closest reusable components and why an extension is needed. Maintain one production pipeline, one descriptor framework, route v3, checkpoint_v2, owned_process_v3 and the existing tracked-run mechanism. New producer versions come from patchers with exact default/null proof and one lever per version. Select versions from pins and decisions, not filename order. Keep world geography/constants in profiles/worlds configuration and classify profiles in the INDEX.

Keep authored features and prescribed hydrology exact. Before a proposal affects them, present concrete overlap, implications and alternatives. Numerical collars, historical source trees and incidental coarse receiver paths are not authored geography. For this regression, preserve the explicitly frozen controls and limits; do not silently remove them to obtain a pass.

Use physical metres/km2 and registered spherical geometry, latitude-dependent lengths and areas. No pixel constants masquerading as physical distances. Pass native coordinate floats where the geometry contract requires them. Record spacing, CRS/datum, masks and units. Preserve deterministic seeds and bit-identical replay. Fail typed contracts before expensive work. Publish atomically or through the existing streaming checkpoint with hash readback; never suppress exceptions or rewrite COMPLETE records to conceal failure.

State cells, bytes per field, peak named arrays, native workspace and retained volume before adding an array path. Current inland retention is 22 fields/100 bytes per cell; the older 16-field/68-byte estimate is not its cost. Design whole-plate tile boundaries, ports and storage around measured whole-run behavior. Preserve mixed line endings and provenance-bound bytes; new documentation must not normalize whole historical files.

## Execution and host constraints

- Intended-short tests have a 600-second **per-job ceiling** with stated expected time and actual-use accounting. No repeated small time request; no mandatory 600-second reserve or banked unused seconds. It does not authorize terrain, layouts, installs, downloads or storage increases. Read the ledger rather than stale copied balances.
- Current short tests use four CPUs, one numerical thread, 4 GiB and the 64 GiB C: free floor; the ri16 launcher allows non-candidate jobs 8 GiB, and candidate jobs 16 GiB and 900 seconds only under a released attempt. The standing general 32 GiB limit and separately approved real-unit allocations are distinct. D5's 60% aggregate resources applies to production, not unspecified proofs. Do not reinterpret a job cap as a universal limit.
- Use the isolated project numerical venv, not system/User-Roaming Python. Clarabel must import or the test fails. Use the existing GIS environment for GIS libraries. No dependency installation is implicitly approved.
- Use the existing owner from PowerShell with absolute resolved paths; create only the parent, leave worker `out`/`work` fresh, and keep the report stem outside the output parent. Thread variables are one. Retain traceback receipts because the owner does not preserve all stderr. Run the full suite directly/in-process in the owned worker, avoiding the extra launcher that exhausted the Windows process quota.
- Preserve component/checkpoint/production guards and EARTH_WORKFLOW_HOLD. Exact scoped exceptions do not remove defaults. Host instability requires checkpoints and bounded, authorized retry with exact comparison, never silent reruns. Long jobs use detached logs only within approved scope.
- F: is available through configuration for all-stage production retention. Check actual free space at launch; old measurements are historical. Audit retention after 50 GB of new payload; file counts are not execution stops. No unsolicited deletion/move.
- One writer per file/ledger, atomic publication, owner-identifying locks, documented manual stale-lock handling. Check active jobs and concurrent changes. No editing running scripts, moving another session's branch, or Git garbage collection. Integrator designs; runners get written bounded briefs and the lowest authorized capable model. Ask before any required unapproved substitution or Opus work.
- No em dashes in new code, docs, comments or messages.

## Checks before claiming success

For a diagnosed defect: preserve the failing input, show the invariant failure with the smallest discriminating fixture, then repair and test the default path. New numerical logic needs boundary/partition/unhappy cases and an independent oracle. Use count boundaries 4/5/6/7/15/16 and area 999/1000/5000/5001 km2 when relevant. Do not add mirrored or ceremonial tests.

Check every applicable cell/edge or justify an independently complete population check: exact fixed controls, original errors separately, physical displacement/cuts, no final conditioning raises, raw routes and witnessed port reachability, descriptor support and ranges, landscape organization, seams and novelty. Preserve requested and realized stages. Read saved outputs independently; producer success flags are not verification. A green suite is software evidence, not terrain or source acceptance.

For checkpoint/concurrency changes, exercise interrupted writes, forced kill at commit boundaries and exact resume, double launch, stale lock refusal, and readers seeing an old or new generation rather than mixed state. Use realistic wall limits. Investigate a timeout rather than repeatedly increasing a guessed small allocation.

Before push, production changes require the complete local v5 suite with dependency preflight and no unexplained skips, run under the owner. Evidence/docs-only changes may carry an applicable pass **only after verifying every tested source identity and the complete file set**. Current baseline is 472 tests/zero skips, not a permanently expected count. Report actual fresh versus carried evidence and platform. The production-readiness result is expected to remain valid-but-not-ready/not-authorized; never make it green by editing frozen hashes or waiving gates.

Review the full scoped diff for absolute paths in executable logic, unit errors, swallowed exceptions, accidental scope/threshold changes and em dashes. Preserve unrelated user edits. Run diff checks and the repository hook. Commit coherent changes and local attestations, push and verify the exact head. **No GitHub Actions tests:** 13 November author policy supersedes old CI instructions. Merge only with applicable local evidence and existing authority. Publication is not terrain launch approval.

## Progress, audit and stopping rules

Keep one compact running work record. Before work: stage/defect, hypothesis, frozen inputs, invariants, expected seconds/bytes, pass/fail criteria. At meaningful results: timestamp, action, receipt, observation versus interpretation, next decision. Before direction changes: state what evidence invalidated the old approach. Do not create a second reporting system or confuse message time with owned execution.

At closure use the established close/inventory protocol once, account all successful/failed/pre-owner work, and update the dated record, README/current handoff and pointer documents. Report commits/pushes, evidence, test applicability, unresolved limits, actual seconds/bytes and remaining live balances. Separate implemented, tested, scientifically validated and author-accepted claims. Name the next action and its pass/fail condition.

Apply these stop conditions:

- Two failed fix attempts: stop variants, record symptom/behavior/hypothesis and the smallest discriminating test. No fresh seed, higher cut limit or wider morphology range as a substitute.
- The projector line is closed: no shared-tree selection, error-budget tuning or bound tracing against a noise request.
- A defect that a plane or a fixture can show is not to be looked for with a real attempt.
- Missing named consumer or measured gap: defer acquisition, new abstraction, refactor or polish. Do not make source collection the default response to a generator failure.
- Known fixture fails: no real terrain attempt to rediscover it. No expensive run before guarding the full call chain and publication size.
- Passed applicable checks and unchanged inputs: do not repeat testing merely to spend the ceiling. No small-second permission loop.
- Settled author decision: do not re-ask. Sources/plates demonstrably meeting existing qualifications are accepted under the standing policy; unresolved exceptions and resources retain their own gates.

Audit on request with [v5](CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v5.md), preserving TA IDs and the prior cutoff. An audit is a bounded decision aid, not another unending workstream. Prefer the next decisive terrain result over documentation expansion once the necessary evidence and handoff are clear.

## Session task

Use the author's latest task as scope. Unless redirected, the next task is the third real inland comparison with the level-channel plains form, and only after the author releases the attempt, the review layout and the storage. Done for that bounded task means a saved candidate with an independent readback, the four referee numbers and the three shape measures on the plain, one inspected review layout, and a stated next decision. Done for the production objective means working, tested, reusable code producing the accepted LP land and marine detail under the stated gates, with retained stages for refinement. Do not claim the larger objective complete because the bounded task passes.
