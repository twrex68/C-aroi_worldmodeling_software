# Cëaroi S12 handoff: the R93–R99 topography build after the critical review (2026-09-26)

> **Superseded as the current state by `CEAROI_S12_HANDOFF_2026-09-26b.md` (the 2026-09-26 day session: R100 recorded,
> the locator and island bindings made, D27 repaired at source with driver v18). This file remains the record of the
> candidates' numbers (§3), the rerun instructions (§7) and the preservation inventory (§8).**

Written at the end of the 2026-09-26 night session, for continuing in a fresh session. Integrator-maintained (R14-5).
It supersedes the start-of-S12 handoff (`CEAROI_S12_HANDOFF_OPUS_2026-09-24.md`) as the *current state*. That file
still holds the S12 order of work, the gates and the standing reflexes, which are unchanged.

**Status in one paragraph.**
- Two heights-v17 candidates await the author's sign-off: **Ela Tarëm (ET) v4** (chain P2) and **Lishan–Palantine
  (LP) v5** (chain Q3).
- They carry every ruling from R92 to R99: fjord uplands, lone-cluster uplands, island variety, cliffs, super rivers,
  canyons, plains variety.
- Before showing them, I reviewed them critically against the author's references (the author's instruction). That
  review found seven problems in the first builds; each was fixed at source in a new producer version.
- The author's decision batch 14 (**ADQ-102…113**) is open. Every question has a built default.
- Nothing is running. No producer is mid-edit.
- The handoff checks found one new defect, **D27**, and corrected one unmeasured claim, **F30**. Both are recorded
  below and in the audit.

---

## 1. Read first, in this order

1. **This file.**
2. `AGENTS.md`: the entries S12-9 (this handoff), S12-8 (the candidates) and S12-6 (R93–R99 and the fidelity
   specification).
3. `prompts/CEAROI_MASTER_PROMPT_physical.md`. It governs:
   - ask, don't decide, on art choices;
   - use tracked runs;
   - never overwrite a generation;
   - keep null paths;
   - make plates before building on results;
   - preserve everything.
4. **The rulings of this line:**
   - `AUTHOR_RULINGS_2026-09-25_R92.md`: build the full sheets;
   - `_R93.md`: the fix round, infilled troughs, maximum detail, preserve everything;
   - `_R94.md`: the fjord upland numbers;
   - `_R95_R97.md`: carries **R95–R99**.
5. **`CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md`, the working record of this build.**
   - §0: the author's 14-point FIDELITY SPECIFICATION (what "complete" means).
   - §4: the fix log F15–F39, then the **handoff-check block**.
   - §6: the named defects D1–**D27**.
   - §7: the generations, the archive and the registry.
6. `CEAROI_S12_STAGES_G_A_B_DOSSIER_2026-09-24.md` **§13**: the build, what the critical review found, and the
   candidates' numbers table.
7. `AUTHOR_DECISION_QUEUE.md`, **batch 14** (ADQ-102…113).
8. **The plates**, `Review/overlays and ai output/S12_sheet_build_v3/`:
   - per sheet: `<slug>_v17_overview`, `_profiles`, `_sites_1..3`;
   - the review crops beside their references: `ela_tarem_v4_review_sites`, `lp_v5_review_sites`;
   - `lp_v5_fjord_review`;
   - the before/after plates: `ela_tarem_review_v2_vs_v4`, `ela_tarem_since_S12-5`, `lp_since_S12-5`.
9. **Memory notes:**
   - `host-tooling-pitfalls` (items 5, 7 and 8 bit this session);
   - `lem-texture-roughness`;
   - `lem-anisotropic-grid-combing`;
   - `cearoi-model-method` (new rule: record only measured numbers).
10. **For the stages and the order of work:** `CEAROI_S11_TERRAIN_DETAIL_ARCHITECTURE_2026-09-24.md` (stages A–I)
    and `CEAROI_S12_HANDOFF_OPUS_2026-09-24.md` §3–§5.
11. **The full session transcript, if needed:**
    `~/.claude/projects/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e.jsonl`
    (117 MB).

---

## 2. The state carried (exact names)

All generations are in `v3_new_world/modeling/intermediates/rf1/` (`$RF` below). Every one is tracked: a
PROVENANCE.json, and the code closure in `registry/code_store`.

### 2.1 The candidates (status: CANDIDATE, awaiting the author)

| stage | Ela Tarëm v4 (chain P2, done 04:01) | LP v5 (chain Q3, done 04:58) |
|---|---|---|
| fjord regions | — | `fjord_regions_20260926_v1_lp` (chain N) |
| C: fields | `uplift_field_20260926_v4_ela_tarem` (Stage C **v15**, `--canyon-apron 0.3`) | `uplift_field_20260926_v4_lp` (Stage C **v14**, chain Q2) |
| D: landscape model | `mountain_lem_20260926_v4_ela_tarem` (driver **v13**) | `mountain_lem_20260926_v5_lp` (driver **v14**, refitted from chain Q2's tiles) |
| E: glacial | `glacial_20260926_v4_ela_tarem` | `glacial_20260926_v5_lp` (fjord trough set) |
| F: plains, rivers, cliffs | `heights_v17_20260926_v4_ela_tarem` (Stage F **v6**) | `heights_v17_20260926_v5_lp` (Stage F **v6**) |
| **drainage integrity v3: THE CANDIDATE SURFACE** | **`drainage_integrity_20260926_v4_ela_tarem/ela_tarem_elev_integrity.npy`** | **`drainage_integrity_20260926_v5_lp/lp_elev_integrity.npy`** |
| routing QA v2 | `routing_qa_20260926_v4_ela_tarem` | `routing_qa_20260926_v5_lp` |
| sheet plates v3 | `plates_v17_20260926_v4_ela_tarem` | `plates_v17_20260926_v5_lp` |
| review sites and crops | `review_sites_20260926_v4_ela_tarem`, `plates_review_20260926_v4_ela_tarem` | `review_sites_20260926_v5_lp`, `plates_review_20260926_v5_lp` |
| R94 fjord review | — | `plates_fjord_review_20260926_v5_lp` |
| before/after plates | `plates_before_after_20260926_v1_ela_tarem` (ET v2 vs v4), `_v2_ela_tarem` (the S12-5 candidate vs v4) | `plates_before_after_20260926_v1_lp` (the S12-5 candidate vs v5) |

**Partitions (inputs):** `partition_20260925_v17e_ela_tarem` and `partition_20260924_v17d_lp`.

**Other inputs:**
- `range_types_ruled_20260925_v4`;
- `range_atlas_20260924_v1`;
- `ranges_20260925_v4_ela_tarem`;
- the promotion file `partition_20260925_v17e_ela_tarem/promotion.json`.

The other nine sheets are untouched by this build: they carry their v14/v15/v16 heights and partitions v17b–e.

### 2.2 The producers in use (in `v3_new_world/modeling/scripts/`)

| stage | producer | what it adds (fix log) |
|---|---|---|
| fjord regions | `c1_fjord_regions_v1.py` | the R94 fjord uplands (LP) |
| C | `l3_uplift_field_v13.py` | meandering canyon courses, lobed outline, caprock (F33); islands with highland centres, size-scaled peaks (F35); `--lc-sigma-km`, `--lc-k` (F34) |
| C | `l3_uplift_field_v14.py` | a 2,000 m cap on islands without drawn mountains (F37). A null test showed it is bit-identical to v13 on ET |
| C | `l3_uplift_field_v15.py` | `--canyon-apron F`: the canyon plateaus rise from a regional apron (F38). `--hole-max-margin-km2` is left at its default of 1,000: the change was tried and rejected |
| D | `l3_mountain_lem_v13.py` | soft ceiling (F31); the canyons' inner gorge (F33); `--family-rough-v 2`, start relief plus erodibility noise (F30) |
| D | `l3_mountain_lem_v14.py` | the one-summit rule for plateau lones (F39). The tile signature is unchanged |
| E | `l3_glacial_v2.py` | (unchanged this session) |
| F | `l3_plains_stage_v6.py` | the antecedent spread bounded by the channel bed and the 1 m land floor; a second land floor after the super rivers (F32) |
| integrity | `l3_drainage_integrity_v3.py` | water gaps up to 800 m through mountain barriers (F29) |
| QA | `c1_terrain_routing_qa_v2.py` | |
| plates | `plates_sheet_build_v3.py`, `plates_review_v1.py`, `plates_fjord_review_v1.py`, `plates_before_after_v1.py` (new), `c1_review_sites_v1.py` | |
| runner | `c1_tracked_run_v2.py` | |
| archive | `c1_archive_scratch_data_v1.py` | |
| registry | `c1_generation_registry_v5.py` | |

**Generated but NOT used:** `l3_mountain_lem_v15.py` (the "start above target" rule, window-tested; it does not reach
lone 148, F39).

**Rejected, never used by a tracked run:** Stage C v12 (F26).

The patchers that built each version are in `scripts/_s12_patchers/` as `make_<producer>_v<N>.py`, with the code
blocks they inserted in `_s12_patchers/blocks/`.

### 2.3 Chains and logs

- **Chain scripts**, in `scripts/`, with copies in `_s12_patchers/`:
  - `c1_s12_chain_p2_v1.sh` (ET v4);
  - `c1_s12_chain_q2_v1.sh` (LP v4 field and tiles);
  - `c1_s12_chain_q3_v1.sh` (LP v5, generated by `_s12_patchers/scratch_2026-09-26/make_chain_q3.py`);
  - the earlier N, N2–N5, P and Q.
- **Chain logs:** `v3_new_world/modeling/logs/chain_{n,n4,n5,n5b,p,q,p2,q2,q3}_20260926.log`.
  - `chain_n5` is interleaved by the double launch.
  - The `.provenance.json` sidecars beside the `n5`, `n5b`, `q` and `q2` logs were written by unrelated ET Stage D runs,
    an overlap artifact. It is recorded as erratum **E004** in `registry/PROVENANCE_ERRATA.json`; the files are left
    untouched.
- **Per-run logs:** `registry/run_logs/<run_id>_attempt<N>.log`. **Ledger:** `registry/RUN_LEDGER.jsonl`.

### 2.4 Superseded (status: RECORD; kept, never delete)

| set | status and reason |
|---|---|
| chain N (v1) | ET, every `*_20260926_v1_ela_tarem`: Stage F v4 put 28,009 cells below sea level (F28). LP `uplift_field_20260926_v1_lp` only: its Stage D was killed in the double launch. **The S12-7 entry in AGENTS names `drainage_integrity_20260926_v1_<slug>` for both sheets; the LP one was never made.** |
| chain N4 (ET v2) | the set the critical review measured (F30–F35) |
| chains N5 / N5b (LP v2) | no generation: stopped at 192 of 196 tiles |
| chain P (ET v3) | all gates green; superseded for the canyon apron only (F38) |
| chain Q (LP v3) | `uplift_field_20260926_v3_lp` only (the 4,284 m island, F37) |
| chain Q2 (LP v4) | `mountain_lem_20260926_v4_lp` (two twin-topped plateau lones, F39) and `glacial_20260926_v4_lp`. Its field and its tiles carry into LP v5 |
| the S12-5 candidates | `heights_v17_20260925_v2_lp` and `heights_v17_20260925_v3_ela_tarem`: superseded by the R93 fix round, kept for the before/after plates |

### 2.5 The author's open decisions: batch 14 (each has a built default)

| ADQ | question | built default |
|---|---|---|
| 102 | authored passes inside raised uplands | released as cols on the plateau |
| 103 | R94 "average/heights" after or before the carving | after (the final mean meets the ruling) |
| 104 | how dissected the fjord upland is | 35 Myr. **Updated with the LP v5 measurement:** final hull deficit 328 m and 31% cut > 300 m (Norway 311 m / 27%); about 0.7 of Norway's dissection relative to height |
| 105 | the Riftlands' closed sub-basins | kept closed, draining underground |
| 106 | the R99 canyons | as built, with the apron |
| 107 | the R97 super rivers | as built (ET 1, LP 1; the dominant candidates were skipped for short main stems, as listed) |
| 108 | authored islands | as built; check 003/004 on the plates |
| 109 | integrity limits and deep mountain basins | as built; the basins are listed (D16) |
| 110 | the R95 lone-cluster uplands' reach and depth | as built (membership 45 km, K ×3, T 25 Myr) |
| 111 | island heights (R98) | as built; option (c): no "flat" character above a size |
| 112 | passes inside ranges are flat plates | shape each as a saddle (D23) |
| 113 | a lone lower than its upland (LP lone 148) | the upland dips around it (D24) |

---

## 3. The candidates' numbers

Regenerated from the reports at the handoff: `archive_s12_20260925/handoff_checks/summary_{et_v4,lp_v5}.json`.

| | Ela Tarëm v4 | LP v5 |
|---|---|---|
| Stage D gates | all green | all green but **one summit per lone** (lone 148, D24) |
| Stages E, F and integrity | all green, land above sea included | all green, land above sea included |
| range mean, record → build | 2,975 → 2,417 m | 4,319 → 3,263 m |
| range cells at the ceiling (max per range) | 0.43% (v2: 1.01% flat) | 0.15% |
| **hill cells held on the R19 cap (D27)** | **19,109 (8.3%)** | **32,564 (6.7%)** |
| texture coherence at the review sites (Earth ranges 0.27–0.37) | R07 0.363, dissected 0.313, glacial 0.364, Andean 0.282, alpine 0.299 | himalayan 0.275, alpine 0.370, range 0.331; fjord site 0.439 (Norway 0.36) |
| uplands carved > 100 m / > 500 m | 50% / 25% (v2: 30% / 12%) | 40% / 18% |
| lone-cluster uplands (Stage D fit groups; the Stage C field counts in brackets) | 643,163 cells in 12 groups (field: 642,633 in 12 clusters) | 880,826 cells in 50 groups (field: 891,935 in 66 clusters); fjord upland 2,360,584 cells in 32 groups (field: 2,634,451) |
| islands | 22 generic; island 6 now 1,175 m with highlands (v2: 556 m) | 159 generic (16 "flat"); stamp-less peaks ≤ 2,000 m |
| R99 canyons | 2 systems on an apron. Courses 745.5 km (sinuosity 1.25) and 445.0 km (1.51). Inner gorge on 670 trunk cells: depth p50 1,183 m (max 1,704), half-width p50 5.8 km | — |
| R97 super river | mouth y1103 x1145; 53,137 m³/s; 1,862 km; sinuosity 1.36; 138 oxbow scars; 59 km delta. The dominant candidate was skipped (104 km main stem) | mouth y1221 x3092; 24,234 m³/s; 1,406 km; sinuosity 1.28; 98 oxbow scars; 43 km delta. The first candidate was skipped (188 km) |
| R96 island cliffs | 20.0% of the coastline by length (23 arcs), drops 119–278 m | 20.0% (150 arcs), drops 118–278 m |
| lowland features | 1,104 meander reaches, 4,480 oxbows, 1,562 fans, 22 deltas | 1,483 meander reaches, 6,099 oxbows, 4,110 fans, 21 deltas, 5 lake beds |
| plains relief, record → v17 (2–6 / 6–15 / 15–40 km) | 3.0 / 5.0 / 10.3 → 4.9 / 13.6 / 28.7 m | 3.4 / 6.0 / 11.3 → 4.6 / 11.8 / 23.6 m |
| glacial trunks / heads | 35,583 km / 3,158 | 862,926 km / 42,174 |
| integrity: depressions → unresolved | 18.68% → 0.25% of land (53 residual) | 16.48% → 0.18% (2,092 residual; 263,109 km² sanctioned) |
| worst unresolved basins | 20,636 km² / 818 m deep (y3572 x4043); 9,824 / 917; 7,053 / 749 | 10,220 km² / 1,037 m (y3699 x3989); 10,616 / 1,064; 8,029 / 1,229 |
| routing QA: grid alignment (Earth 1.47–3.65), density (Earth 0.18–0.29 km/km²) | 1.817, 0.274 | 2.052, 0.262 |
| rivers in valleys / large rivers in valleys | 96.4% / 99.7% | 97.0% / 99.5% |
| R94 fjord band (LP window, 0.9 km/px): hull deficit / > 300 m / > 500 m | — | 328 m / 31% / 22.5% (Norway 311 m / 27% / 10.5%) |

**Family bands, landscape model over Earth.** These are absolute band-RMS ratios from the Stage D reports
(`family_bands_vs_earth`). LP v5's are identical to v4's (the same tiles).

| family (ETOPO anchor) | LP 2–6 / 6–15 / 15–40 km / hull | LP cells | ET 2–6 / 6–15 / 15–40 km / hull | ET cells |
|---|---|---|---|---|
| alpine (Alps) | 1.06 / 1.11 / 1.36 / 1.21 | 1,521,954 | 0.74 / 0.82 / 1.26 / 0.86 | 227,084 |
| fjord (Norway) | 0.88 / 1.07 / 1.81 / 1.11 | 184,045 | — | — |
| himalayan (Himalaya front) | 1.12 / 1.17 / 1.24 / 1.42 | 652,174 | 0.37 / 0.59 / 0.90 / 0.63 | 27,123 |
| Andean (Andes central) | 0.75 / 0.87 / 1.03 / 1.10 | 518,606 | 1.20 / 1.20 / 1.17 / 1.40 | 792,711 |
| dissected (Allegheny plateau) | 2.82 / 3.28 / 4.22 / 2.80 | 6,166 | **4.92 / 6.14 / 6.17 / 7.36** | **767,392** |

The dissected family runs 5–7× the Allegheny anchor on ET, where it covers 767,392 cells. The anchor is a low
plateau: its 10 km local relief has a median of 220–380 m, depending on the scale (`dem_anchors_20260924_v1`), against
ranges authored up to about 3 km. So an absolute ratio is expected to
run high, and the texture is inside the Earth band (R07 0.363). This family is still **uncalibrated (D14)**: its
anchor and its relief-relative calibration are open, as are the volcanic, trellis and rift/plateau families.

---

## 4. What this session found (the lessons, with their evidence)

**The critical review** compared the ET v2 plates, and then ET v3, with the author's references at matched km/px.
The review crops sit beside ETOPO windows of the Alps, Andes, Himalaya, Norway, the Southern Alps, the Colorado
Plateau, the Ethiopian Rift, Basin and Range, Hawaii, Iceland, Kauai, Réunion, Tibet, the Allegheny and the
Appalachian Valley and Ridge. It found:

1. **F30: texture needs a number.** Its absence let the dissected ranges comb into parallel scratches.
   - *The measure:* the structure-tensor coherence of the high-pass relief on rough ground, resampled isotropically to
     the build's coarse axis (`texture_coherence_probe.py`). The Earth band for ranges is 0.27–0.37.
   - *What works:* seeded start relief (0.38) plus lithologic erodibility variation (0.36).
   - *What fails:* uplift variation crumples the network into radial basins (0.40); larger channel heads comb WORSE
     (0.515); a flat start changes nothing (0.407); the coarse iso-mode is busy (0.22).
   - All twelve values were measured at the handoff (`r07_measures.json`).
2. **F31: the envelope fit flattened the top 1% of every range.** The soft tanh knee fixed the ranges.
   - It did **not** fix the hills. See D27, found at the handoff by following the unmoved hill number to its cells.
3. **F32: the antecedent carve's lateral spread cut plains below sea level.** It is now bounded by the channel bed and
   the 1 m floor, and a second floor follows the super rivers.
4. **F33: the canyons read as "cookies" with a straight trunk.** They now have an entrenched-meander course (band-passed
   direction noise, no self-crossing), a lobed rim of variable width, caprock variation, and an inner gorge cut after
   the fit.
   - F38: the regional apron (30% of the plateau height, fading over 0.6 R) makes the canyon country rise from the
     plains.
5. **F34: the lone-cluster uplands were narrow skirts.** Membership now works at 45 km, with erodibility ×3 and
   T 25 Myr, and makes one carved upland per cluster.
6. **F35 and F37: the islands were smooth low domes.** They now take size-scaled peaks with 1–5 highland centres and
   T 12 Myr. Islands without drawn mountains are capped at 2,000 m after one reached 4,284 m.
7. **F39: the one-summit rule missed plateau lones.** Driver v14 fixes it. Lone 148 remains (D24, an author question).
8. **F36: CRLF in `crops.txt`** broke the review step. The chains strip `\r`.
9. **The R94 fjord band on the full sheet.** Stage D alone carves less than the calibration window did (252 m against
   349 m). The glacial trough pass brings the final surface to 328 m / 31% / 22.5%.
10. **Process lessons.**
    - Overlapping tracked chains defeat the runner's retry rule. The runner counts the other chain's folders as its
        own output, so it does not retry a native crash. Each chain therefore gets 3 passes and resumes from its tile
        checkpoints.
    - Never edit a script a chain is running. Kill a chain by its ROOT bash.
    - The host crashed natively many times (0xC0000005, 0xC0000409). LP's Stage F failed five of six attempts before
      passing. Every surviving generation passed its gates.

---

## 5. What still falls short (open defects; the audit §6 has the detail)

**Build defects with a known fix:**

| id | defect | proposed fix | cost |
|---|---|---|---|
| **D27** (new) | plateau hills held on the R19 cap as smooth, uncarved ground: ET 19,109 / LP 32,564 cells, patches up to about 1,900 px. The driver lifts hills that touch an upland onto the plateau (`l3_mountain_lem_v13.py` lines 458–468) but lifts the ceiling only inside the upland mask (line 488) | driver **v16**: lift these hills' ceiling with their start (plateau level + record relief + 100 m) | the ceiling is not in the tiles or the signature, so the tiles resume. About 45 min per sheet from the fits to the plates |
| D22 | radial "starbursts" where a range encloses a margin patch larger than 1,000 km² (worst on LP's alpine range). The uplift funnel sets the pattern (0.27 in the patch vs 0.66 around) | a longitudinal valley: a trunk along the gap and out through its lowest rim. Tested and rejected: the hole-limit change and a rough start | Stage C + D |
| D25 | smooth, level remnants of the fjord plateau between the valley heads (transect E-W 880 is level at about 1,950 m for about 90 km) | a rougher pre-carve plateau (several % multi-scale relief) and a longer carving reach | an LP Stage D rerun, about 2 h |
| D26 | 1–4 px lone stamps stand as needles; isolated lones read as "fried eggs" | widen tiny lones into cones; add membership noise to break the ring | Stage C |
| D16 | deep intermontane basins behind rescaled ranges (the worst are listed in §3) | an outlet-preserving rescale in Stage D (ADQ-109) | Stage D |

**Waiting on the author:**
- D23: passes held as flat plates (ADQ-112);
- D24: lone 148 (ADQ-113);
- D11/D12 (ADQ-102/103), which are built as recommended.

**Declared limits (not faked):**
- D17: no knobby ice-scour texture; LP north's native N-S cell is 2.25 km.
- D20: 3–4:1 native cells at high latitude.
- The fjord coast is the author's drawn water, so the troughs stay dry above sea level.

**Not yet evidenced or checked** (status as recorded in the audit):
- D2: the volcanic and plateau families take the v2 roughness without a window test of their own.
- D3, D4: fixes pending evidence.
- D5: Stages E and F route on the native grid.
- D6, D7.
- D13: the rotated fixtures.
- D14: the dissected, volcanic, trellis and rift/plateau families are not calibrated.
- D15: the land-to-seabed sections.

---

## 6. The recommended order for the next session

1. **Show the author the candidates and batch 14** (the plates in §1.8; the numbers in §3). Ask; don't decide the art
   questions.
2. **Fix D27 at source** (driver v16; a null path that reproduces v14 bit-for-bit with a flag).
   - Refit both sheets from the archived tiles (§7.2), then Stages E–I.
   - This is a bug fix, not an art choice, but new candidates replace the ones under review, so tell the author before
     running it.
3. **Apply batch 14 as answered:**
   - ADQ-112 saddles (D23);
   - ADQ-113 (D24);
   - ADQ-111 flat islands;
   - ADQ-109, the outlet-preserving rescale (D16).
   Then D22, D25 and D26. Plate and review each change before the next.
4. **Roll out to the other nine sheets** (after the LP/ET sign-off):
   - R94 fjord coasts: Kethara, the parts of Sironia (confirm the extents on a regions plate), Kal Torith, Maris
     (confirm any extra extent) and the south of Arisca-Ulthwain;
   - R96 cliffs: Karas Guran 10%, Kethara 10%, Kal Ushar 15%, the others R23-3; islands 20% everywhere;
   - R97: Karas Guran ≥ 2 super rivers;
   - R95/R98 everywhere.
5. **Then the S12 order:** H (world islands) → I (assembly) → climate pass 3 (with the deferred ADQ-67…69) → preserve →
   L9 → maps → globe.

---

## 7. How to run

### 7.1 The standing way

Every producer runs through the tracked runner, from `v3_new_world/modeling/scripts`:
```
python c1_tracked_run_v2.py --authority "R##..." --why "..." --retries 2 -- <producer.py> <args>
```
The exact tracked command of every candidate generation is in its PROVENANCE.json (`run.command`).

**ET v4 (chain P2).**
- **Stage C:**
  ```
  l3_uplift_field_v15.py --slug ela_tarem --part $RF/partition_20260925_v17e_ela_tarem --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1 --ranges $RF/ranges_20260925_v4_ela_tarem --extra $RF/partition_20260925_v17e_ela_tarem/promotion.json --lone-uplands --island-uplands --release-upland-passes --canyons large,medium --canyon-apron 0.3 --lc-sigma-km 45 --lc-k 3.0 --out $RF/uplift_field_20260926_v4_ela_tarem
  ```
- **Stage D:**
  ```
  l3_mountain_lem_v13.py --slug ela_tarem --field $RF/uplift_field_20260926_v4_ela_tarem --out ... --work <work>/ela_tarem --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 8 --upland-steps 300 --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --tag sheet_ela_tarem_v4
  ```
- **Stage E:** `l3_glacial_v2.py --slug ela_tarem --field ... --lem ... --out ...`
- **Stage F:** `l3_plains_stage_v6.py --slug ela_tarem --field ... --lem ... --glacial ... --out ... --plains-variety --super-rivers 1 --cliff-island 0.20`
- **Integrity:** `l3_drainage_integrity_v3.py --slug ela_tarem --heights <F>/ela_tarem_elev_v17.npy --partition partition_20260925_v17e_ela_tarem --field ... --out ...`
- **QA:** `c1_terrain_routing_qa_v2.py ... --sinks <I>/..._integrity_sinks.npy --basins <I>/..._integrity_basins.npy`
- **Plates and review:** `plates_sheet_build_v3.py`, then `c1_review_sites_v1.py`, then `plates_review_v1.py` with the
  `--crop` lines of `crops.txt`.

**LP v5 (chain Q3).** The same, with these differences:
- **Stage C:** `l3_uplift_field_v14.py`, with `--part $RF/partition_20260924_v17d_lp --fjord-regions $RF/fjord_regions_20260926_v1_lp`,
  no `--ranges`, `--extra` or `--canyons`.
- **Stage D:** `l3_mountain_lem_v14.py`, with `--workers 14` and `--tag sheet_lp_v5`.
- **Stage E:** adds `--fjord-w0 2.0 --fjord-wmax 5.0 --fjord-g0 200 --fjord-gmax 1000 --fjord-rcap 0.5`.
- **Fjord review:** `plates_fjord_review_v1.py ... --crop 560 3380 260 560 --km-px 0.9` and three E-W transects (rows
  700, 880 and 1000).

### 7.2 Resuming Stage D from the archived tiles (for D27 or any refit)

- A tile resumes when its bounding box and its signature match. The signature is
  `<absolute field path>|kalp|u0|D|acc_scale|dt|max_steps|ISO_MIN|window origin|iso_mode|family_carve|upl:…|fr:2`
  (`l3_mountain_lem_v13.py` line 537).
- Version bumps, `--workers`, `--out` and `--work` are not in it. Changing any argument that is, the field path or the
  family-roughness version invalidates every tile.
- The candidates' tiles were written to the old session's scratchpad (`_work_chain_p2/ela_tarem`,
  `_work_chain_q2/lp`). They are **archived** at:
  - `intermediates/archive_s12_20260925/_work_chain_p2/ela_tarem/` (52 files);
  - `.../_work_chain_q2/lp/` (195 files).
- **Copy them to a new work folder before resuming. Never point `--work` at the archive:** the driver writes into its
  work folder.

### 7.3 The measures (scratch tools, in `_s12_patchers/scratch_2026-09-26/` unless noted)

| tool | what it measures |
|---|---|
| `texture_coherence_probe.py` | the coherence and axis-lock measure, with the ETOPO anchors |
| `r07_measure.py` | the R07 window tests: numbers and a physical-proportion plate |
| `v3_summary.py <slug> <tag>` | the one-page numbers of a candidate set |
| `hill_cap_check.py <out>` | D27 |
| `../scratch_2026-09-25/fjord_metrics.py` | the R94 band against Norway ETOPO. Arguments: `"name\|path\|y0\|x0\|cy0,cx0,h,w"` |
| `../scratch_2026-09-25/render_phys.py` | physical-proportion renders |

### 7.4 Host reflexes that bit this session

- Run tracked chains one at a time. If they must overlap, give each chain 3 passes.
- Strip CRLF in bash reads.
- Write patchers with the file tool, not heredocs.
- Never edit a running script.
- Re-run anything to be adopted until it matches bit-exactly. The host crashes Python at random: an i9-14900F with
  suspected Raptor Lake degradation.

---

## 8. Preservation and the audit trail (checked at the handoff)

| what | where | check |
|---|---|---|
| **producers and chains** | `v3_new_world/modeling/scripts/` | indexed in `registry/CODE_INDEX_20260926_v2.json` (2,490 code files; v1 at 05:02 had 2,487); the tracked closures are in `registry/code_store/` |
| **patchers, blocks, scratch tools, test scripts, as-run driver texts** | `scripts/_s12_patchers/` (`blocks/`, `scratch_2026-09-25/`, `scratch_2026-09-26/`) | `PATCHER_MANIFEST.json` matches the disk (sha256). Refreshed at the handoff with `archive_scratchpad_v2.py`: 138 files, 4 new, none changed or missing |
| **generations** | `intermediates/rf1/`: 51 folders dated 2026-09-26 | every one has PROVENANCE.json with return code 0 |
| **the session scratchpad**: every window test, prototype and Stage D tile checkpoint of chains L–Q3, plus the handoff checks | `intermediates/archive_s12_20260925/` | 2,216 files, 8.62 GB. MANIFEST.json (sha256 per file; two runs, the second the handoff top-up `20260926T093346_…_b2b58a`); CATALOGUE.json (all 163 folders described, catalogue v2); PROVENANCE.json of the first run |
| **run records** | `registry/RUN_LEDGER.jsonl`, `registry/run_logs/`, `logs/chain_*_20260926.log` | append-only |
| **the registry** | `registry/GENERATION_REGISTRY_20260926_v2.{json,md}`, `CODE_INDEX_20260926_v2`, `FILE_INVENTORY_20260926_v2`, `GAPS_20260926_v2` | tracked run `20260926T093449_…_04c696`: 15,307 files, 205.03 GiB, 956 generations (A 348 / B 158 / C 341 / D 103); 2,490 code files; the candidates grade A |
| **decisions and reasoning** | the audit (F15–F39, the handoff checks, D1–D27); the dossier §13; the queue's batch 14; the rulings R92–R99; this file; `AGENTS.md` S12-9; `CEAROI_CURRENT_STATE_MANIFEST.md` (the CURRENT box) | — |
| **memory** | `~/.claude/projects/.../memory/`: `host-tooling-pitfalls`, `lem-texture-roughness`, `cearoi-model-method` | updated at the handoff |

**Known gaps (declared, not hidden):**
- **The scratch window tests are EVIDENCE, not generations.** They were run untracked, in the scratchpad; their outputs
  are archived with sha256 and a catalogue entry, and their scripts are in `_s12_patchers/scratch_*`.
- **The archive's second run (the handoff top-up) has no PROVENANCE.json of its own.** The runner writes provenance
  only for new top-level entries. The run is in the RUN_LEDGER and the archive MANIFEST's `runs` list.
- **The routing QA uses an unseeded numpy RNG**, listed in the registry's GAPS file.
- **Erratum E004:** four chain logs carry misattributed provenance sidecars.
- **Driver v15 exists but is not used.** Stage C v12 was rejected and never ran tracked.
- **The candidates' Stage D provenance names a `--work` path in the old scratchpad.** The same files are in the archive
  (§7.2).

---

## 9. The author's words in this line (verbatim, for the record)

- "build full sheet, include plains uplifts, cliffs, carving, and all"
- "adq-99 fix artifacts / adq-100 keep filled until climate pace and glaciation / adq-101 confirm"
- "make sure to preserve fixes, all code and scripts used to generate the topography and eroision, and strive for
  maximum detail and realism while preserving the heights sharp reliefs implied by illiriac strengthening of rock" and
  "and preserve data and intermediates and an audit trail of decisions, fixes, successes, and issues"
- **The fjords.**
  - "for the fjord family look at the three images labeled scandinavia in … Review\3rd party Reference
    images\topography and bathymetry. give fjord marke coasts that level of texture and detail." and "the rest is
    looking good".
  - R94: "raise heights across fjords to an average of 2000m with heights of 2500m in the center, tapering to 1500m
    with heights of 2000m a third of the way into the east and west of the fjords, then down to an average of 700m with
    heights of 1000m at the east and west side. then carve the fjords and rough geography into that uplift."
  - "follow a similar pattern to other fjord indicated coasts and areas, a higher uplifted center, sloping away to the
    east and west (or north and south as the coast indicates) and then carving the relevant relief and detail into
    that."
  - "this includes kethara, parts of sironia, kal torith, and maris, and the south of ulthwain/arisca"
- **R95, the lone clusters:** "use a similar techinque to create the right level of organic flowing detail between
  clusters of lone mountains, either between them, or with the near range. uplift a plain and then carve dramatic
  features in it (but less then the true mountains or fjords) with the lone mountains being the outlying high points"
- **R96, cliffs:** "with islands up the cliff factor on coasts to 20%, for karis guran and kethara, give them 10%
  cliffs" and "for kal ushar, give it 15%"
- **R97, super rivers:** "create at least 1 super river on ela tarëm, 2 on karas guran, and 1 on LP"
- **R98, variety:** "for islands make sure to add variety in height and terrain even where mountains dont exist, only a
  few islands should be 'flat' and even they should have detail. same with plains"
- **R99, canyons:** "carve two random canyon systems, one medium, one large in the northern plains of ela tarëm,"
- **The review instruction:** "after producing the plates and data, review and take a critical eye comparing to the
  varied examples I've provided, make sure you have generated something adhering to the instructions and descriptions
  given, while acheiving a similar level of detail, natural flow, organic terrain, and beauty as the references.
  something to be proud of from the base images." Then: "good luck".
- The 14-point fidelity specification, verbatim, is in the audit §0.
- **This handoff:** "write a handoff for all of this to be continued in a fresh session, document all findings and
  ensure the audit trail has preserved all necessary scripts, data, and information from this session."
