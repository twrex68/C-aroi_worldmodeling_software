# Cëaroi S12 — HANDOFF: the medium update (2026-10-03)

The integrator (Claude, session 4a6a0a52), at the author's request: *"stop that run, write a full handoff and summary with all lessons
learned for a different session to update. include all audits and code, findings, data, and artifacts in scratch pad"*.

**The ET pilot re-run (`20261003_m3`) was STOPPED at the author's word**, 2026-10-03 ~14:2x. It was early in Stage D:
- Its partial tile checkpoints are archived (`_work_medium_m3`).
- No `*_20261003_m3_*` generation exists.
- Nothing is running.

---

## 0. Reading order for the next session

1. **This file.**
2. `AGENTS.md` (S12-13 / S12-14 entries).
3. The rulings of this phase, all at the root:

   | ruling | what it settles |
   |---|---|
   | R115 | trenches; Sonnet runs the compute and checks |
   | R116 | B3 / B10 / reefs / LP fjords |
   | R117 | the 40% fjord rule; old sea floor discarded; passes as high plains; plates need context; the process warning |
   | R118 | model rules |
   | R119 | reef floors; no installs without asking |
   | R120 | **THE ORDER OF WORK** |
   | R121 | medium scope; interiors raised; plateau guard; new fjord districts; rivers |
   | R122 | districts confirmed; comb oddities |
   | R123 | crest band; Maris lakes; Farhold exempt; Opus for builds B / C |
   | R124 | interior extent mf 0.45 / 0.35; one Alturasia basin left low |
   | R125 | the whole district is the R94 upland; Kal Torith's profile follows its coast |

4. `CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md`, findings **F83–F124**, defects **D37–D46**.
5. `CEAROI_S12_MEDIUM_PREFLIGHT_2026-10-03.md` (the plan; its hours are superseded by §5 here).
6. `CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md` (the earlier handoff, with dated lines to 2026-10-03).
7. `AUTHOR_DECISION_QUEUE.md` (batches 28–37 all answered).
8. `CEAROI_CURRENT_STATE_MANIFEST.md`.
9. Memory files (`~/.claude/projects/.../memory/`), especially `cearoi-work-division.md` and `cearoi-model-method.md`.

**The order of work (R120):**
1. **the medium update** — combs / artificial territory, grading, interiors, passes, outlets, fjord districts, LP-level fjord detail;
2. the fjords carved to meet the sea (R117-1 at the R120-1 scale);
3. the bathymetry rollout;
4. the GIS-standard conversion (the author's plan);
5. the final layers and the tuning loop.

The rivers are re-derived from the terrain after the fjord carving and before the bathymetry (R121-5). One combined climate pass comes after the bathymetry (the R121-5 note).

---

## 1. State in one paragraph

- **The candidates are unchanged.** They are still the F80 eleven sheets plus Farhold F81 (`rf1/drainage_integrity_<tag>_<slug>`).
- **The medium update is fully BUILT; its pilot is NOT done.**
  - Every producer is installed with a bit-exact null path.
  - The chain is `scripts/c1_s12_medium_chain_v3.py`.
  - The ET pilot ran twice: `m1`, then `m2`, which reused m1's tiles.
- **The integrator's review of m2 found** (F123, F124):
  - the erodibility bands lowered the ranges by 13%, and are now WITHDRAWN;
  - the sea-cliff collapse ran too early, and is now moved;
  - integrity gorges grew;
  - the new fjord district is combed by the fjord regime.
- **Chain v3 holds every fix.** Its first run (m3) was stopped at the author's word before Stage D finished.
- **Next:** re-run the ET pilot on chain v3, review it, show it to the author, then run the ten-sheet rollout.

---

## 2. What is installed (scripts/), with sha256 prefixes — all new files; nothing existing was edited

Every producer below is made by a patcher in `scripts/_s12_patchers/` (`make_<name>.py`, `--src/--out --check`). Each is bit-exact to its predecessor with its new flags off, as proven by the builder and re-checked by the integrator where noted.

| producer | sha | what it adds | status |
|---|---|---|---|
| `cearoi_erosion_v7.py` | 7378a977 | D-infinity kernels (`routing='d8'` == v6) | available; **dinf not used** (2× cost, little gain, F104) |
| `l3_mountain_lem_v38.py` | b96eabb6 | `--routing`, `--erod-bands`, `--fit-texture-preserve` | base |
| `l3_mountain_lem_v39.py` | c1ef2309 | `--erod-bands strike=local` (+ the integrator's memory fix) | base |
| `l3_mountain_lem_v40.py` | e088e63f | `--ftp-guard` (FTP excludes protections / lones +3 px / passes; clamps to the ceiling) | **used** |
| `l3_mountain_lem_v41.py` | 3955599c | `--erod-bands …;norm=1` (mean-1 multiplier) | **the chain's driver**; the bands themselves are WITHDRAWN |
| `l3_uplift_field_v23.py` | abc0a806 | `--family-warp 25,120 --family-blend-km 12` (D40), `--support-taper 8` | **used** |
| `c1_fjord_regions_v4.py` | 087f098a | `--districts` (the author's districts → fjord regions) | **used** |
| `c1_fjord_regions_v5.py` | 041e2bda | `--axis spine` (Kal Torith, R125-2) | **used** |
| `c1_fjord_districts_v1.py` | 7b7188fe | the tracked districts → `rf1/fjord_districts_20261002_v1` | done |
| `l3_seam_grade_v6.py` | 8f5efee9 | `--plateau-core-guard 0.40`, `--range-apron 0.30`, `--join-destripe` (not validated, off) | **used** (guard + apron) |
| `l3_mountain_interiors_v2…v11.py` | v2 9039a922 · v3 b87c45b6 · v4 210fa6ba · v5 24f5bfef · v6 1318bf0a · v7 c80bfabe · v8 8bfc84f3 · v9 96c264d3 · v10 0a07cfa2 · v11 ce707ebb | the interiors ladder (§4) | **v11 used** |
| `l3_plains_stage_v9.py` | 561d15ac | `--plain-destripe`, `--plain-erod-bands` | installed; **flags NOT used** (F115 / F118) |
| `c1_s12_medium_chain_v1/v2/v3.py` | — | the medium chain | **v3 is current** |
| `s12_medium_stage_args_v1.json` | b37f882d | each sheet's recorded Stage C / D / seam / E / F arguments (from F80 provenance) | input to the chain |
| `_s12_patchers/make_medium_stage_args_v1.py` (+ `medium_stage_commands_trace_v1.json`) | — | builds the args file | — |
| `_s12_patchers/archive_session_scratchpad_v1.py` | — | this session's archive (§8) | — |

- **Verified null equivalence** on ET's real inputs with the old recorded arguments (F121 addendum): glacial v2 = v5, plains v6 = v9, seam v3 = v6, integrity v4 = v5, Stage C v20 = v23, driver v32 = v39 (window).
- **The chain therefore reproduces the F80 candidate exactly, except for its deliberate flags.**
- **Not installed / rejected (code in the archive):**
  - glacial v6 `--trough-routing dinf` (F106);
  - plains v10 (dinf / flat-noise routing) and v11 (`--feather-dedot`) (F118);
  - renderer v3 `cearoi_diag_render_v3.py` (builder_R3; not in scripts/, F122);
  - interiors outlet modes `spill` (v9) and `floorfill` (v10), which are superseded by `valley` (F116).

---

## 3. The chain v3 (`scripts/c1_s12_medium_chain_v3.py <slug> <tag> <fresh work root> [--upstream-tag T] [--stop-after D|integrity] [--dry]`)

1. fjord regions v5 `--districts rf1/fjord_districts_20261002_v1/fjord_districts.npz --taper-km 150 --axis snap|spine` (Kethara also `--centre terrain`), on the seven fjord sheets.
2. Stage C v23: the sheet's recorded args + `--fjord-regions` + `--family-warp 25,120 --family-blend-km 12 --support-taper 8`.
3. Stage D **v41**: recorded args + `--fit-texture-preserve --ftp-guard` + the G5 fjord-detail set on the fjord sheets except LP. **No bands.** The tile-reuse flags are dropped, so every tile re-grows.
4. seam v6 `--plateau-core-guard 0.40 --range-apron 0.30`.
5. Stage E v5, then Stage F plains v9 (recorded args).
6. **interiors v11 pass A** on the Stage F surface → integrity v5 → **pass B** → integrity v5 → **pass B2** → **spike grade → 1,100 m sea-cliff collapse** → integrity v5 = **THE CANDIDATE** (`drainage_integrity_<tag>_<slug>`).
7. routing QA v4, sheet plates v4, review sites and plates, the fjord review (fjord sheets), the hill-cap check v4, the sea-cliff check v2.

- The interiors flag set is in audit F120, built into the chain.
- Every step is a tracked run. A step that fails WITHOUT writing its output is retried twice (transient host faults); the chain stops at the first missing input; it resumes when re-run.
- **ALWAYS launch it DETACHED** (PowerShell `Start-Process … -WindowStyle Hidden`, stdout/stderr to log files). The agent tool's background commands are killed at 2 h; ET's Stage D alone takes ~2.5–4.5 h. Poll the log and `registry/run_logs/*_l3_mountain_lem_v41_*_attempt1.log` (tile progress), and the `tile_*_part.npz` checkpoints (`done` = steps).
- **Before Alturasia:** track the low-basin mask (`archive/.../session_4a6a0a52_20261001_03/worker_ALTB/alturasia_low_basin_mask.npz`, array **`raw`**, about 358,000 km²) as `rf1/alturasia_low_basin_20261003_v1/alturasia_low_basin_mask.npz`. The chain expects that path.
- Farhold is not part of the medium update (exempt, R123-3).

---

## 4. What was learned building each piece (the long version is the audit's F104–F124)

### Combs (R121-1)
- The atlas (Worker B, F101): the combs concentrate on the small-cell sheets.
- **D40 (F107 / F110):** the family field was the old district map in 96-px blocks. Its straight edges carried jumps in `z_start` / `k_mult`, which Stage D eroded into straight lines. 30–48% of family boundaries were straight. Stage C v23's warp and blend cut that to 1.4–3.5%; ET was measured, the other sheets are proxies, so re-measure in the rollout.
- **D-infinity (F104):** 2× cost; on Maris D-inf alone did nothing. Not used.
- **Erodibility bands (F104 → F108 → F124): WITHDRAWN.** They cut the grid-lock metric but turn dissected ranges into smooth, sausage-shaped ridges with flattened lowlands, and lower the range mean 13–17% (7.5% even when normalised). The multiplier exp(0.9 × band) has a mean of about 1.5, and erosion is convex in K.
- **`--fit-texture-preserve` (tier 1)** stays, with v40's guard. Without the guard it broke the ceiling and lone gates (F123).
- **The LP "lattice"** was a render artefact: A1's renderer upsampled 2.25 km cells to 0.4 km/px. Renderer v3 never upsamples past the native step (F122).
- **The Sironia "plain comb"** score (axis lock 2.75) is a metric artefact. Three repair families (plains v9 de-stripe / bands, v10 routing, v11 feather de-dot) and an anti-aliasing test do not move it, and the window looks like ordinary plain (F118). **D46:** a real fine dotted lattice in the Stage G shore-feathered record near Sironia's coast; judge it on the plates.
- **D41 (F112):** basin deposition streaks are moderate fan texture, accepted. **D42:** a rare straight partition corridor edge (0–5.5% of corridor boundaries).

### Interiors, passes, outlets (R121-2, R123, R124, R117-7, R117-9) — `l3_mountain_interiors` v2 → v11

| version | what it fixed |
|---|---|
| v3 | outlets to the sea; valley side walls; a soft floor band instead of a hard clamp; lakes; the Riftlands exemption from L8 |
| v4 | the stable seed; crest cap 0.70; fill-spill; slope limit |
| v5 | lakes re-set **exactly as the original R12** (12-px ring; level = min(old + ring-mean rise, ring min − 2 m); a lake never above its shore; no shore raising) |
| v6 | in-mountain SANCTIONED basins (integrity raster value 2) get outlets; lowland arid basins stay as built (ADQ-109) |
| v7 | smoothed outlet paths; R19 hill texture where raised floors are flat; the outlet re-pass |
| v8 | **`--lift-remap`**: lift × clamp((crest − Z)/(crest − vfloor)), so crests never move (v2–v7 raised 24.5% of ET's mountain cells by more than 100 m, D43); `--pass-open-grade` (D44) |
| v9 | **`--pass-flank-min 0.4`**: only corridors flanked by ranges become pass plains (lowland corridors had become 2,000 m welts) |
| v10 (integrator) | **`--outlet-mode valley --outlet-max-notch-m 1000 --outlet-pace-m-per-km 4`**: fill only as far as needed to keep the cut through the col ≤ 1 km, then a valley paced 4 m/km that stops where the ground meets it (D45: v2–v8 linear thalwegs cut 4.7 km-deep, 2,000 km gorges) |
| v11 | **`--outlet-fill-basin-mask`** (the fill stays inside the integrity basin component; a full-sheet flood ran away to 10.5 M km² because continental lowlands lie behind one barrier) + **`--fill-texture 100`** |

- Results (ET / LP): outlets complete; ET keeps exactly 1 large in-mountain endorheic basin, **LP 3** (two continents; one over R117-9); notch ≤ 1 km; crest gate 0 m; lake containment 0.
- ET's great lake (894,237 km²) keeps its authored level (R12's own shore constraint).

### Fjord districts (R121-4, R122, R125)
- The nine author districts hold 20.4 M km² of land (old regions 8.1 M). The whole district becomes the R94 upland (R125-1). Kal Torith's profile follows its coast (R125-2, the spine).
- The ET pilot's district (south tip) shows **parallel straight streaks down the raised coastal ramp**, from the fjord-upland regime itself (with or without bands). The R117-1 carving cuts the real troughs at the coast. → **for the author on the fjord review plate.**

### The ET pilot (F123)
- **Gates:**
  - Stage D: ceiling green after the guard; **`lone_no_spike_crater_moat` red** (lones 41 / 45 / 47 have 12–101 m moats inside the domain; record as exceptions; the final integrity pass fills them).
  - Seam: `range + margin` extreme share 0.224 > 0.15. The apron now GRADES range fronts (r1: measured only, 0.395); R106-2's 15% is for plateau / cliff joins, so this is an improvement, not a failure.
  - Interiors / integrity: green.
  - **Sea-cliff: red in m1 / m2** (576 cells, ≤ 1,173 m), the collapse ran before interiors; **fixed in chain v3** (unverified).
- **Integrity gorges** (> 150 m) grew to 128 px / 168 km³ in m2 (with bands). Re-measure on the no-band run.
- **Hours:** m1's Stage D took 9,119 s (2.5 h). ET's new fjord-district tile (8.5 M cells, 600 steps) took about 4.5 h of the wall time.

---

## 5. Next steps (exact)

1. **Re-run the ET pilot on chain v3**, detached:
   `python c1_s12_medium_chain_v3.py ela_tarem 20261003_m4 <work>/_work_medium_m4 --upstream-tag 20261003_m1`
   - Run from `v3_new_world/modeling/scripts`; a fresh work root; the m3 partial tiles may be copied in first to save time, since they match the m3 signature.
   - Expect 4–5 h.
2. **Review it** before showing the author:
   - all gates;
   - per-class height means against c2 (range mean within a few %; crests and the p99 unchanged);
   - cells that must not move;
   - the new-escarpment area;
   - integrity gorges;
   - the sea-cliff gate;
   - a like-for-like render (renderer v3) at the mountain belt, the big basin, the fjord district beside a Norway window, and the coast.
3. **The author reviews the pilot plates.** In question: the look of the raised interiors / pass plains / outlet valleys; the fjord-district streaks; D46; LP's 3 endorheic basins.
4. **On the author's word, the ten other sheets** on chain v3, one at a time, archived and registered per sheet, in the order Kal Ushar, Polnaria, Karas Guran, Arisca-Ulthwain, Alturasia (after the ALTB mask is tracked), Kethara, LP, Sironia, Kal Torith, Maris.
   - Correct the pre-flight hours from the pilot. The fjord-district tiles are the long ones.
5. **Then:**
   - the fjord carving (`l3_fjord_extension_v1`, R117-1, the R120-1 scale; the scales for the new districts on ET / Maris / Sironia are to be confirmed);
   - the rivers re-derived (R121-5);
   - stitch b2 (lib v2 `cearoi_world_stitch_lib_v2.py`);
   - the bathymetry rollout (handoff 2026-10-01 B-0…B-7);
   - the GIS conversion;
   - one combined climate pass (L4→L7 then L8);
   - river adjustments at thresholds.

---

## 6. Open defects and items

| item | status |
|---|---|
| D37 (QA year basis) | QA v4 |
| D38 (negative QA discharge over lakes) | open |
| D39 (old fjord-region area JSON) | report only |
| D40 | fixed in v23; re-measure per sheet |
| D41 | accepted |
| D42 | judge on plates |
| D43 | fixed (v8) |
| D44 | graded (v8) |
| D45 | fixed (v10 / v11) |
| D46 | judge on plates |
| the ET lone moats | exceptions |
| the seam range-front gate | a recorded improvement |

- LP endorheic 3 versus at most 2.
- The `--join-destripe` seam flag is unvalidated (off).
- Renderer v3 lives in the archive (install it into `scripts/` if plates need it in tracked producers).

---

## 7. LESSONS LEARNED (process and technical)

### Process (the author's R117 warning was about exactly this: care, and cost)

1. **Look at the real output at sheet scale before adopting a fix.** The erodibility bands were adopted on a single metric (axis lock) and destroyed the range structure. The Sironia comb chased a metric that no visible defect drove. *Numbers screen; renders decide.*
2. **Gate every producer on what it must NOT change.** Interiors v2–v7 passed six fix rounds while raising a quarter of ET's mountain cells. Always report: changes on range / lone / protected cells, per-class height means, new-escarpment area, a profile through the worst site.
3. **Run the whole chain on one sheet before trusting window proofs.** The pilot exposed four sheet-scale problems none of the window proofs showed: the band bias, the FTP ceiling break, the collapse order, the gorges.
4. **When two builder rounds miss, stop and diagnose yourself.** Interiors went v2 → v11 and plains v9 → v11. Several rounds came from the integrator's own spec errors: fill-to-col, linear thalwegs, the 40 km lake ring, crop clipping, full-sheet floods. Specify semantics precisely (a "minimum" is a remap, not an add), and think through edge cases (continental depressions, crop windows, lakes on plains beside raised land).
5. **The integrator writes small precise patches itself** (v5 lakes, v10 outlets, v39 memory, v40 / v41, chain v1–v3). This is cheaper and safer than a builder's ramp-up when the change is under ~60 lines and the design is clear.
6. **Verify runner claims against their output files.** A Haiku runner reported six null-equivalence matches; only three had outputs, written outside its workspace. Haiku is fine for pure extraction (the provenance trace was right); run-and-compare needs Sonnet 5 or a check of every claim.
7. **Verify the producer-version ladder on real inputs** before relying on "latest producer + old args = old result".
8. **Long runs: launch DETACHED.** The tool's 2 h background cap killed the first pilot. Re-arm watchers; never assume.
9. **Host faults are real** (i9-14900F). A stdlib `AttributeError` inside `ast.walk` did not reproduce. Chains retry steps that left no output.
10. **Order of steps matters for gates.** A limit-enforcing step (the 1,100 m collapse) must follow every raising step.
11. **Cost discipline (R118):**
    - Opus only with the author's permission per task;
    - Sonnet 5 via the pinned `.claude/agents` definitions for builds and runs;
    - Haiku for extraction;
    - fresh, scoped agents;
    - at most 2 concurrent agents;
    - resume an agent (SendMessage) only when its context is warm and the change is small.
12. **Never claim a model or tool is unavailable without checking** (the R118 episode). **Install nothing without surfacing it** (R119-2).
13. **Plates for the author:**
    - the R117-2 furniture (locator in its own axes, scale, lat / lon, legend, the question);
    - like-for-like Earth windows;
    - never upsample past the native step;
    - self-check every plate;
    - **don't publish plates that mostly show known defects.** Show the pilot once it is clean.
14. **Preserve everything.** The scratchpad is moved (not copied) into the archive when space is short, with a catalogue and sha256 of the code / reports.

### Technical

- `hash(slug)` is process-salted; use sha256 seeds (interiors v4 `--stable-seed`; `cearoi_seeds_v1`).
- Integrity's `after.worst` basin list is truncated at 40. Read `<slug>_integrity_basins.npy` (1 Riftlands, 2 sanctioned endorheic, 3 unresolved; label 2 and 3 separately).
- The original R12 lake rule: `min(ring_mean − 35, ring_min − 2)`, 12-px 8-connected ring, no water / channels.
- Stage D tile signatures include the field path and the band config. FTP / guard is post-model, so a rerun with the same field reuses the tiles (`--upstream-tag`).
- On ET the fjord-upland transient regime (T_run 60 Myr, 600 steps) makes the district tile the long pole (about 4.5 h).
- Seam v6 `--range-apron` overrides `--apron-frac`.
- `conserve_block_means()` in plains runs late and leaks a 64 km bilinear correction into anything blended before it.

---

## 8. The archive of this session's scratchpad (code, findings, data, artefacts)

**`v3_new_world/modeling/intermediates/archive_s12_20260925/session_4a6a0a52_20261001_03/`**: every top-level entry of the session scratchpad, moved by `_s12_patchers/archive_session_scratchpad_v1.py`. Its **`SESSION_CATALOGUE.json`** lists each entry's purpose, size, file count, extensions, and the sha256 of every `.py` `.md` `.json` `.txt` `.log` file under 2 MB. The log is `logs/archive_session_4a6a0a52_20261003.log`.

**Key entries:**

*Earlier S12 subagents:*
- `agent_A … agent_N4`: the S12 driver / Stage C / seam / Stage H / stitch subagents. `agent_I` (seam, 120 GB) and `agent_N` (stitch, 41 GB) are the large ones.

*Workers:*
- `worker_A1`: renderer v1, gate table.
- `worker_B`: comb atlas, cause ladder, `cearoi_comb_metrics_v1.py`, `RUNBOOK_comb_repair_v1.md`.
- `worker_B1`, `worker_B2`: the bathymetry front.
- `worker_MI`, `worker_MIP`: interiors design and plates.
- `worker_FDX`: the district extraction.
- `worker_ALTB`: **the Alturasia low-basin mask, to be tracked**.

*Builders:*
- `builder_B`: erosion v7 / driver v38, runbook.
- `builder_C1`: fjord regions v4, runbook, footprint plate.
- `builder_C2`: interiors v2 / seam v6, runbook.
- `builder_C23`: Stage C v23.
- `builder_V39`: driver v39 (+ `*_orig_97d3fd2a.py`).
- `builder_I3`, `I4`, `I6`–`I11`: the interiors ladder and its plates (`plates/et_interiors_v*.png`).
- `builder_I10`: the integrator's v10 tests.
- `builder_P9`, `builder_P10`, `builder_P11`: the plains attempts.
- `builder_FR5`: fjord regions v5.
- `builder_R3`: **renderer v3**.

*Runners and checks:*
- `runner_I10`: v10 proofs.
- `runner_S7`: the D41 experiment.
- `runner_prov`: the provenance trace.
- `runner_null`, `nc_31849`, `nullcheck_604069`, `nullcheck_int`: the null checks.

*The pilot and its tests:*
- `_work_medium`: the m1 / m2 Stage D tiles (bands ON; superseded).
- `_work_medium_m3`: the stopped no-band run's partial tiles.
- `bandtest`: the test that withdrew the bands.
- `integ_v5`: the v5 lake tests.
- `diag_*.png`: the integrator's diagnostics (`diag_et_pilot_review.png`, `diag_et_basin_ladder.png`, `diag_sironia_*`).
- `medium_ela_tarem_20261003_m*.log`: the pilot logs.

*Integrator files and older work folders:*
- `record_*.py`: the integrator's audit / ruling writers.
- `SPEC_sonnet_builds_v1.md`: the build specs S1–S7.
- `_work_rollout_*`, `_work_refit_*`, `_work_chain_*`, `_work_rebuild_`, `_work_stageH*`: the scratchpad's own copies of the earlier S12 Stage D tile folders. They are small (0.05–0.15 GB each, the compressed final `tile_*.npz`). The same-named folders one level up, in `archive_s12_20260925/`, are the per-sheet archive top-ups of the same runs. Never point `--work` at either; copy first.
- Other entries without a set purpose (158 of 221 show `?` in the catalogue, all named by kind):
  - `record_*.py` (68): the integrator's audit / ruling / queue writers, one per finding batch;
  - `make_chain_v4–v6.py`, `make_fjord_districts_producer.py`, `patch_areas_match.py`, `v22*`, `v31_*`: patcher drafts and tests;
  - `checker_bathy*`, `runner_bathy`, `runner_stageI`, `sI*`: the bathymetry-front and Stage I checks;
  - `seam_apron0` (2.2 GB), `spike_sweep`, `final_71167` (4.3 GB): earlier seam / spike / rebuild tests;
  - `nullcheck_*`: extra Haiku null-check outputs;
  - `hcc3_*`, `summary_v5/v6`: hill-cap and summary checks;
  - `*.png`: review crops;
  - `medium_ela_tarem_20261003_m*.log/.err`: the pilot chain logs.

**Tracked generations made in this phase (rf1):**
- `fjord_districts_20261002_v1`.
- The ET pilot `*_20261003_m1_ela_tarem` and `*_20261003_m2_ela_tarem`:
  - fjord regions and the field (m1 only);
  - mountain_lem, seam_grade, glacial, heights_v17, spike_grade, sea_cliff_collapse;
  - interiors_a / b / b2, integrity_a / b, drainage_integrity;
  - routing_qa, plates_v17, review_sites, plates_review, plates_fjord_review, hill_cap_check_v4, sea_cliff_check_v2.
- **These are RECORDS, not candidates.**
- Earlier this phase: the b1 stitch set (`*_20261001_b1*`, F86) and the Stage H / F80 candidates.

**Review plates** (`Review/overlays and ai output/`):
- `S12_bathymetry_front`, `S12_bathymetry_T0_reefs`, `S12_fjord_mouth_proposal`, `S12_fjord_extension`;
- `S12_medium_diagnostics`, `S12_fjord_districts`, `S12_fjord_districts_treatment`, `S12_medium_combs`, `S12_medium_interiors`.
- The pilot's own plates went to `S12_medium_20261003_m1` / `_m2` through `plates_sheet_build_v4`.
