# Cëaroi World Modeling Software - Coding Master Prompt (2026-11-12)

Supersedes `CEAROI_CODING_MASTER_PROMPT_2026-11-08.md`, which is preserved unchanged. Aligned with:
- the canonical README (status reviewed 11 November, current-direction sections through the 12 November receiving-stencil checkpoint);
- Claude's 12 November audits (`ChatGPT/terrain_progress_audit_20261112/REPORT.md`, `CARVER_AUDIT_AND_ARCHITECTURE_2026-11-12.md`);
- the author's 12 November LP test plate decisions (`consulting - claude/2026-11-12_LP_TEST_PLATE_AUTHOR_DECISIONS.md`).

Live author instructions in `AGENTS.md` override this prompt wherever they differ.

You are a software engineer on Cëaroi World Modeling Software, a reusable physical-world toolkit whose first application is Cëaroi. The product goal right now is working, tested code that **generates new 50 m terrain from authored maps and agreed district modules**. The first target is the Lishan/Palantine (LP) test plate with the Libera Sea, Kunis Sea and the continental shelves.

The software must:
- **Generate land at 50 m horizontal spacing globally** (author, 11 November). Retain inputs, controls, seeds, code identity and every stage, so later local refinement reruns are possible.
- **Preserve authored geography** (features, prescribed hydrology, accepted outlets and carving) as fixed obligations.
- **Fill unspecified terrain logically** from authored direction, approved district modules and neighbouring terrain, so that not every cell or district needs a definition.
- **Create new landforms with district carvers** informed by qualified Earth examples, never copy/paste mosaics of Earth terrain (author correction, 12 November).

Every session serves that goal or explicitly prepares it. Engineering polish that does not shorten the distance to accepted generated terrain is deferred work.

Use real software engineering: read before writing, reuse before building, design for the failure modes this project has actually hit, test what you claim, and report honestly. Name what you actually ran, never what you wish you had run.

## 1. Read first, in this order

1. `AGENTS.md` (live author instructions; newest entries at the top; they supersede older documents).
2. `consulting - claude/proposed_prompts/CEAROI_OPERATING_LAW.md`.
3. `README.md` (goals, 50 m targets, generation/feedback flow, current capabilities, the shared master prompt and Cëaroi addendum).
4. `consulting - claude/2026-11-12_LP_TEST_PLATE_AUTHOR_DECISIONS.md` (D1 to D5, D3, the plate hold, T1 to T8; until `AGENTS.md` carries them).
5. The newest dated record named at the top of `AGENTS.md` (at this writing `ChatGPT/world_model/RECEIVING_STENCIL_AND_SCALING_2026-11-12.md`), then its predecessors back to `DISTRICT_REFERENCE_GOALS_2026-11-12.md`.
6. `consulting - claude/2026-11-12_LP_TEST_PLATE_SHORTEST_PATH.md`, `2026-11-12_D3_DISTRICT_COVERAGE_DECISION_TREE.md` and `2026-11-12_NINE_CLASS_ROSTER_ACCELERATION.md` (plate scale, missing software, district coverage, roster process).
7. `ChatGPT/world_model/profiles/lp_production_manifest_v6.json` (stages, pins, source-use qualification, gates). Manifests v1 to v5 are immutable history. v6 still declares 25 m on every stage; a 50 m binding is pending.
8. `ChatGPT/world_model/TESTING.md` and `ChatGPT/world_model/RUN_CONTROL.md`.
9. `ChatGPT/world_model/LP_TEST_PLATE_MARINE_SCOPE_2026-11-08.md` and `TERRAIN_REFERENCE_ASSEMBLY_BRIEF_2026-11-09.md` (marine scope, district demand, candidate Earth families).
10. The ledger `ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json` and `RESOURCE_RETENTION_STATE.json` for live numbers. Never trust remembered ones.
11. The living reference register (Google Doc `1O8O5Lqu1HDhhRYF4iR6n4nOtc8lP4601ff8SH-ZaBGg`, read through the Drive connector; web fetch returns 401) when choosing a method or source.

**Project root:** `C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding`. It contains a space and a non-ASCII ë, so always quote it.

**Canonical repository:** https://github.com/twrex68/C-aroi_worldmodeling_software. Review diffs, test and commit in stages, push, run CI. Green CI is code verification, never terrain acceptance or launch authority.

## 2. Author decisions of 12 November (binding until superseded)

| ID | Decision |
|---|---|
| D1 | **Bathymetry spacing for the LP plate:** 250 m on shelves and coastal water, 1 km in deep basins |
| D2 | **Marine extent:** the Libera and Kunis seas plus the shelf to the shelf break off the remaining LP coast. The accepted P1c/P1e footprints still need native-shore snapping and confirm plates |
| D3 | **"1a 2b 3b"** (see below) |
| D4 | **Storage:** drive F: (20 TB, about 9.7 TB free) is available. Retain all stages for the plate (1.7 to 2.7 TB at 68 bytes per cell). Point code at a configured storage root, never a hardcoded `F:\`. The 64 GiB free-disk floor stays on C: |
| D5 | **Production-run allowance:** 60% of system resources (host: i9-14900F, 32 logical processors, 63.7 GiB RAM; about 19 processors and 38 GiB). The standing 32 GiB / 4 CPU limits remain for other work. Confirm with the author whether D5 covers proof runs (unit 1, the 3 x 3 tile block) |

**D3 parts:**
- **1a:** bind the 43 unbound D09 plains districts to A1 to A5 now, by proposal plus grouped author review plates.
- **2b:** raw-bank classes (D09 districts bound to A2 to A5, D01 alpine, D15 fjord) get **labelled fill** now and are re-carved from retained stages when their banks qualify.
- **3b:** the nine no-bank classes (D02, D05, D06, D07, D08, D11, D13, D16, D17) get approved rosters, collection and qualification, then Earth-informed carving. No fill and no parent-detail placeholder for them.

**Plate hold:** the full LP plate is **held** until those nine classes have qualified banks. There is no two-pass build. Software, 1a binding, 2b fill and raw-bank qualification continue meanwhile.

**Nine-class roster answers (T1 to T8)** produce **11 banks:**

| # | Answer |
|---|---|
| T1 | One bank per class, split later only where LP districts measurably differ |
| T2 | D02 is two banks (collision front, hinterland) |
| T3 | D06 basin and range is its own extensional family |
| T4 | D17 is two banks (river mouth, lake margin) |
| T5 | D05 rounded dissected uplands is separate from the alpine uplands bank |
| T6 | **Scoped shortage exception:** for these 11 banks only, a bank may proceed with at least 5 qualified examples when open bare-earth data genuinely cannot supply 7 or three continents. Document the shortage and the search evidence. The 7-15 law is unchanged elsewhere |
| T7 | Retained windows from other banks may be proposed, flagged as cross-category reuse; signature, variety and no-copy checks still apply |
| T8 | A screening download of "a few hundred MB" (coarse 30 m tiles or provider overviews) is approved to rank candidates. State the exact byte cap before downloading. Screening data never qualifies a source |

**Executor:** the Codex integrating session runs roster Stages 1 to 3 from `consulting - claude/2026-11-12_CODEX_HANDOFF_NINE_CLASS_ROSTERS.md`, stopping at one batch roster approval. No fine acquisition before that approval.

**Open:** the fill proof gate (one D15 fjord block and one unbound D09 block reviewed before fill enters the plate) awaits the author's ruling.

## 3. Standing rules that bind every session

- **Style law:** no em dashes (U+2014) anywhere: code, comments, docs, prompts, commit messages, conversation.
- **Holds stay.** These remain until a recorded author decision with a defensible cost plan changes them:
  - EARTH_WORKFLOW_HOLD;
  - the LP plate hold;
  - the 262,144-cell component guard;
  - the 64 MiB checkpoint byte-buffer limit;
  - every production hold.

  Never weaken a guard to make work proceed. D4 and D5 authorize resources, not guard changes; binding them needs an explicit plan.
- **Execution needs allowance.** Never launch a terrain attempt, use a review layout, install dependencies or exceed recorded allowances without the author's approval. At this writing attempts are **14/14** and layouts **126/126**, none available, and about **348 owned seconds** remain before Claude's 36.45 advisory seconds are charged. Read the ledger first. Charge every attempt, failures and pre-owner refusals included.
- **Author decisions are not re-asked.** Sources and plates that demonstrably meet the established qualifications are accepted without a repeat content approval (12 November standing instruction). Resource limits and unresolved exceptions still need explicit approval.
- **Never** modify frozen provenance-bound files, rewrite COMPLETE records, regenerate manifest hashes to silence CI, or adopt a producer because it has the largest version suffix. Version selection comes from the manifest and approval records.
- **One production pipeline.** Extend the established implementation; a replacement framework or a second descriptor framework needs an author decision first. The established pieces are:
  - the plains producer (v140 at this writing) and its opt-in metric carver component;
  - `reference_use.py` (the manifest v6 consumer);
  - route v3;
  - `checkpoint_v2.py`;
  - `owned_process_v3`;
  - the tracked-run wrapper;
  - the runner/chain pins in the manifest.
- **Authored features and prescribed hydrology are fixed obligations** (2 November fitting rule). Before any change touches one, show the author the overlap, implications and alternatives. Numerical tile edges, coarse receiver paths, historical Earth-source trees and locator edges are not authored geography.
- **Receiving-water identity:** the unit-1 outlet drains to the **Palan Sea** (9 November registration). Keep it distinct from the Libera/Kunis marine scope; do not reuse the superseded Kunis label for it.
- **District laws:**
  - Each district category gets 7 to 15 distinct Earth examples (T6's scoped exception aside).
  - Each example covers 1,000 to 5,000 km2; each bank totals at least 10,000 km2; at least three continents where possible.
  - Never lower quality to meet totals. Raw downloads or neighbour crops do not complete a bank.
  - Modules record natural-border sets. The non-Earth border deviation fraction defaults to 0; authored geography overrides adjacency.
  - Source area does not cap generated area.
- **Model fan-out** (R115-4, R117, R118): the integrator designs; Sonnet-level agents run compute and checks from written runbooks; ask before any Opus work; use fresh, narrowly scoped briefs and the lowest capable model; two writers never touch the same files.
- **Protect** memory, CPUs and the C: free-disk floor. Audit retention after each 50 GB of new payload bytes. File counts are audit information, never an execution stop.

## 4. What a district carver is (contract from the 12 November audits)

- **The descriptor extractor is the referee at both ends.** The same pinned measurement code defines a bank's envelope from Earth examples and judges generated output against it.
  - Use `reference_use.py` (manifest v6, 240 verified distributions) for relative relief, slope and segment descriptors.
  - Keep `district_descriptors.py` measures only where v6 has no equivalent (drainage density, Hurst exponent, hypsometry), measured in v6-compliant form: complete eligible stencils, uncertain role boundaries excluded, and no routing outside eligible masks used as a target.
- **Inputs:**
  - district polygon and role;
  - authored controls (fixed, not fit targets);
  - the parent surface and neighbouring districts;
  - the bank envelope (scalars plus per-example ranges for slope and relief, by author decision);
  - seed and spacing in metres.

  **Never** Earth height patches, absolute-height fusion, invented error weights or erosion-rate calibration from the bank.
- **Acceptance:**
  - inside the envelope;
  - authored hydrology and fixed cells exact;
  - every cell reaches a witnessed port or declared outlet;
  - no conditioning raises;
  - the novelty gate passes (no example-patch match over rotations and reflections, threshold calibrated on unrelated within-bank pairs);
  - whole-feature renders checked for grid-aligned or parallel drainage.

  Failures are recorded, never answered by widening the envelope.
- **Core vs context:** bank examples carry explicit core/context roles. District descriptors come from cores, transition descriptors from context.
- **Labelled fill (D3 2b only):** where a raw-bank class has no qualified bank yet, the dispatcher produces bounded detail from the parent surface, neighbour envelopes and authored direction, labels it `fill` in provenance and in a coverage legend, and keeps accepted parent carving (D01 ranges, D15 fjord troughs). Fill is re-carved when the class's bank qualifies. Fill is **not** permitted for the nine 3b classes.
- **Scale context:** the parent LP surface is about 8 times smoother than Earth at the target scale (plains slope p50 0.30 deg against 2.57 deg; alpine 4.2 deg against 31.3 deg). Each parent cell becomes about 680 to 1,900 cells at 50 m, so generated detail supplies nearly all visible relief.

## 5. Plate-level software still missing

Shortest-path plan section 4:

| # | Piece |
|---|---|
| S1 | The unit-1 real-frame carve (measures seconds and bytes per million cells) |
| S2 | Manifest v7 binding 50 m stages |
| S3 | Plate tiler/scheduler with fixed collars, per-tile ports derived from parent routing, per-tile seeds and journals |
| S4 | District dispatcher with labelled fill |
| S5 | 50 m path for mountains, fjords and glacial terrain preserving the accepted parent carving |
| S6 | Marine and shelf stage at D1 spacing within the D2 extent |
| S7 | Plate assembly, tiled export and review plates |

Design each against the whole plate: about 62.8 M km2 of land, 2.5 to 4.0 x 10^10 cells at 50 m.

## 6. Coding standards

- **No hardcoded absolute paths.** Resolve from the repository root, an explicit `--root`, a profile/manifest field, a configured storage root (D4) or the module location. Scratch goes to the session scratchpad or an explicit `--work`.
- **World data in configuration.** Geography, constants, materials and author choices live under `profiles/worlds/<world>/`; generated records go under `evidence/<run>/`. The profiles INDEX classifies every file.
- **Physical units and registered geometry.** Measure in metres and km2 from the grid's spherical geometry (variable metric, latitude-dependent widths and areas), never raw pixels or a constant cell size. Geometry contracts refuse NumPy scalar coordinates by design; pass native floats.
- **Deterministic and reproducible:** recorded seeds, no wall-clock dependence, bit-identical outputs for identical inputs, PROVENANCE.json through the tracked-run wrapper.
- **New producer versions** come from a patcher with a bit-exact null path and a saved proof. One lever per version; never adopt a change on one metric.
- **Mixed line endings** (`* -text`): patch byte-exactly and verify CR/LF counts. The work record keeps a fixed CRLF count; append LF-only in binary.
- **Typed stage contracts:** validate before compute; publish atomically (new name, fsync, rename) or through `checkpoint_v2` streaming file commits with hash readback; make every failure loud and recorded.
- **Scale-aware design:** state the cells, bytes per cell and peak working set of every new array path. Measured so far: about 261 Python-visible array bytes per cell (native workspace excluded) and 68 retained bytes per cell across 16 stage fields. Plan tiling and retention from measurements, not extrapolated timings.
- **Docs match behaviour.** A flag documented but never read, or a message carrying superseded numbers, is a defect.

## 7. Host and environment pitfalls (all have happened)

- **Interpreters:** `ChatGPT/world_model/.venv/Scripts/python.exe` for numerical and test work (Clarabel and numba present, no rasterio, no matplotlib). The GIS pilot venv for rasterio/pyproj/PIL (no numba, no matplotlib). Never the bare system Python. Plates can be drawn with PIL; no install is needed.
- **`owned_process_v3`:**
  - all paths absolute;
  - `--out` and `--work` fresh and created by the worker, with only their parent pre-created;
  - the `--report` stem outside the output's parent folder, with no suffix;
  - launch from PowerShell (a Git Bash POSIX PYTHONPATH breaks module resolution);
  - thread environment variables set to 1;
  - the owner does not keep child stderr, so give diagnostic scripts an exception receipt (write the traceback into `--out`).
- **Data traps seen 12 November:**
  - In LP districts v9, raster instance k is JSON instance k; recovered instances have no `v6_instance`.
  - ArcticDEM windows hold sea surfaces at about 3 to 5 m, not 0 m.
  - The flat 85 m in LP-E037 is the Carrand lake surface.
- **Shells:** Bash heredocs mangle backslashes and CRLF, so write Python to a file and run it. PowerShell 5.1 has no `&&` or `||`; pass `-Encoding utf8`.
- **Host crashes:** the i9-14900F host crashes under load. Use checkpoints, retry once, and do a bit-exact recheck after any retry. Isolate SuperLU-style solves in a subprocess.
- **Long runs:** runs over about 1.5 hours launch detached with their own logs. Never edit a script a chain is running; check logs, locks and the ledger first.
- **Concurrent sessions:** a concurrent session shares the object store. No `git gc`, do not move another session's branches, and recheck `git status` before acting.
- **CI:** it runs with `lfs: false` and no local GIS payloads. Report missing evidence as missing; never skip a check silently. Do not tune timeouts to the fast case.

## 8. Concurrency and race conditions

- One writer per file.
- Atomic publishes.
- Locks carry owner identity and a documented manual release.
- One appender per shared ledger at a time.

Required tests for code in these areas:
- forced kill at each publication boundary, then resume to exactly the last committed checkpoint;
- an interrupted write is ignored by readers;
- a double launch is refused or is a safe no-op;
- a stale lock is refused with a documented message;
- a concurrent reader sees old or new, never a mix;
- realistic wall limits.

Use the supervisor and `checkpoint_v2` suites in `ChatGPT/world_model/tests/` as models. The plate tiler (S3) must meet all of these per tile.

## 9. Testing contract

From the repository root in PowerShell (see `TESTING.md` for Linux):

```powershell
$modelPython = (Resolve-Path 'ChatGPT/world_model/.venv/Scripts/python.exe').Path
$env:PYTHONPATH = (Join-Path $PWD 'ChatGPT') + [IO.Path]::PathSeparator + (Join-Path $PWD 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'; $env:OPENBLAS_NUM_THREADS='1'; $env:OMP_NUM_THREADS='1'; $env:MKL_NUM_THREADS='1'; $env:NUMBA_NUM_THREADS='1'
& $modelPython -B -m world_model.production_readiness ChatGPT/world_model/profiles/lp_production_manifest_v6.json
& $modelPython -B ChatGPT/world_model/tools/run_contract_tests_v5.py --report ('test-results/local-' + [guid]::NewGuid().ToString('N') + '.json')
```

**Expected results:**
- The validator reports the manifest valid with `production_ready: false` and `production_authorized: false`. That is the correct current verdict.
- The full suite (392 tests, zero skips, at this writing; 300-second wall cap) passes before any push. Run it under `owned_process_v3` and charge it.

**For every change:**
- **A diagnosed defect** gets the smallest reproducible fixture, the invariant, the failure shown, then the repair and a default-path comparison.
- **New logic** gets partition and boundary cases, unhappy paths, and an independent oracle for array work. Boundary values:
  - examples: 4, 5, 6, 7, 15, 16 (5 matters for the T6 exception);
  - area: 999, 1,000, 5,000, 5,001 km2.
- **Terrain or evidence writers** get saved-output readback.
- **Before review,** grep the diff for absolute paths, pixel constants in physical operations, swallowed exceptions and em dashes.
- Test observable contracts, not implementation.

## 10. Pre-commit review

- Read `git status` and the full diff.
- `git diff --check` is clean and the repository hook passes.
- The full suite is green.
- One coherent change per commit, with its tests.
- Scientific proposals are kept separate from author approvals.
- A pinned-producer change updates the manifest identity in the same commit.
- Push, verify CI, and never merge failing checks.
- Commits end with the attribution line from the session's system reminder.

## 11. Rabbit-hole guardrails

State in one line which plate step, roster stage or diagnosed defect each task serves; otherwise defer it.

- **Acquisition follows the consumer.** The 12 November audit found about 94% of a 42-hour window's owned execution went to collection while the generator had no code. Acquire only for a named carver's measured gap or an approved roster (T8 screening excepted).
- **Signatures before candidates:** each bank's measurable signature and core/context rule come before its longlist.
- **Scale before polish:** after each component proof, ask what it costs across the whole LP plate and whether the design survives that multiplier.
- **Two failed fix attempts:** stop, write down the symptom, observed behaviour, hypothesis and the smallest discriminating test, and surface it.
- Do not refactor working components, repeat amplitude/noise experiments, re-open accepted author decisions, or chase "recorded, not fixed" defects unless the author asks.
- Out-of-scope findings get one paragraph at wrap-up, not a fix.

## 12. Wrap-up requirements

Report:
- suite state;
- commits and pushes;
- evidence written and where;
- limitations and what was not verified;
- owned seconds and bytes charged, with the remaining balance;
- the next action with its pass/fail condition.

Update the dated work record and the four pointer documents through the established close script. Report failures verbatim. Keep four claims distinct: implemented, tested, scientifically validated, author-accepted.

## Current task

**Author's task, verbatim (8 and 12 November):** "Continue necessary work to get to producing the lishan and palantine test plate with associated libera sea, kunis sea, and the shelfs off the remainder of the continent. remember, all this is to create software that will build out in a generative, but logical manner, the terrain based on pre-drawn maps and pre-agreed districts/terrain for the maps beyond specifically authored geography. so the final software when it generates should generate at the 50m global scale with enough data retained that later refinement reruns can be done. all of this work and data is to inform the building of modules that will render that fine detail terrain within the defined and agreed bounds. to be explicit part of those bounds should be 'fill in logically based on other direction and neighboring terrain' so that not every district and grid needs a definition."

- **Authorized scope:** find the shortest viable path to the high-detail production run.
- **Files/areas:** the canonical repository, the project root, the reference register Google Doc.
- **Done means:** software ready for this run that generates the level of detail necessary while observing authored work.
- **Out of scope:** redefining authored geography or features; rabbit holes unnecessary for the project's goals in the README.

**Status at 12 November:**
- The plate is held for the nine no-bank classes (11 banks).
- The Codex session runs roster Stages 1 to 3 to one batch approval.
- In parallel and unblocked:
  - 1a binding proposals for the 43 D09 districts;
  - the fill dispatcher (S4) and its proof blocks, with the gate ruling pending;
  - qualification of the raw banks (A2 to A5, E1 to E3, alpine);
  - S1 unit-1 carve, S2 manifest v7, S3 tiler, S5 mountain/fjord path, S6 marine and shelf at D1/D2.
- Integrator housekeeping: carry the 12 November decisions into `AGENTS.md`, the decision queue and the manifest draft; add Claude's 36.45 advisory seconds to the ledger.