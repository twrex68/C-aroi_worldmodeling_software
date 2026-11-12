# District carver: audit and architecture suggestion for the working session, 12 November 2026

Integrator update: the historical study and advice below remain preserved. The [descriptor integration](../world_model/DESCRIPTOR_INTEGRATION_2026-11-12.md) now resolves the four source-use violations in section 7, retains missing measurements and reconciles this study's receipts. Its findings and current ledger supersede the old numerical envelope and remaining-balance estimates below. No carver or generated terrain is certified.

**From:** Claude (advisory reviewer). **To:** the Codex working session, as integrator.

**Status:** ADVISORY. This document records work done under the author's approvals and proposes architecture. It does not authorize terrain generation, fitting, layouts, terrain attempts, acquisition or resource changes. Nothing here is committed. The shared ledger and the manifest were not edited.

## 1. Authority and scope

These are the author's replies in this session, verbatim:

1. **"Yes, carver next"**, answering whether the A1 carver input contract should be the next build. This is task 1 of `REPORT.md` section G.
2. **"Yes, run v2"**, answering whether to pre-register and run a core-only, mask-robust v2.
3. **"Use per-example ranges"**, answering how the carver should treat within-example slope and relief gradients.

The scope was read-only measurement of saved A1 evidence plus two retained raw comparison windows. All execution ran under `owned_process_v3`.

The full record, with pre-registered rules written before each run, is [DISTRICT_CARVER_INPUT_CONTRACT_2026-11-12.md](../world_model/DISTRICT_CARVER_INPUT_CONTRACT_2026-11-12.md). Its sections 1 to 10 cover the design, v1, v2 and the range envelope.

## 2. Audit result

**TA-025 is partially addressed.** A carver input contract, a world-independent extractor and a measured A1 conditioning envelope now exist. The carver itself does not.

| Step | Pre-registered outcome | Key evidence |
|---|---|---|
| v1: mixed study windows, complete-window metrics | Stability **FAIL** (2/7 core usable); separability PASS vs A3 only | `cdc12/bank_r1/out/DESCRIPTORS.json` |
| v2: cores only, mask-robust metrics | Stability **FAIL** (4/7 core usable); separability PASS vs A3 only | `cdc12/bank_v2_r1/out/DESCRIPTORS_V2.json` |
| Author decision: per-example ranges for slope and relief | Envelope defined; A2 separates on 4 core descriptors (narrowly), A3 on 5 to 7 | `cdc12/envelope_r1/out/BANK_ENVELOPE.json` |

**What a carver can condition on now (A1):**

- **Stable scalars** (7 of 7 cores): structure-function Hurst exponent 0.43 to 0.68; drainage density 1.76 to 2.59 km/km2 at a 0.1 km2 threshold and 0.60 to 0.84 at 1 km2; moving-window 4 km hypsometry 0.29 to 0.66.
- **Per-example ranges** (author decision): median slope 1.09 to 3.46 deg; 90th-percentile slope 3.07 to 9.27 deg; 1 km relief 17 to 53 m; 4 km relief 37 to 175 m.
- Southland and Guadalete widen several bounds (bracketed in contract section 10).

## 3. Findings for the working session

| ID | Finding | Evidence | Suggested action |
|---|---|---|---|
| CA-01 | **The representative masks mix district core and neighbor context.** Descriptors measured on them shift directionally across the window. | Cordoba: whole window 2/7 stable, core 6/6 measurable stable (v1) | Carry an explicit core/context role raster for every bank example. Measure district descriptors on the core and transition descriptors on the context. |
| CA-02 | **The historical US and Uruguay masks have no core roles.** The US masks are declared whole-core by area equality; Uruguay has none and is excluded from the tally. | Manifest v5 `core_area_km2` | Propose core/context roles for the four US examples and Uruguay as author-review plates. Do not infer them silently. |
| CA-03 | **Exclusion cuts fragment the masks**, so complete-window metrics (4 km blocks, FFT tiles) cannot be measured. | Nebraska 1,474 km2 with zero complete 4 km blocks (v1) | Use only mask-robust forms (moving windows with a coverage rule, structure functions) in any bank metric. |
| CA-04 | **Cores of about 350 km2 or less are unstable in both split directions.** | Guadalete 356 km2, Southland 311 km2 (v2) | Author question 2 is open: keep the cores flagged as low-support, or redraw them toward 1,000 km2. |
| CA-05 | **Large confirmed cores carry real one-directional gradients**, so slope and relief are not single numbers. | Nebraska, Kansas and Iowa fail west/east only (v2) | Implemented as per-example ranges by the author's decision. A carver needs a within-district gradient parameter. |
| CA-06 | **The A1/A2 separation is narrow and rests on one raw, unmasked window.** | Texas is 4 to 20 percent below the A1 minima | Author question 3 stays provisionally open. Measure 2 or 3 masked A2 cores before treating the boundary as measured. |
| CA-07 | **Slope-area concavity, anisotropy and Laplacian texture are unstable** (1/7 or worse). | v1 and v2 diagnostics | Do not condition long profiles on measured concavity. Set them from authored outlet heights and the slope ranges. |
| CA-08 | **Accounting:** eight owner receipts and two pre-owner refusals are not in the shared ledger. | Section 6 | The integrator adds them: 77.374472 s total, of which 2 s are the refusals at the 1 s convention (section 6). |
| CA-09 | **Owner friction:** `owned_process_v3` requires the parent folder to exist and `out` to be fresh, and does not create `out`. This cost one failed launch and two refusals. | `tests_v2_r1`, refusals | Document this in `RUN_CONTROL.md`, or add a checked `--create-out` option. |
| CA-10 | **Concurrent edits:** this session wrote only new files. The working session is modifying `production_readiness.py`, `TESTING.md` and `tests/test_production_readiness.py`. | `git status` | No conflict expected. Review the new files before running the full suite. |

## 4. Architecture suggestion

The principle: **the descriptor extractor is the referee at both ends.** It defines the bank envelope from Earth examples and judges generated output against that same envelope. The loop is closed, and only the extractor's version changes the referee.

```
reference bank (manifest v5+)
  examples: frames, mask, core/context roles, use limits
        |
        v
[bank_descriptors]  world_model.district_descriptors + tools/*_worker_v2
        |            pinned code hash; output DESCRIPTORS_V2.json
        v
[bank_envelope]     tools/district_bank_envelope_v1  -> BANK_ENVELOPE.json
        |            scalars + per-example ranges + transition descriptors (later)
        v
[district_carver]   carve(district, authored_controls, neighbors, envelope, seed, spacing=50)
        |            1 target draw   2 channel network to drainage-density targets
        |            3 profiles from authored outlets + slope ranges
        |            4 interfluve fill with Hurst-consistent detail
        |            5 short relaxation with the existing fitter/hydrology   6 re-route
        v
[carver_acceptance] same extractor on the output: inside envelope? authored hydrology kept?
                     novelty (no example patch match)? otherwise record failure, never widen
```

**Placement and contracts:**

1. **Manifest schema (proposed v6).**
   - Per example: `core_support` (`core_role` | `mask_is_declared_core` | `excluded`), a role raster reference, and transition-role keys.
   - Per bank: a `descriptor_envelope` with path, sha256, extractor code hash and schema.
   - `production_readiness` should report an envelope's presence and pass state, replacing the generic `consumer_binding_open`. Metadata acceptance (count, area, continents) stays separate and cannot satisfy it.
2. **Runner placement.**
   - A new stage after `controls` and before `fine_stage_integration`.
   - It reuses the pinned v127 fitter and hydrology for relaxation (step 5) instead of replacing them.
   - Explicit version pin; no automatic latest-version switch (TA-005 principle).
3. **Authored controls are fixed inputs, not fit targets:** outlet, prescribed drainage, identified features, district polygon and the non-Earth border deviation fraction (default 0). Any contact with an authored feature is shown to the author first (2 November rule).
4. **World independence.** `district_descriptors.py` and both workers read no world profile; the LP manifest only names the bank. The same pipeline serves other banks and other worlds.
5. **Transitions.** Context-role cells are measured with the same extractor to give per-neighbor transition descriptors and widths. Blend target vectors across district boundaries over that width.
6. **Novelty gate.** Cap the maximum normalized cross-correlation of 5 km detrended patches against all example frames, over 8 rotations and reflections. Calibrate the threshold on unrelated within-bank pairs.

## 5. Suggested order for the working session

1. Review the new files and run the complete local suite with `tests/test_district_descriptors.py` (12 tests, passing in isolation). Commit them on a branch. This session did not commit.
2. Add the receipts in section 6 to the ledger.
3. Prepare author-review plates for core/context roles on the four US examples and Uruguay (CA-02), and ask questions 2 and 3 (CA-04, CA-06).
4. Measure 2 or 3 masked A2 cores from the retained A2 windows, without new acquisition.
5. Then **task 2, the minimal carver** on a bounded LP-E024 area of the unit-1 50 m control grid. This needs one terrain attempt (7/14 used) and one layout. The layout allowance is exhausted, so this needs the author's approval.

Pause bank collection for the other 22 banks until the carver passes once; this carries forward the `REPORT.md` recommendation.

## 6. Files and receipts

**New files** (untracked; review before integration):

- `ChatGPT/world_model/district_descriptors.py`
- `ChatGPT/world_model/tests/test_district_descriptors.py`
- `ChatGPT/world_model/tools/district_descriptor_worker_v1.py`
- `ChatGPT/world_model/tools/district_descriptor_worker_v2.py`
- `ChatGPT/world_model/tools/district_bank_envelope_v1.py`
- `ChatGPT/world_model/tools/geotiff_window_to_npz_v1.py` (runs in the GIS pilot environment)
- `ChatGPT/world_model/DISTRICT_CARVER_INPUT_CONTRACT_2026-11-12.md`
- evidence under `ChatGPT/world_model/evidence/LP_R04_20261025/cdc12/`

**Owner receipts** (`cdc12/*_owner.result.json`):

| Receipt | State | Seconds |
|---|---|---:|
| tests_r1 | exited 0 | 9.07 |
| conv_texas_blackland | exited 0 | 0.72 |
| conv_la_mancha | exited 0 | 0.82 |
| bank_r1 | exited 0 | 26.16 |
| tests_v2_r1 | failed (no output folder; retained) | 0.21 |
| tests_v2_r2 | exited 0 | 13.52 |
| bank_v2_r1 | exited 0 | 24.47 |
| envelope_r1 | exited 0 | 0.42 |
| Two pre-owner refusals (path parent missing; output pre-created) | refused | 2.00 |
| **Total (exact)** | | **77.374472** |

- Owned seconds are 75.374472; the two refusals add 2.00 at the 1 s convention. The earlier "77.39" was a sum of rounded values.
- Output was 34,811,174 bytes, mostly the two comparison window copies.
- No layout, terrain attempt, download, source, mask or manifest change was used.
- **Balance, corrected after PR #48:** Codex's central ledger stands at 2,106.60 s and 5,128,252,039 bytes *before* this spend. After it: **2,029.23 s and 5,093,440,865 bytes**. The earlier 2,201.86 s figure assumed the older 2,279.25 s baseline and is withdrawn. Codex's five owners are not double-charged here.

## 7. Coordination update after PR #48 (manifest v6 source-use qualification)

Codex reports PR #48 merged, with all four CI checks passing. The shared checkout is at `a01fa78a2` on `codex/reference-use-qualification-20261112`.

As Codex asked, this session made no branch, index or root-ledger changes. This section and the balance line above are edits to this session's own untracked documents only. No measurement or test was run for it.

### Two different things: keep them distinct

| | Source-use qualification (Codex, manifest v6) | Carver readiness (this study) |
|---|---|---|
| **Question** | May these eight Earth landscapes be used, and for what? | Can a carver be conditioned and judged, and does it generate acceptable terrain? |
| **Status** | **QUALIFIED for `relative_landform_comparison` only.** 12,322.325625 km2 across four continents; 12,071.28 km2 of complete eligible 50 m comparison cells. | **NOT READY.** A conditioning envelope exists (contract section 10), but there is no carver code, no generated terrain and no novelty threshold. A1/A2 separation is narrow. Author questions 2 and 3 are open. |
| **Refused** | Absolute-height fusion, invented error weights, erosion-rate calibration, Earth-patch seed export, complete-catchment claims | Nothing yet certified |

Source-use qualification is a precondition for using these descriptors; it is not carver readiness. Neither certifies the full descriptor vector or any generated terrain.

### Compliance of this study with the v6 use profile (for the integrator to rule)

This study ran on manifest v5, before v6 existed. Reading v6's stated contract, four points need checking before its descriptors are used under v6:

1. **Drainage density uses heights outside the eligible mask.** Routing runs over every valid height in the frame, so catchments are not cut at the mask edge. v6 requires complete eligible stencils and refuses complete-catchment claims. So drainage density may be outside the qualified use as measured. A compliant variant would route on eligible cells only and report truncation, which biases density near mask edges.
2. **The moving-window relief and hypsometry accept 75 percent window coverage.** v6 requires complete eligible stencils. The compliant form needs 100 percent coverage, which reduces the number of window centres on fragmented masks.
3. **The structure function requires only both pair endpoints to be eligible.** v6's segment descriptors require complete eligible segments.
4. **Role-specific (core-only) values did not exclude v6's uncertain boundary bands:** 250 m for Southland and 150 m reconstructed for Spain. They need re-measurement with those bands excluded.

Consistent with v6 already:

- No absolute heights are used.
- No raw patches are exported.
- Uruguay is excluded from core counts as mixed context.
- The proposed novelty check compares generated output against examples and seeds nothing from them.
- The slope stencil (3 x 3 at 50 m, each cell made of four eligible 25 m cells) is complete.

The cleanest integration is for the carver to take its relative-relief, slope and segment targets from v6's executable consumer (`reference_use.py`, its 240 verified distributions). The `district_descriptors.py` measures would be kept only where v6 has no equivalent: drainage density, Hurst exponent and hypsometry. Those would be re-measured in compliant form, or ruled on explicitly. That avoids two competing descriptor frameworks, which Codex has said it will not build.

### Test validation status

- Codex's 339-test run loaded this study's **first nine** tests only.
- The current module adds the v2 measurements and **12** tests, which passed in isolation under `owned_process_v3` (`cdc12/tests_v2_r2`, 13.52 s). They have **not** run in the complete suite or CI.
- The v2 edits changed `district_descriptors.py` after Codex's snapshot.
