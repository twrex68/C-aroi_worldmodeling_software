# Handoff: detailed bathymetry, then the medium land-tuning update (S12, 2026-10-01 late evening)

**From:** the S12 integrator (Opus, session of 2026-10-01).
**To:** the agents who run the bathymetry phase and the medium terrain/hydrology update — a receiving integrator (Opus), the
design agents it starts, and the Sonnet runners and checkers that execute (R115-4).

**The author's request (verbatim):**

> *"before running the real recipes write a handoff for the bathymetry and fine land tuning feedback run to be done by other
> agents."*

The **hand-over point is the first run of a REAL marine recipe**. Everything before it is done or in flight in the sending session
(§3), and everything from it on is yours. The "fine land tuning feedback run" is the **medium update** that the author ordered:
`ChatGPT/s12v2 audit/medium_handoff_v1/`. It runs AFTER the marine phase and feeds back into the coasts, the marine products
and the stitch (R114-10).

This document does not replace the two governing packages. It binds them to the actual state, rulings, files and lessons of
2026-10-01. Where a summary here differs from the author's exact words, the author's words and the ruling chain win.

---

## 0. Reading order (read all of it before designing anything)

1. `prompts/CEAROI_MASTER_PROMPT_physical.md`, the standing master prompt (§2 ask-don't-decide on art; §3d provenance).
2. `AGENTS.md`. The newest entries are S12-10 and S12-11.
3. The rulings of this stretch:
   - `AUTHOR_RULINGS_2026-10-01_R114.md`: the order of work, R114-10;
   - `_R115.md`: the trenches; R30-2 deferred; **R115-4, the division of work**;
   - `_R116.md`: the B3 band; B10 exact; **the reef widths 4 / 10 / 18 km**; **LP's R13 fjords opened**; LP-ISL-141;
   - before those, R107 (**the 1,100 m sea-cliff limit**), R108 (the land figure, collapse), R109 (**reefs**: rule A, the types,
     Titha's inlet, bays) and R110–R113.
4. **The bathymetry package:** `ChatGPT/bathymetry_creation_instructions_20260925/CLAUDE_START_HERE.md`, then
   `BATHYMETRY_CREATION_INSTRUCTIONS.md`, `CURRENT_STATE_AND_AUDIT_CROSSWALK.md`, `REFERENCE_AND_FEATURE_ATLAS.md` (14 recipes,
   25 feature families) and `PROTECTION_AND_BUILD_CONTRACT.json`.
5. **The medium-update package**, read in full: `ChatGPT/s12v2 audit/medium_handoff_v1/CLAUDE_START_HERE.md`,
   `HANDOFF_PLAN.md`, `AUTHOR_REQUEST.txt` (the author's exact words and three follow-ups) and `SOURCE_MAP.md`.
   **This package also governs the PROCESS of both phases:**
   - logical worker packages;
   - an independent reviewer;
   - one integrator;
   - representative pilots;
   - a measured compute pre-flight;
   - one affected full tile before scaling.
6. `CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md` §4, **F80–F87**:
   - F80: the eleven sheets' final candidates;
   - F81: Stage H;
   - F82: the Stage I proposal;
   - F83 and F84: the bathymetry front and its independent review;
   - F85: the front v2;
   - F86: the base stitch;
   - F87: the pre-flight results.

   Also §6, defects **D29** (integrity sensitivity), **D34**, **D35** and **D37** (the routing QA's year basis).
7. `AUTHOR_DECISION_QUEUE.md`: batches 27–29 (answered), and the open items in §7 below.
8. The workspaces in §4. **Read the runbooks and specs whole.** They carry the gates.

## 1. Who does what (R115-4, R14-5; binding)

- **The integrator (Opus)** designs or commissions the designs, issues every runbook, checks every Sonnet report before
  anything enters the record, and **alone** edits the root files:
  - the rulings;
  - AGENTS;
  - the manifest;
  - the audit;
  - the handoffs;
  - the decision queue;
  - the production pointers.
- **Design agents (Opus)** write producers, patchers, specs, gate definitions and runbooks. They run only small smoke tests.
- **Sonnet runners** execute a runbook exactly. They run tracked runs (`c1_tracked_run_v2.py`), **one tracked run at a time**, and
  report numbers without ratifying.
- **Sonnet checkers** are independent of the runner. They recompute from the files with their own code.
- **The independent reviewer** is the package's Worker E role, as Reviewer R1 did for the front (F84). Use one before production and
  one before acceptance.
- **Ask, don't decide, on art:**
  - anything visible that the author has not ruled goes to the author as a plate plus a batched question in the queue;
  - proposals are labelled [PROPOSED];
  - tolerances are frozen BEFORE the run and never relaxed after a failure.

### Tool lessons from this session

- **A subagent cannot write a report file** (the tool refuses it). It returns the report as text. The integrator then writes the key
  numbers into the audit at once, because the transcript is temporary (F87 is the example).
- Runners run long steps with `run_in_background` and wait with Monitor. They never use sleep loops.
- On Windows, one Python step shows as 2 `python.exe` PIDs (launcher plus worker).
- Write every file with the Write tool. **Bash heredocs mangle `\n` and backslashes** (F76). Patchers live in `_s12_patchers/`, use
  exact anchors asserted once, and have a `--check` mode.
- **Never edit a script that a run is using.** Every change is a new version under a new name. Never point `--work` at the archive.
  Never overwrite a generation.
- **The host CPU (an i9-14900F) crashes at random.** Rerun once and bit-compare. A step that dies twice is a STOP.

## 2. The state of the inputs

### 2.1 Land: the final candidates (F80 / F81)

Each sheet's heights are `rf1/drainage_integrity_<tag>_<slug>/<slug>_elev_integrity.npy`, plus its partition.

| tag | sheets |
|---|---|
| `20261001_c2` | Ela Tarëm, LP, Arisca-Ulthwain, Alturasia, Kal Torith |
| `20261001_r2` | Karas Guran, Kethara |
| `20261001_c1` | Kal Ushar, Maris |
| `20260929_r1` | Sironia |
| `20260929_v1` | Polnaria |
| `20261001_v2` | Farhold group (`farhold_group`) |

- Every sheet carries the **1,100 m sea-cliff collapse** (R108-1), the spike grade (R110) and the seam grade (R106).
- The polar rules are already in every sheet since heights v13. **The stitch verifies them only; it never re-applies them** (F82).

### 2.2 The base stitch `20261001_b1` (F86; RUNNING at writing)

The chain is `scripts/c1_stageI_chain_v1.sh 20261001_b1`. The runbook is `agent_N/RUNBOOK_stageI_v1.md` (52f073bf…). The log is
`logs/stageI_20261001_b1.log`.

**Steps A–C passed by 19:45, when step D (the master) started.** The products, in `rf1/`:

| product | content |
|---|---|
| `clip_coast_20261001_b1_cc_{arisca_ulthwain,lp,karas_guran}` (+ partition / integrity / QA / plates) | the four completed clip coasts, incl. Larens Island |
| `world_stitch_manifest_20261001_b1` | the input manifest, grid and datum, ownership, field schema, resampling contract, tile dependencies |
| `world_stitch_20261001_b1_v2` | the 65 km grid 481 × 1024, physics mask v2, caps, pockets, **`relief_set.json`** (R114-9 canon figures) |
| `world_master_20261001_b1_v1` (+ `_replay_`) | **THE DETAILED MASTER: 93,368 × 43,766 (~707 m), 1,012 tiles of 2,048 px, land / water layers only** |
| `world_raster_2km_20261001_b1_v1` (+ `_replay_`) | the 32,768 × 15,360 map grid by exact area aggregation |
| `connectivity_ledger_20261001_b1_v2` | lakes, fjords, protected items (the Minith contract with its sha256, Titha's bay, the Sil craters, the Riftlands), clip coasts, **`bathymetry_interface`** |
| `stitch_rechecks_20261001_b1_v2`, `plates_stitch_20261001_b1_v2` | the gates and the plates (`Review/overlays and ai output/S12_stitch_v2_base/`) |

**What the bathymetry receives** from the master:
- `f_dry`, `f_lake` and `f_ocean`, with closure exact;
- `z_dry`, `zmax`, `zmin`, `water_level`, `owner`, `water_class` and `lake_uid`, plus the valid and coast bits;
- the map grid, physics mask v2, the ledger's interface and protected sections, and the caps.

Known, by ruling:
- the 603 R6-3 cells stay sea;
- Kal Torith's tip is off-grid;
- the Farhold foreign gap is recorded;
- bed v7 is a reference only;
- LP-ISL-141 is accepted at −36% (R116-5);
- the lake ports are for the hydrology stage to reconcile.

**`fjords_connected: false` is EXPECTED in b1.** LP's two R13 fjords are still sealed by the R12 sill (ADQ-181). R116-4 opens them
in the delta stitch `20261001_b2` (§3).

**No stitch product is a production pointer** until its Sonnet checker (runbook §8) and the integrator pass it. Check the manifest
for the pointer state.

### 2.3 Not inputs

The September stitch `world_stitch_20260921_v1` and bed `bathymetry_20260922_v7` are references only (R114-7). The bed-v8 ridge
experiment is excluded.

## 3. In flight in the sending session (at about 20:30 on 1 Oct); how to resume each if that session ends

| item | who | where | done when | if the session ended first |
|---|---|---|---|---|
| base stitch b1, steps D–F (~3–4 h left) | Sonnet runner | log above; `WORK=<scratchpad>/sI` | `== STAGE I BASE STITCH 20261001_b1 DONE`, then G-D…G-F | rerun the same `STAGEI_STOP_AFTER` stage command (tiles resume by dependency digest). **A finalize interrupted half-way is a STOP**: report the folder listing |
| b1 CHECK (runbook §8, C0–C10) | Sonnet checker | `<scratchpad>/sI_check_20261001_b1/` | all C-items pass | launch a fresh Sonnet checker on §8 |
| pre-flight CHECK (§15 + X-1, the R-1 cells) | Sonnet checker | `<scratchpad>/checker_bathy/` | report | rerun §15 |
| **R116-4 LP fjord mouths + the delta stitch `20261001_b2`** (only the LP-dependent tiles recomputed) + `RUNBOOK_stageI_delta_v1.md` | Agent N (Opus design) | `<scratchpad>/agent_N2/` | design + smoke + the two mouth plates (the proposed width → **author**) | restart the design from R116-4 and this table |
| **T0 trench producer** (bed v9 patcher, `RUNBOOK_trench_T0_v1.md`); **reef-width model** (`SPEC_reef_width_v1.md` + the author plate); the **fjord-sill contract**; **tile engine v3** (`b1_preflight_v3.py` + `RUNBOOK_bathymetry_preflight_v2.md`) | Worker B1 (Opus design) | `<scratchpad>/worker_B2/` | design + smoke | restart from `SPEC_trench_rerealization_v1.md`, R116 and F87 |
| after b1 passes | integrator | — | archive every workspace (§9), refresh the registry, write the canon relief figures (R114-9) from `relief_set.json` | do them in that order, with no tracked run active |

**The scratchpad is temporary.** Every workspace above is copied into `intermediates/archive_s12_20260925/<folder>/` after the
stitch, by the tracked archiver (never during a tracked run; read its refused list). From then on the archive copy is the durable
reference. Agent N's 39 GB folder includes the 2 km prototype `full2km/`, which the pre-flight used as a stand-in.

## 4. The bathymetry front: what exists (F83–F87)

Workspace `<scratchpad>/worker_B1/` (to be archived as above). Its record is `NOTES.md` (2094b86b…). v1 files are kept as the
record; the v2 set is the current one.

| file | role |
|---|---|
| `bathymetry_input_manifest_v2.json` | 158 rows; **the 9 base-stitch rows still to be bound** |
| `protection_atlas_v2.json` (+ `_65km_v2.npz`, `_farhold_1km_v2.npz`) | lock / guard / held / eligible classes, the trench locks on the R115 ruled margins, the R30-2 dependency hold (4.50 M km²), the ACC guard (minimum 1,510 km, 335.03–346.01°E), 96 verbatim quotes |
| `province_registry_v2.json`, `province_draft_65km_v2.npz`, `feature_graph_v2.json` | 305 provinces from tectonics, slope, sediment strips and sea-floor basins |
| `reef_ledger_v2.json` | rule A segments; the Solis barrier share 31.5–32.1%; **its widths are superseded by R116-3** |
| `coastal_dependency_ledger_schema_v2.json` | 215 reef-segment and 57 mouth rows. **The seed of `coastal_dependency_ledger.json`** |
| `provisional_mouths_v2.json` | 939 mouths ≥ 1,000 m³/s (D37-corrected basis, both bases kept), each with a confidence. **Provisional: never cemented into fans** |
| `enclosed_waters_v1.json` (+ `enclosed_waters_2km/`) | Palan an open gulf; Holsein semi-enclosed (~400–600 km); Libera ~300–400 km; Kunis control-only |
| `goal_register_v2.json`, `reference_window_catalogue_v2.json`, `pilot_plan_and_preflight_v2.json`, `worker_package_plan_v2.json` | the goals, the reference windows (incl. M02 Borderland), **the pilot order**, the packages |
| `SPEC_trench_rerealization_v1.md` | T0: bed v9 at 65 km; lever sequence R0 null → R3; gates T1–T12; the L4 friction comparison; **coupled climate replay PENDING** (R115-1) |
| `RUNBOOK_bathymetry_preflight_v1.md` | the pre-flight. **RUN (F87)**; part B reruns R-3, R-4 (C4, C5), R-6 and R-7 on the tracked map |
| `install/c1_terrain_routing_qa_v4.py` (+ patcher) | the D37 fix. **NOT installed**: the R-1 proof failed one sub-check (§5) |

## 5. Pre-flight findings that MUST be fixed before any real recipe runs (F87)

1. **Non-local selection breaks tiling.**
   - Halo sufficiency failed at Minith (core up to 200 m on 408 cells: fan heads 163 against 208) and at the Kethara fjord (991.6 m on
     8,102 cells; the distance field differs by 24.6 km).
   - A half-shifted tiling differs from the monolith by up to 40 m.
   - **Rule:** the far field and distance-to-coast come from the GLOBAL pre-pass (R-7: about 15–25 min for the world). Canyon and
     fan heads and every discrete feature come from GLOBAL, position-keyed lists built once before tiling. Operators must be exact to
     position: great-circle distances, position-keyed seeds and noise.
   - The tile engine v3 is being designed (§3). **Halo sufficiency and shifted tiling must be bit-exact before production.**
2. **Locked cells drift by a float32 ulp** (6e-5 to 1.2e-4 m) under the synthetic operators. Locked and guard cells must be masked
   exactly (the original values carried by `np.where`). The gate is diff == 0. Never relax it.
3. **QA v4 (D37):** on Kal Ushar, `zero_where_v3_zero` is false while everything else matches to 1e-7. A checker is locating the
   cells; the suspected cause is negative runoff cancelling to exactly 0 under one scaling.
   - Install QA v4 only after this is explained, and after any gate correction is designed and re-proven.
   - Until then, every QA discharge on record is ×1.6975 high (D37). B1's mouth table already carries the corrected basis.
4. **Planning numbers (synthetic operators, one process).** Expect days of compute for the marine phase, not hours. Plan disk before
   production.

   | halo | median | worst | with replay (worst) | compressed disk per set |
   |---|---|---|---|---|
   | 425 px | 9.1 h | 14.5 h | 29.0 h | 77.4 GB |
   | 594 px | 11.5 h | 18.3 h | 36.6 h | 97.6 GB |

   - The **×3–5 multiplier for the real recipes is UNMEASURED**: measure it in the pilots.
   - Disk was 309 GB free at writing, before the stitch's ~15 GB and the archive's ~40 GB. Reviewer R1's worst case is 200–300 GB.
5. The census counts, at halos of 0 and 594 px, against the 1,012 master tiles:

   | halo | any ocean | ≥ 50% ocean |
   |---|---|---|
   | 0 px | 909 | 700 |
   | 594 px | 967 | 725 |

## 6. The rulings and defaults in force for the marine phase

| subject | ruling | content |
|---|---|---|
| ocean mean, deep targets | R43-3 | marine mean **3,834 m**; deepest **−12,000 m** (B3); B5 **−11,800 m**; B10 **−11,500 m**, each deepest point exact (R116-2) |
| trenches | R115-1 / 2, R116-1 / 2 | canonical deeps on their RULED margin segments only, with no island rings and depth varying along strike. **B3:** Kethara's WEST margin at **12–35°N** (realized 18.6–34.7°N), with an ordinary trench along the rest of the west margin; the east realization retired. **B10:** Karas Guran's west margin −35..−12° (R47-4: nothing south of −40° or north of −9°). **B5:** the southern continent's south coast. **B7:** ordinary, 6,000–8,000 m [PROPOSED], not depth-locked. **The arc trenches are a recorded GAP.** The coupled climate replay is PENDING |
| R30-2 warm inflow | R115-3 | deferred; only the dependency-derived hold (4.50 M km²) |
| Minith | R42-1, R16 | the authored throat: 100 km section, 2–10 m shoulders and rocks, 60 km passable, −500 m floor; zero change. Approach contract up to 2× the narrowest drawn width (integrator default) |
| northern walls | R65-1 | longitudes 160.0 / 272.1 / 359.6°E, crests and mouths as accepted; zero change |
| circumpolar passage | atlas v2 | the constriction must not narrow (the minimum section ≥ v7's − 1%) |
| reefs | R109, R116-3 | **rule A:** coldest-season SST ≥ 18 °C (the p2c field). **Mouth exclusion:** `20 km × sqrt(Q / 1,000)` for Q ≥ 1,000 m³/s, on the union of both discharge bases (integrator default), always provisional. **Types**, with some Solis barrier and lagoons; **widths: fringing ≤ 4 km, mixed ≤ 10 km, barrier ≤ 18 km (reef + lagoon), varying with warmth, shallowness, island size and type.** The width model goes on a plate to the author before any reef is built. The Solis re-rank on the production winds continues (R-8: the totals are unchanged, the per-island split moves) |
| Titha | R45, R109-1 | the NW fringing reef; **the bay with a narrow inlet** (guard 2.25–3.5 km; the bay stays connected) |
| fjords | R116-4 | LP's two R13 fjords get natural mouths in stitch b2. **Each mouth gets a submerged sill (Norway-calibrated depth band [PROPOSED])**: a marine contract in the atlas |
| sea cliffs | R107-7 | no sea cliff above 1,100 m (illiriac rock); the marine edge must not rebuild one |
| scope | the package | no new hotspot, cone off-track, canonical deep or adopted ridge; no reactivated CB-01; **no climate retune**; the v8 ridge excluded |
| classification | integrator defaults | Palan an open gulf; Holsein a semi-enclosed sea; Kunis control-only; polar caps get no marine product this phase |

## 7. Open author items that touch this work (check the queue for the live state)

ADQ-136 (KT's narrow fjord band), ADQ-137 / D34 (range-front grading; Polnaria's circles), ADQ-138 (small plateaus), ADQ-109 / D29
(integrity limits), ADQ-132 / 134 / 133, ADQ-102…105 / 107 / 108.

The medium package's item 6 asks that these stay VISIBLE as unresolved choices in every candidate, separate from algorithm repair.

## 8. The order of work and the work packages

Every package follows one pattern: design (Opus) → smoke → runbook → Sonnet runner → Sonnet checker → integrator record. Each
author gate is marked **[AUTHOR]**.

### Phase 1: the marine phase (the bathymetry package)

| # | package | gate to pass before moving on |
|---|---|---|
| B-0 | **Bind the inputs.** After b1 (or b2) is checked: `bathymetry_input_manifest_v3` with the 9 stitch rows bound. Re-run B1's binding scripts on the stitch coasts: the atlas rasterized on the fine master, the provinces, the reef ledger, the mouths and the enclosed waters (part B of the pre-flight runbook). The fine-master tile reader is needed here. | every input hashed; one internally consistent manifest frozen |
| B-1 | **T0, the trench re-realization** (bed v9 at 65 km, the structural parent; B1's runbook). R0 null bit-exact to v7 → R1 → R2 → R3; T1–T12; the L4 friction-depth comparison; one tracked generation `bathymetry_<date>_v9_r115` on the integrator's go. Plate P-T3 (the realized B3 segment) **[AUTHOR, for the record]**. Record the coupled climate replay as PENDING | T-gates green; the checker agrees |
| B-2 | **Tile engine v3 and the pre-flight rerun** on the TRACKED map (§5.1–5.2) | halo sufficiency and shifted tiling bit-exact; lock delta 0 |
| B-3 | **Reference windows.** Fetch only the APPROVED windows (ETOPO via OPeNDAP subsets, R85); **any download needs the author's or integrator's yes**. Measure them | measures recorded |
| B-4 | **Operators M01–M14 and the reef geometry (M12)**, with the R116-3 width model **[AUTHOR plate first]**, the fjord-sill contracts, and the dependency ledger in its final form | specs and smoke |
| B-5 | **Pilots,** each from its own runbook, in B1's order: P8 controls, P5, P3, then P1, P4, P6, P7, P2, P9, P10. The package's list must be covered: a shelf–canyon–fan, a ridge or fault province, a quiet basin, a Farhold flank, a reef / lagoon / inlet, a fjord-to-sea join, a river-dependent coast, no-edit controls at the passages, tile corners, the 0/360 wrap, a deposit intruding on a guard, and a missing or changed routing dependency. **Measure the real-recipe cost multiplier.** Show the pilots at equal scale (the audit's diagnostic rules) | each pilot's gates; the naturalness review (no rings, combs, survey stripes, repeated cones or decorative noise); failures isolated |
| B-6 | **Freeze the envelopes and tolerances** (never relaxed later) → **ONE full tile** → bounded batches. At most 2 heavy processes; ≥ 12–15 GB free RAM; checkpoints per tile with dependency hashes, atomic writes and read-back; replays; disk planned | per-tile gates; the batch ledger |
| B-7 | **The marine acceptance report:** the numeric tiles, the structural parent, bed / water / material fields, the protection and authorized-change reports, reef and sediment ledgers, feature graphs, the source-resolution map, the consumer-interface comparisons, the reference plates, the rejected attempts, the resume instructions, plus **`coastal_dependency_ledger.json`** and **`medium_update_handoff.json`** | status **"marine phase complete"** only. Not the combined or the final status |

### Phase 2: the medium update, "fine land tuning feedback" (the medium package; after B-7)

| # | package | requirement (the author's words in `AUTHOR_REQUEST.txt`) |
|---|---|---|
| M-0 | Refresh the state; read the package in full. LP's R116-4 mouths are already in stitch b2; they are distinct from the 40% fjord rule below | — |
| M-1 | **Diagnostics first:** equal physical extents at a common display sampling, one declared palette, an unexaggerated grayscale view, scale bars and padding (package items 1–2; `plates_fjord_review_v1` l.214–218, `plates_review_v1`) | preview resolution is not a terrain defect |
| M-2 | **Pilots:** a raised coastal fjord with forks and heads; a complete mixed island; a large mountain / transition catchment; both KG super-river systems with their delta and marine windows; quiet and geometry controls | record the failures and show the fields |
| M-3 | **Comb cuts, valley and ridge orientation, lobing, artificial joins:** selective repair from saved evolution where valid. No noise, blanket erosion or smoothing. **At most two compact comb oddities [AUTHOR picks or approves]**. Legitimate geological directionality is kept | — |
| M-4 | **The fjord-land rule:** **40%** of eligible computed dissections that meet an authored channel, by count, biased to the bigger ones. The land-side mouth is set to **−100 m**. **All branches** are treated, inheriting their fork depth. Depth rises **5 m per 8–15 km** continuously upstream until the valley ends or the bed reaches sea level. A short valley is never extended to force the length. The branch / selection / termination ledger and the marine connections are kept | the numbers are REQUIREMENTS. The eligibility thresholds and selection weight are proposals |
| M-5 | **Rivers from the terrain:** remove the old-mouth seeding AND the snapping. Verify ET ≥ 1, **KG ≥ 2** (correct the rollout's `--super-rivers 1`; assert the number actually built) and LP ≥ 1 *independent qualifying* super rivers (R97). Save the original and final endpoints, branch centrelines, discharge, delta masks and the water-reach checks; route again after every surface change. Use **QA v4's year basis** (D37) | — |
| M-6 | **Join land and sea** at fjords, estuaries, deltas and island flanks. Bed elevation stays separate from water level; update the wet masks. **Refresh ONLY the affected marine products through `coastal_dependency_ledger.json`:** a moved mouth invalidates its fans, sediment and reef exclusions, and nothing else. Re-evaluate reef eligibility on the new routes. **Never silently erase an authored reef**: report the conflict | — |
| M-7 | **Final assembly:** rebuild the affected stitch tiles (by dependency digest) and run the final combined checks → status **"combined integration complete"**. Then the **32k release and images** (R114-3) → status **"final coupled / release acceptance"**, which needs the PENDING coupled climate replay (R115-1) decided | the three statuses stay separate |

The R106 refit policy applies: rerun from archived tiles; the compute is kept.

## 9. Preservation (R73-1; the reflexes)

- Every producer runs through `c1_tracked_run_v2.py` (PROVENANCE.json). A chain's done-check requires PROVENANCE, not just the npz.
- **Archive each workspace** with `scripts/c1_archive_scratch_data_v1.py --src <workspace> --dest
  intermediates/archive_s12_20260925/<name>/`, run tracked and never while another tracked run is active. **Read its REFUSED list
  every time** (memory item 6: stale tiles).
- Copy patchers and probes into `scripts/_s12_patchers/` (`archive_scratchpad_v2.py`).
- After each lever or chain: refresh the registry (`c1_generation_registry_v4.py`) and run the provenance audit.
- Never delete a failed attempt. Failed and rejected outputs are evidence.

## 10. Pointers

- Current state: `CEAROI_CURRENT_STATE_MANIFEST.md`.
- The running day log: `CEAROI_S12_HANDOFF_2026-09-26b.md`.
- Plates:
  - `Review/overlays and ai output/S12_bathymetry_front/` (B1 v1 and v2, incl. `B1_b3_west_segment_proposal_v2.png`);
  - `S12_stitch_v2/` (the proposal);
  - `S12_stitch_v2_base/` and `S12_clip_coast/` (b1, when done).
- Memory notes in the user's Claude memory: the work division, the seam rule and refit policy, host pitfalls, preservation gaps.

*This handoff is updated in place by the sending integrator as the §3 items land, each with a dated line under this one.*

- **2026-10-01 ~20:30 — §5.3 RESOLVED (F88).** The pre-flight checker confirmed every F87 number. R-1 was a gate-definition error: negative discharge over net-evaporating lakes was counted as "zero" (new defect **D38**, for M-5). **`c1_terrain_routing_qa_v4` is INSTALLED** (d96f81d2…); use it for every new QA run. §5.1–5.2 (the tiling) remain open.

- **2026-10-02 08:1x — the agents stopped overnight on an API usage limit (not a run failure); resumed.** Base stitch b1: steps A–D DONE (the master `rf1/world_master_20261001_b1_v1` + replay finished 21:31 on 1 Oct; the integrator checked G-D: 1,012 tiles, land 154.00714563 M sq mi on-grid, grid area exact, replay all_equal 1,012). A fresh Sonnet runner resumes at step E (the 32k map) and F. Agent N (`agent_N2/`, the LP fjord mouths + delta stitch) and Worker B1 (`worker_B2/`, T0, the reef widths, the fjord sill, tile engine v3) resumed from their partial work. **If an agent dies on a usage limit again:** nothing is lost — rerun the same stage command (the chain resumes), and resume a design agent from its workspace.

- **2026-10-02 — the LP fjord mouths and the delta stitch b2 are designed and INSTALLED (F90).** Runbook `<scratchpad>/agent_N2/RUNBOOK_stageI_delta_v1.md`, chain `scripts/c1_stageI_delta_chain_v1.sh` (`DELTA_WIDTH_KM`). It runs after b1 and its check pass and after the author answers ADQ-183/184 (batch 30). The stitch the bathymetry binds to (B-0) is then **b2**, not b1: `fjords_connected` is true and the ledger carries `bathymetry_interface.fjord_mouth_sills`.

- **2026-10-02 — Worker B1's design items 1–5 delivered (F91):** the T0 producer (bed v9; its tracked run waits for the wall-lock diagnosis and its author question), the reef-width model (ADQ-185), the fjord sill (ADQ-186), tile engine v3 + `worker_B2/RUNBOOK_bathymetry_preflight_v2.md` (RUNNING, Sonnet; this answers §5.1–5.2 when it and its check pass). Downloads of reference windows wait for ADQ-187. B-2's tile engine is `worker_B2/b1_preflight_v3.py`.

- **2026-10-02 — the T0 diagnoses (F92):** the 13-vs-14 seas count is a test artifact (the sill intact; the ring removal itself lowers the walled-sea overflow 4.4%, for the PENDING climate replay); the wall lock → ADQ-188; B3's ordinary trench stop rule → ADQ-189 (a T0 lever R4 to build once answered). **The tracked T0 generation waits for ADQ-188/189.**

- **2026-10-02 09:33 — tile engine v3 PASSES its pre-flight on the tracked b1 map (F93)**: replay, halo sufficiency, pre-pass domain independence, exact locks and shifted tiling all bit-exact; independent check running. When it confirms, §5.1–5.2 are CLOSED and B-2 is done on b1 (rerun R-3/R-4 C4,C5/R-6/R-7 on b2 when it lands). Planning: ~3.5 h per synthetic set on two processes with replay; real recipes ×3–5 (to measure in B-5); 33 GB compressed per synthetic set.

- **2026-10-02 09:33 — base stitch b1 DONE with ONE RED GATE (F94):** `grid_coverage_validity` false — 78 master / 4 map pixels on Maris with a tiny lake fraction but no lake identity, so no water level. Not relaxed. **The bathymetry binds to b2, not b1:** b2 = the stitch-library fix + the LP fjord mouths, a full recompute (Agent N designing; runbook to follow). b1 is the record.

- **2026-10-02 — §5.1–5.2 CLOSED (F95):** the independent checker confirmed tile engine v3 on every count (own reruns of C4, C6, both 3×3 blocks and the pre-pass bands, all bit-exact). Carry into B-5: the pilots must exercise carve + fan on a fjord coast and protected cells beside active operators (C6 had none). Planning corrections: global pre-pass ≤ 56 min; synthetic disk 21–33 GiB per set. **With §5.3 (F88) also closed, every pre-flight blocker in §5 is resolved; the remaining gates before real recipes are B-0 (bind b2) and the author's answers on batches 30–31.**

- **2026-10-02 — b1's red gate root-caused (F96):** a lake-id window narrower than the lake fraction's support in `cearoi_world_stitch_lib_v1` (Maris only). Fixed in lib v2 (+ a dust-ocean rule being added); b2 = lib v2 + the LP mouths, full recompute, runbook `<scratchpad>/agent_N3/RUNBOOK_stageI_b2_v1.md`, ~3.4 h; it runs on the author's ADQ-183 width. **To do before any future clip-coast run:** regenerate `island_areas` and an inventory v4 from `island_gazetteer_authored_v4.json` (the "Eversummser" spelling enters via `island_areas_20261001_v2`).

- **2026-10-02 — R117 (`AUTHOR_RULINGS_2026-10-02_R117.md`) CHANGES THE PLAN; read it before anything in §8.**
  - **The 40% fjord rule now runs BEFORE the bathymetry**, on every fjord coast (LP, Kethara, Kal Torith, AU south), and is part of b2. Mouth = canyon width; −100 m centre; U-shaped, 10% of max depth per 10 m from shore; 5 m per 8–15 km upstream; all branches. The two R13 fjords use the same rule. M-4 is therefore DONE in the base, not in the medium update. Producer being designed: Agent F, `<scratchpad>/agent_F/` (`l3_fjord_extension_v1`). The 4 km two-mouth design (`l3_fjord_mouth_v1`) is superseded.
  - **The old sea floor is discarded except the habitability controls (R117-3).** B-2 builds the structural bed FRESH on the new coasts from the provinces + the controls (walls by FUNCTION — basins, crest and mouth gates for the Scandinavia / Scotland conditions; Minith; the circumpolar passage; the authored deeps; the 3,834 m mean). **T0 is NOT run as a tracked 65 km generation**; its trench rules (with the R117-4 stop rule and water-only joining) go straight into B-2.
  - **Medium update additions:** passes become raised high plains between mountain bands (R117-7); closed mountain basins > 1,000 km² get an outlet valley, ≤ 1 balanced endorheic basin per continent (R117-9); LP-level fjord detail on every fjord coast incl. Kal Torith / AU (R117-10, with ADQ-136). Fidelity is judged on like-for-like, equal-extent windows (R117-8).
  - **Process (the author's warning in R117):** fresh, tightly scoped agents (do not resume huge-context agents); Sonnet for every non-design step; technical choices decided and explained by the integrator, only authored/art choices asked; author plates with a locator, scale, lat/lon, legend and a caption saying what is asked (R117-2).
- **2026-10-02 — R118/R119 and lib v2 (F97).** Models: ask before any Opus work; runs and checks on the pinned `cearoi-runner-sonnet5` (Sonnet 5) or `cearoi-runner-haiku`; design on `cearoi-design-opus48` (Opus 4.8) only with the author's permission (`.claude/agents/`). Reef widths R119 (floors 0.3 / 1.5 / 3.0 km, max 4 / 10 / 18). **Stitch lib v2 = `<scratchpad>/agent_N4/producers/cearoi_world_stitch_lib_v2.py` (cf04c2a6…, patcher `make_world_stitch_lib_v2b.py`), proven against b1; N3's other v2 producers were edited after its report and must be re-verified when b2 is re-baselined. The fjord extension (R117-1) is being designed by Agent F2 (`<scratchpad>/agent_F2/`).**
- **2026-10-02 — R120 REORDERS THE WORK (read `AUTHOR_RULINGS_2026-10-02_R120.md`): (1) the MEDIUM UPDATE first (combs / artificial terrain / grading, the audit items, R117-7/9/10; the author adds fjord districts on Kal Torith, Maris, Sironia, Ela Tarëm); (2) the fjords carved (R117-1 at the R120-1 scale: LP/Kethara 1,500 km², KT/AU 500 km², branch 200); (3) the bathymetry rollout; (4) GIS-standard conversion per the author's external plan, then final layers and the tuning loop. b2 is deferred to after (2). §8's B-packages wait; the M-packages run first.** Worker A1 (Sonnet 5) is building the shared diagnostic renderer and the baseline gate table; batch 33 (ADQ-191, 137, 138, 192, 193) asks the clarifications.
- **2026-10-02 — R121 (`AUTHOR_RULINGS_2026-10-02_R121.md`): the medium-update scope is confirmed; fjord districts are marked by the author on LP, AU, KT, ET, Maris, Sironia, Kethara (full R94 treatment + R117-1 carving); range-front apron; MOUNTAIN INTERIORS RAISED (interior valley/basin floors ≥ ~1,000–1,500 m, ≥ ~2,500–3,500 m in the larger higher ranges; exit valleys, Riftlands, Sil craters, fjord districts, authored water exempt) — one 'mountain interiors' design with passes (R117-7) and basin outlets (R117-9); plateau-core guard; rivers re-derived after the fjords, before the bathymetry, on the frozen pass-2 runoff (provisional).**
  - **R121-5 note — the recommended precipitation / hydrology loop (the integrator's answer to the author):** run ONE combined climate pass, not several. (1) Until then, all river work uses the frozen pass-2 runoff, marked provisional. (2) After the bathymetry, aggregate the new terrain and sea floor to the 65 km physics grid (cheap) and run a single L4 → L5 → L6 → L7 pass that also carries everything already pending on the climate: the coupled replay for the new sea-floor friction (R115-1), the deferred wind repairs / pass-3 items (ADQ-67…69) and the new orography and land/water fractions. (3) Re-run L8 on the eleven sheets with the new runoff. (4) Adjust rivers ONLY where the new discharge crosses a threshold that matters — super-river qualification, a river ranking change, a mouth crossing the 1,000 m³/s reef-exclusion size, a delta class — using the coastal-dependency ledger so a moved or resized mouth rebuilds only its own fan, delta and reef exclusion. (5) River adjustments are sub-grid at 65 km, so they do not move the climate's inputs; one loop normally suffices. A second climate pass is warranted only if step 4 changes the 65 km land/water fraction or mean orography beyond a frozen tolerance. Informative diagnostics: per-basin runoff and discharge old vs new, super-river status, the endorheic water balance (R117-9), Köppen shifts, with the pass-2 state kept as the control.
- **2026-10-02 — the medium update's design phase, author-approved Opus 4.8 (R118):**
  - **Worker B, combs and orientation** (`<scratchpad>/worker_B/`): defect atlas on all sheets, cause attribution through the saved stages, least-cost repairs, comb-oddity shortlist, pre-flight, `RUNBOOK_comb_repair_v1.md`.
  - **Worker MI, mountain interiors** (`<scratchpad>/worker_MI/`): raised interior floors (R121-2), passes as high plains (R117-7), basin outlets (R117-9), the range-front apron (ADQ-137 a, incl. D34), the plateau-core guard (ADQ-138 a); inventory, stage placement, proofs, pre-flight, `RUNBOOK_mountain_interiors_v1.md`.
  - **Both are told to make their changes composable**, so each affected tile is re-evolved ONCE.
  - **Sonnet 5:** the fjord-district marking plates for the seven sheets (`<scratchpad>/worker_FD/`).
  - **Still to design after the author marks the districts:** the fjord-country treatment of the new districts (R121-4) and LP-level fjord detail (R117-10 / ADQ-136); then the fjord carving (R117-1 at the R120-1 scale); then terrain-derived rivers (R121-5).
- **2026-10-02 17:2x — the author MARKED the fjord districts** (R121-6, seven `*Fjord district.png` images in `Review/Cearoi reference images/`). Extraction to native masks plus confirmation plates is running (Sonnet 5, `<scratchpad>/worker_FDX/`); the redundant marking-plate agent (`worker_FD`) was stopped.
- **2026-10-02 — R122:** the fjord districts are confirmed (nine; old regions outside them retired) and the comb oddities chosen (Kal Torith plains, Maris plains A). Worker B's comb design is F101; the mountain-interiors design (Worker MI) is still running. Next comes ONE combined build-and-rollout plan (combs + interiors + district treatment + the D-infinity engine), with per-tile hours and the model for each build piece.
- **2026-10-02 — R123 and THE BUILD PHASE (Opus 4.8, author-approved):** Builder B (`<scratchpad>/builder_B/`: engine `cearoi_erosion_v7` D-infinity + driver `l3_mountain_lem_v38`, null bit-exact, Maris / LP volcanic pilots, the D8-vs-Dinf cost multiplier) and Builder C2 (`<scratchpad>/builder_C2/`: `l3_mountain_interiors_v2` — a TOPOLOGICAL interior definition (MI's mountain-share rule caught foothill rings), blended lift instead of hard pedestals, outlet VALLEYS, Maris lakes re-set by R12, Farhold exempt — and `l3_seam_grade_v6` merging B's `--join-destripe` + the plateau guard (its binding to be verified) + the range apron). Queued: Builder C1 (Opus 4.8: the fjord-district full treatment + the glacial fjord-carve fix) and Sonnet 5 builds of Stage C v23 / plains v9. Then the pre-flight with per-tile hours for the author's go.
- **2026-10-02 — R124:** the interior extent is the mountain-share rule at 0.45 on Alturasia and the other sheets, and 0.35 on Ela Tarëm and LP. This supersedes the R123-4 redefinition note; Builder C2 was told. One Alturasia basin stays low: the author's orange circle, being mapped to a native mask by a Sonnet 5 agent in `<scratchpad>/worker_ALTB/`.
- **2026-10-02 — F104:** Builder B's engine v7 and driver v38 are installed; with all flags off they are bit-exact to v37. The integrator's check found that the erodibility bands do the work and D-infinity adds little (LP: −18% with D8, −22% with dinf, at 2× the per-step cost). The rollout therefore uses `--erod-bands` on D8 with dinf off. A per-group band strike (driver v39) is required first. Builder B's plate was not published (it failed the furniture check). The visual judgment comes from the ET pilot.
- **2026-10-02 — F105:** Builder C2's interiors v2 and seam v6 are installed; seam v6's plateau guard binds. The integrator found five defects in interiors v2:
  - outlets cannot reach the sea, so six ET basins over 1,000 km² were left closed;
  - the outlets are gorges;
  - the hard floor clamp flattens texture;
  - Maris lakes 2/3 break R12;
  - LP needs a hand-made Riftlands mask.
  A Sonnet 5 builder is making interiors v3 (`<scratchpad>/builder_I3/`). Builder C1 (Opus 4.8) is running the fjord districts and the glacial carve.
- **2026-10-02 — F106:** Builder C1's fjord regions v4 (`--districts`) is installed. The glacial dinf variant was tested and NOT adopted (a secondary comb source; it deepens Kal Torith's troughs beyond calibration). The districts hold 20.4 M km² of land (old regions 8.1). Batch 37 (ADQ-199 upland depth, ADQ-200 profile axis) awaits the author; no district terrain is built before the answers.
- **2026-10-02 — R125:** the whole district becomes the R94 upland (20.4 M km² of land). Straight axes everywhere except Kal Torith, which follows its coast (fjord regions v5 `--axis spine`, a Sonnet 5 build).
- **2026-10-02 — F107:** interiors v3 fixed the five F105 defects; its check opened v4 (lake delta, stable seed, crest cap, fill-and-spill, slope limit; Sonnet 5, running). Two new defects in the BASE terrain:
  - **D40:** Stage C's family field has straight edges on every sheet, and they imprint into the terrain;
  - **D41:** Stage D's D8 sediment fill leaves straight radial streaks in closed basins.
  Their fixes (Stage C v23 family warp/blend; a Stage D deposition experiment) imply a broad Stage D re-evolution, costed in the combined pre-flight.
- **2026-10-02 — F108:** driver v39 is installed. `--erod-bands "strike=local"` follows each range's grain (5–6° off the ridges, against 52–55° for one domain strike). The integrator's memory fix brings the LP peak from 28 to 13.5 GB. The rollout setting is local bands on D8.
- **2026-10-03 — F109:** interiors v3, v4 and v5 are installed. v5 `--lake-r12-orig` re-applies R12 exactly as the original levels were set (12-px ring; a lake never above its shore); no pedestals, and ET's great lake keeps its level. v6 (Sonnet 5, running) gives outlets to the in-mountain basins that the integrity step had sanctioned as endorheic (ET about 9, LP about 8). Lowland arid basins stay as built.
- **2026-10-03 — F110:** Stage C v23 is installed. `--family-warp 25,120 --family-blend-km 12` removes D40: the family map was the old district grid in 96-px blocks. `--support-taper 8` is guarded by R121-3. Next: the D41 deposition experiment (Sonnet 5).
- **2026-10-03 — F111:** interiors v6 is installed: outlets now reach the in-mountain sanctioned basins. v7 (Sonnet 5, running) adds smoothed outlet courses, R19 hill texture on featureless raised floors, and a second outlet pass. The interiors plate goes to the author after v7.
- **2026-10-03 — F112:** the D41 experiment shows the routing barely matters. The rollout stays D8 + local bands; D41 is accepted as moderate fan texture, with interiors v7 adding hill texture to the featureless raised floors. The ET basin's straight edge is a rare partition pass-corridor edge (D42, minor).
- **2026-10-03 — F113:** interiors v7 (smoothed outlets, hill texture, outlet re-pass) works. Its check found two defects:
  - **D43:** the interior lift raises 24.5% of ET's mountain cells by more than 100 m;
  - **D44:** pass corridors facing unraised lowland become mesas.
  v8 (Sonnet 5, running) applies the lift as a remap that keeps the crests, and grades the corridors' open edges.
- **2026-10-03 — F114:** interiors v7 and v8 are installed. v8 keeps the crests: 0 m change at or above the local crest, and ET's new escarpment falls 11,369 → 3,921 km². Its check found two problems:
  - **D45:** the outlets are gorges (up to 4.7 km deep, 2,187 km long);
  - lowland pass corridors become welts.
  v9 (Sonnet 5, running): fill-to-the-col outlets with a notch of at most 500 m, and the pass plain only for corridors flanked by ranges.
- **2026-10-03 — F115:** plains v9 is installed, but its de-stripe and band flags fail their gates and are not used. The plains comb is made by the carve's D8 / epsilon-fill routing. Plains v10 (Sonnet 5, running) tests D-infinity accumulation and routing-only flat noise, with the oddities restored.
- **2026-10-03 — F116:** interiors v9 is installed for its pass fix (lowland corridors stay low). Its spill outlets were rejected. The integrator wrote v10 `--outlet-mode valley --outlet-max-notch-m 1000 --outlet-pace-m-per-km 4`: fill only as needed, a valley at most 1 km deep through the col, carving stopped where the ground meets it. A Sonnet 5 runner is doing the full proofs.
- **2026-10-03 — F117:** interiors v10 is proven (col cuts ≤ 1 km; carved length and fill far below v9; ET keeps exactly 1 endorheic basin, LP 4). The setting is valley / 1,000 m / 4 m/km. v11 (Sonnet 5, running) fixes the crop-clipped fills and textures them; then the author gets the fill-versus-gorge question.
- **2026-10-03 — F118:** the plains comb chase is closed. Plains v10 (routing) and v11 (feather de-dot) do not move the Sironia score; it is a metric artefact with no visible comb. The rollout keeps plains v9 with its flags off (= v8). D46, a dotted lattice in the Stage G coastal record, is recorded for the pilot plates.
- **2026-10-03 — F119:** fjord regions v5 `--axis spine` is installed; Kal Torith's profile now follows its L-shaped coast (R125-2).
- **2026-10-03 — F120:** interiors v10 and v11 are installed and the interiors design is closed. Fills stay inside the integrity basin (ET 63,918 km²) and are textured; notches are at most 1 km; ET keeps 1 endorheic basin, LP 3 (two continents). The rollout flag set is in audit F120. Next: the combined pre-flight and the ET pilot.
- **2026-10-03 — F121:** the medium-update chain is ready: `scripts/c1_s12_medium_chain_v1.py <slug> <tag> <work>`, on each sheet's recorded arguments (`s12_medium_stage_args_v1.json`). The pre-flight is `CEAROI_S12_MEDIUM_PREFLIGHT_2026-10-03.md`: the ET pilot takes about 3–4 h, the other ten sheets about 3–4 days. A null-equivalence check of the latest producers on ET runs first.
- **2026-10-03 — F122:** renderer v3 (never upsamples past the native step) is built; the LP 'lattice' was a pure render artefact.
- **2026-10-03 — F121 (addendum):** the null equivalence of the latest producers is verified on ET; the integrator re-ran three pairs the Haiku runner had claimed without outputs. **THE ET PILOT is launched:** `python c1_s12_medium_chain_v1.py ela_tarem 20261003_m1 <scratchpad>/_work_medium` (log `<scratchpad>/medium_ela_tarem_20261003_m1.log`). It resumes if killed: rerun the same command.
- **2026-10-03 — F123:** the ET pilot ran end to end (m1, then m2) and is NOT a candidate. The integrator's review found:
  - the erodibility bands lower the ranges by 13% (the multiplier's mean is about 1.5) → driver v41 `norm=1`;
  - the sea-cliff gate is red (the collapse runs before interiors) → move it;
  - integrity gorges grew;
  - the new fjord district is combed.
  Window tests are running. Long chains now launch DETACHED (PowerShell Start-Process); chain v2 retries a step that failed without writing output.
- **2026-10-03 — F124:** the erodibility bands are WITHDRAWN: they turn ranges into smooth sausage ridges and lower them 7.5–17% even when normalised. Chain v3 drops them and moves the collapse before the final integrity pass. The ET pilot re-run m3 is running detached (`python c1_s12_medium_chain_v3.py ela_tarem 20261003_m3 <scratchpad>/_work_medium_m3 --upstream-tag 20261003_m1`). The fjord streaks come from the fjord-upland regime and go to the author.

