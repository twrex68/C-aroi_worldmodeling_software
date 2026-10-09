# Cëaroi — handoff to S10: repair queue, debt register and project map

**Written 2026-09-22 (end of S9). Supersedes `CEAROI_S9_HANDOFF_2026-09-21.md`
and `CEAROI_S9_HANDOFF_SYNTHESIS_2026-09-22.md`** (the latter is folded in
here). Rulings this session: **R43 → R51**.

For whoever picks this up: **read §1 (where to look) before §2 (what to
do).** Half the wasted effort in S9 came from building things that already
existed.

---

## §1 — WHERE TO LOOK

### 1.1 Governing prompts and rules — read first

| what | path |
|---|---|
| **Physical-model master prompt** | **`prompts/CEAROI_MASTER_PROMPT_physical.md`** |
| — §2 | ASK don't decide; the empirical-sweep clause |
| — §2b / §2c | habitability read-out at every step; drift-flag handling |
| — **§3a** | **search for prior work before building — and before answering** (R46) |
| — **§3b** | **the new map invalidates old numbers — audit and ask at every completion** (R47) |
| — **§3c** | **check the source list before asserting physics** (R48) |
| — §4 / §5 | canon precedence; never invent a figure |
| — §6 / §7 | layer order; map deliverables, seasonality, render discipline |
| Sibling prompts (setting/TTRPG/novel) | `prompts/` — respect track boundaries |
| Project instructions | `AGENTS.md` (integrator-only, R14-5) |
| Per-layer method L0–L9 | `guidelines/` |

### 1.2 Canon — what is authoritative

| what | path | state after S9 |
|---|---|---|
| Planet & system | `canon_final/01_planet_and_system_{REFRESHER,NARRATIVE}.md` | **current — locked to R51** (620 Ed, 24°, 1.526 AU) |
| Geology & tectonics | `canon_final/02_geology_and_tectonics_*.md` | **mixed** — relief/areas re-derived (R43/R44); hypsometry pending |
| Oceans, winds, currents, climate | `canon_final/03_oceans_winds_currents_*.md` | ⚠ **almost entirely INVALID** — map-derived, pre-redraw |
| Illirium, biology, peoples | `canon_final/04–06` | 05 tropic width updated (R51); rest untouched |
| Index / review | `canon_final/00_INDEX_AND_REVIEW.md` | year + obliquity updated (R51) |
| Planetary constants of record | `reference/CEAROI_PLANETARY_REFERENCE.md` | **see debt D12 — not yet updated to R51** |
| **Which canon figures still hold** | **`CEAROI_CANON_VALIDITY_AUDIT_2026-09-22.md`** | read this before quoting any climate number |

### 1.3 Audits — external and internal

| what | path |
|---|---|
| **Codex audit folder** | **`ChatGPT/`** — proposals and audits live here (R14 boundary: Codex audits, integrator rules) |
| **The live audit** | **`ChatGPT/CEAROI_S9_L3_L9_READINESS_AUDIT_2026-09-22.md`** — 15 findings, 11 P1 |
| its evidence | `ChatGPT/physical_model/outputs/s9_audit_20260922_01/` |
| prior audits | `ChatGPT/CEAROI_S7_READINESS_AUDIT_2026-09-20.md`, `CEAROI_DISTRICT_TRANSITION_READINESS_AUDIT_2026-09-20.md`, `CEAROI_S5_AUDIT_2026-09-19.md` |
| the marine annex | `ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md` (stages A–G, gates 1–10) |
| feature/district catalogue | `ChatGPT/CEAROI_FEATURE_AND_DISTRICT_REFERENCE_CATALOGUE_2026-09-20.md` |

### 1.4 S9's own audit trail — what was decided and why

| doc | covers |
|---|---|
| `CEAROI_S9_SESSION_RECORD_2026-09-22.md` | work, lessons, **and an 11-row mistakes table** |
| `CEAROI_STAGE_A_RECONCILIATION_2026-09-21.md` | the nine tectonic conflicts, all closed |
| `CEAROI_PRIOR_WORK_SURVEY_2026-09-22.md` | the legacy `modeling/cearoi_model/` chain, and what of it travels |
| `CEAROI_CANON_VALIDITY_AUDIT_2026-09-22.md` | canon sorted by provenance |
| `CEAROI_SCIENCE_ASSUMPTIONS_AUDIT_2026-09-22.md` | scalings checked against literature; **the ADQ-39 super-Earth finding** |
| `CEAROI_ORBIT_CALENDAR_FINDINGS_2026-09-22.md` | orbit/moon/calendar derivation; world-resolution options |
| **`CEAROI_SOURCE_LIST.md`** | **standing science source list (§3c points here)** |
| `AUTHOR_DECISION_QUEUE.md` | every open author question, ADQ-1…39 |
| `AUTHOR_GAZETTEER_TABLES.md` | island naming fill-in tables |
| `CEAROI_EXCEPTION_LEDGER.md` | exceptional-geography exceptions (R32-3) |
| **Rulings R43–R51** | `AUTHOR_RULINGS_2026-09-2{1,2}_R4*.md`, `..._R5*.md` |

**Ruling quick index:** R43 stage-A answers · R44 arcs/areas/Polnaria ·
R45 trench siting, Farhold track, Titha · R46 §3a prior-work rule ·
R47 §3b invalidation rule · R48 §3c source list + super-Earth finding ·
R49 Codex audit verified and partly incorporated · R50 orbit/calendar
findings · **R51 canon locked to 620 Ed / 24°**.

### 1.5 Code

| what | path |
|---|---|
| **Current build scripts** | **`v3_new_world/modeling/scripts/`** |
| shared libraries | `cearoi_metric_v1.py` (radius, frames, distances), `cearoi_render_v1.py` (hypso tint, hillshade, depth ramp), `cearoi_noise_v1.py`, `cearoi_seeds_v1.py`, `cearoi_native_geom_v1.py`, `cearoi_districts_loader_v1.py` |
| S9 products | `c1_bathymetry_stageb_v5.py`, `c1_bathymetry_gates_v2.py`, `c1_l5_winds_v2.py`, `c1_l4_ocean_repointed_v2.py`, `c1_orbit_calendar_derivation_v1.py`, `c1_land_attribution_v1.py`, `c1_stage_a_measurements_v3.py`, `c1_farhold_track_v3.py`, `c1_gazetteer_round2_ingest_v1.py`, `c1_island_idplates_v2.py` |
| **Legacy solved chain (v13–v26)** | **`modeling/cearoi_model/scripts/`** — L4 ocean/thermocline/advect, SST overturning, EBM 1-D and 2-D, L5 winds, L6 precip, L7 Köppen, L8 hydrology, L9 storms |
| its defect register | **`modeling/cearoi_model/VERSION_LOG.md`** — read before re-running anything |
| its reports | `modeling/cearoi_model/reports/` |
| Codex-side code | `ChatGPT/physical_model/` |

### 1.6 Data

| what | path |
|---|---|
| **Working data root** | **`v3_new_world/modeling/intermediates/rf1/`** |
| selected heights | LP `heights_v15_20260921_v1/` · ET `heights_v14_20260921_v2/` · nine `heights_v14_20260920_v1/` |
| stitched world | `world_stitch_20260921_v1/` (481×1024) |
| **bathymetry** | `bathymetry_20260921_v5/` + `gates_v2.json` |
| winds | `l5_winds_20260922_v2/` |
| ocean (quick-look) | `l4_currents_20260921_v1/` |
| L2 registry | `l2_marine_registry_v2.json` |
| gazetteer | `island_gazetteer_authored_v3.json`, `island_ledger_20260920_v1.json` |
| partitions / districts / contracts | `partition_20260920_v{3,4}/`, `districts_20260920_v{7,8,9,10}/`, `boundary_contracts_20260920_v4.json` |
| freeze | `detail_stage_freeze_20260921_v7.json` (200 files, verified clean) |
| derivations | `v3_new_world/modeling/derivations/` — **numbered 1–27; S9 owes 28+** |
| legacy data | `modeling/cearoi_model/data/` (g9_* = pre-redraw geography) |
| source art | `Review/Cearoi reference images/` — incl. `Cëaroi New World Map flat no grid.png` (8192×3848, the R16 registration frame) |

### 1.7 Artifacts and review

| what | path |
|---|---|
| **Published plates** | **`Review/overlays and ai output/`** |
| S9 plates | `bathymetry_v5_plate*.png`, `l4_l5_currents_plate_v1.png`, `stage_a_locator_plate_v4.png`, `world_islands_confirm_plate_v1.png`, `islands_id_*_v2.png` (28) |
| review conventions | R16-6 |
| backups | `backups/` |

### 1.8 Reference material (check before fetching anything)

`references/worldbuildingpasta-reference.md` ·
`references/rollforfantasy-worldbuilding-reference.md` ·
`reference/external/artifexian-worldbuilding-reference.md` ·
`reference/external/madelinejames-worldbuilding-guide.md` ·
`reference/CEAROI_WORLD_REFERENCE.md` · `reference/data-archive/v12/`

---

## §2 — WHAT TO DO: repair queue and debt register

**Nothing runs before the author releases the R47 hold on the ocean solve.**
IDs are stable: **F##** = Codex audit finding, **D##** = integrator debt.

### Tier 1 — correctness. Blocks any climate interpretation.

| id | work | source |
|---|---|---|
| **F03 + F10 → bed v6** | Two changes in ONE generation. **(a)** the trench operator's far field: `maximum(depth, 4250 + add)` approaches 4,250 m instead of the pre-existing bed, so a 100 m shelf 600 km from an axis becomes **4,250.000629 m** — reproduced. Use an explicit influence radius and return continuously to the local bed; verify far-field identity *before* re-tuning the mean. **(b)** move the −11,500 m deep from Kethara west to the **Karas Guran west margin, −12° to −35°** (R47-4/R50-2). Keep B7 Boreal spared. Re-run `c1_bathymetry_gates_v2.py`. | audit F03/F10 |
| **F01-verify** | Island-rule **fixture suite**: rectangular island, uniform and latitude-varying stress, contour orientation, periodic seam. Compare assembled operators on synthetic geometry. The v2 wet-ring repair is reasoned, **not yet proven**. | audit F01 |
| **F02** | Make passage contracts **first-class solver inputs** — edge widths, sill depths, water-body IDs, exchange. v2 *loads* Minith but the operator does not *apply* it. Test at every consuming resolution. | audit F02 |
| **F08** | One versioned input graph with schemas, units, coordinates, phase times, water-body IDs, producer hashes. **Reject stale inputs rather than falling back** — `l4_thermocline_v20` defaults to `l4_ocean_v13.npz`. | audit F08 |
| **D01** | Point the L4 port at **winds v2** (`l5_winds_20260922_v2/`), not v1. v1 was built at 21° obliquity. | R51-3 |

### Tier 2 — before any climate number is quoted

| id | work | source |
|---|---|---|
| **F07** | **Strip the old-map calibration from the legacy chain.** `ebm_v20.py:90` fits albedo and A to **0.31506 / 14.20 °C**; `l6_precip_v23.py:280` does `alpha = 980.6/land_mean; P_ann *= alpha` — the whole precipitation field is rescaled to old canon **every run**. Re-pointing without removing these would reproduce old canon on the new map *and look like a result*. Remove, or disclose as scenario constraints; report pre/post values either way. | audit F07, verified |
| **F09 / D02** | **2-D seasonal winds.** Port `l5_winds_v20`'s spatial construction; integrate stress over phases (mean of \|u\|u, not stress at mean wind). Note the legacy 2-D field is **annual-only** — it gives structure, not seasonal reversal. | audit F09 |
| **F10b / D03** | **Physics mask adapter.** The resampled mask is **31.52% land** against the accepted **28.9%**. Thermal capacity and evaporation see the former. Build fraction-aware; **do not erode coastlines to hit a percentage.** Lakes also have no freshwater identity in the world NPZ, which L6/L8 need. | audit F10 |
| **D04** | **Polar adapter.** The full-land south cap at 500 m is ~32,674 km² larger than the polar report's own off-grid land estimate and discards the real polar elevation/coast pattern. Use approved native Polnaria. | audit F10 |
| **D05** | **Re-derive midnight-sun (67.9°) and polar-night (70.1°) band starts at 24°.** Flagged in canon, not rescaled. | R51-1 |
| **F11 / D06** | **Calendar basis.** Model on 16 phases (38.75 Ed each); **classify Köppen on twenty 30-Ed windows + a weighted 20-Ed remainder**. Store actual phase times and duration weights. Report **BW separately from all B** — the 0.5–3% goal is true desert, not steppe. | audit F11, R51-2 |

### Tier 3 — layer completion

| id | work | source |
|---|---|---|
| **F12** | **L8 runoff is mathematically wrong.** `clip(1 − φ/(1+φ)^1.2, 0, 0.7)` *rises* in the dry limit (0.437 → 0.607 → 0.700 at φ = 10/100/1000). Correct Fu: `Q/P = (1+φ^ω)^(1/ω) − φ`. Also: blanket depression filling would erase protected closed basins; the 0.8 loss factor is unexplained. | audit F12 |
| **F13** | **L9 storms + comfort diagnostics** — absent. Build as a labelled hazard climatology; keep supported seasonal propensity distinct from unmodelled event frequency. | audit F13 |
| **F14 / D07** | **Delivery pipeline.** Build the **tiled pyramid at 259.4 px/deg** (93,368 × 43,766 equivalent, ~707 m/px) + the **32,768 × 15,360 (~2 km/px) intermediate** for flat overlays and the globe (R51-5). Native sheets stay the detail source; **physics stays coarse and is downscaled**. No `downscale.py` / `query_location_v3.py` / globe app exists; the old renderer re-carves terrain and cannot be revived as-is. | audit F14, R51-5 |
| **D08** | **Ridge geometry (B4/B8/B9).** Sited as the Jenti–Sironia candidate (R47-3) but **not built**. Sequence: **(a)** friction sensitivity first, **(c)** thermal chain as the final decision path, **(b)** depth-aware f/H steering only if a or c shows it is load-bearing (R51-4). | R47-3, R51-4 |
| **D09** | **Marine stages C–G** (connected relief, events/burial, materials, reconciliation, delivery) — stage B only is built. | R30 annex |
| **D10** | **Titha regional build** (R45-5): 500 m plateau, single broad shield, cliffed south tip, jungle plains N/W, black sand, NW fringing reef. **Needs a regional tier (0.5–2 km)** — it is ~15 world cells across. | R45-5 |
| **D11** | **Derivations 28+** — S9's bathymetry, winds and ocean work has none. | master prompt §3 |
| **D12** | **`reference/CEAROI_PLANETARY_REFERENCE.md` not updated to R51.** It still carries the pre-R51 year/obliquity and calls the mass–radius block "internally consistent three ways" — see ADQ-39. | R51-1, R48-4 |
| **D13** | Longitude seam in the bathymetry noise (mean jump 358 m) — the known OP-NOISE wrap debt. | bed v5 gates |
| **D14** | **Gazetteer rounds 3+** — 416 islands still unnamed; 28 plates are out. | R43-6 |

### Open author questions — `AUTHOR_DECISION_QUEUE.md`

**ADQ-31** W-ISL-03/04 one island or two · **ADQ-32** does ARC-02 take the
name Sana Ger · **ADQ-33** the §2c arid-drift flag (decide at the L6/L7
gate) · **ADQ-38** accept the canon validity audit's three proposals ·
**ADQ-39** the super-Earth mass/radius/composition trilemma · **gate 10**
bathymetry appearance sign-off · **ADQ-26** PASS-NORTH (deferred to the
sea/climate runs).

---

## §3 — Recommended S10 order

1. **Bed v6** (F03 + F10 together), re-gate.
2. **Island fixture suite** (F01-verify), then release the hold and run the
   repaired port on winds v2 — this is the **(a) friction sensitivity** step.
3. **Strip F07 calibration**, build the input graph (F08), port the thermal
   chain — the **(c) decision path**.
4. **Matched ridge experiment** (no-ridge vs coarse candidate), same forcing
   and stopping rule; decide D08.
5. **L6/L7 on the new calendar basis** → resolves ADQ-33.
6. **L8/L9**, then the delivery pyramid.

**Do not change multiple levers at once and attribute the outcome to one of
them.** That is the audit's warning and it is a good one.

---

## §4 — Standing reflexes

1. **Search before building** (§3a). S9 rebuilt L4/L5 while a solved chain
   sat in the repo.
2. **Verify an audit at source before adopting it** — and equally, before
   dismissing it. Every Codex P1 claim checked this session reproduced.
3. **Provenance decides authority** (§3b), not plausibility.
4. **Check the source list before asserting physics** (§3c). Earth
   intuitions do not transfer to a super-Earth with a 28-hour day; a
   deviation is a finding only when the *scaling* breaks.
5. **A numerical pass is not an appearance pass.** Gates now report
   pass/deferred/not_applicable/pending for exactly this reason.
6. **Let the artifact's own output check the claim about it.** Three S9
   errors were caught by a printout contradicting the sentence just written.
7. **Preserve superseded generations and the defect that retired them.**
8. **Never fit a constant to canon silently** — present the range and wait.
