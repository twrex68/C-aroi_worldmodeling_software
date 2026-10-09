# Cëaroi S12 handoff: the direction package recorded, the bindings made, D27 repaired, the ET/LP rebuild run on driver v23 (2026-09-26 day, evening and night)

Written at the end of the 2026-09-26 day session, for continuing in a fresh session. Integrator-maintained (R14-5).
It supersedes `CEAROI_S12_HANDOFF_2026-09-26.md` (the night session) as the *current state*; that file still holds the
candidates' numbers (§3), the rerun instructions (§7) and the preservation inventory (§8), none of which changed.

**Status in one paragraph.**
- The author's direction package of 2026-09-26 (`ChatGPT/terrain_direction_20260926/INSTRUCTIONS.md`, pasted by the
  author) answered **ADQ-106 and ADQ-110…113**. It is recorded as **R100** (`AUTHOR_RULINGS_2026-09-26_R100.md`), in the
  queue, the manifest, `AGENTS.md` S12-10 and the audit §3. **ADQ-102…105 and 107…109 stay open. The candidates ET v4
  and LP v5 are review baselines, not signed off.**
- The two bindings the answers need are built and tracked: the **28-region rough-country locator ledger**
  (`rf1/rough_country_locator_20260926_v1`) and the **complete island inventory** (`rf1/island_inventory_20260926_v1`).
  Every binding in them is a candidate for the author's confirmation; three regions are flagged as unresolvable from
  the wording alone (ET-1, LP-3, LP-4).
- **D27 is repaired at source**: driver `l3_mountain_lem_v18` (`--plateau-hill-ceiling --plateau-hill-base-fit`; both
  off = v14 bit-for-bit; v16 and v17 are the recorded steps), proven on the largest ET patch (§2.4, §4). **The
  full-sheet refit is wide compute and waits for the author's go (§5, ADQ-116).**
- No generation was overwritten.

**Addendum (2026-09-26, 13:20 onward): batch 15 is ANSWERED — `AUTHOR_RULINGS_2026-09-26_R101.md`.** The author bound
every region in `range rough side descriptions.ods` (transcribed verbatim in R101; four regions added: LP-7, LP-8,
PO-1, ET-3; sub-regions on Sironia, Kal Ushar and Ela Tarëm; ET-1's western flank confirmed), confirmed the island
conventions, named the "mid mountain islands" (the LP-R07/R08/R09/R12 islands: rougher and higher than the average),
and gave the D27 refit a **GO**. Consequences in this file: §3's questions are closed; §5's pre-flight was executed as
chains `c1_s12_chain_p3_v1.sh` (ET v5) and `c1_s12_chain_q4_v1.sh` (LP v6) from copies of the archived tiles (driver
v18, both flags); the author also permitted Opus/Sonnet fan-out (R101-5), and three subagents were set on the next
work (driver v19: pass saddles + the all-lone prominence gate; the bindings producer + inventory v2 with the island
overrides; Stage C v16 region-aware provinces with an ET join proof). **§10 below records their outcomes and the
refit's results as they arrived.** **End of session (16:55):** batches 16 and 17 answered (R102, all (a)); the refit done (ET v5, LP v6
the current candidates; D27 closed); Stage C **v17** with the all-sheet regions and the regional envelope has produced
the tracked fields `uplift_field_20260926_v5_ela_tarem` / `_v5_lp` (proven bit-identical to the agent's windows'
fields); driver **v20** (pass saddles with the rim, the all-lone gate, the masked flatness test, centred cones) is
null-proven and window-proven on both sheets; **the ET/LP rebuild on those inputs is pre-flighted (§5a) and waits for
the author's go;** batches 18 (the bindings' readings) and 19 (the pass rim) are open; nothing is running; no
generation was overwritten; the scratchpad is archived and the registry refreshed (v6, 984 generations).

**Evening and night (2026-09-26 17:00 – 2026-09-27 00:30) — READ §10.3 FIRST.** R103 gave the rebuild go (batches
18–19 all (a)). The first rebuild run, chain P4 (ET v6, driver v20), is the RECORD of the regions field's first Stage
D: three lone gates red (the v20 cones) and the new defect **D28** (half the region hills pinned on the peak envelope;
audit F43). Chain Q5 was held five minutes before launch, its field pointer corrected to the v6 LP field. Three driver
versions followed, each window-proven with a bit-exact null path: **v21** (D28: the run uplift scaled to each region's
headroom; the group fit meeting the mean AND the top-1% level; F44), **v22** (the cone repairs; F45), **v23** (a
plateau lone lowered to its target fitted multiplicatively; F46). The rerun on v23: **chain P5 → ET v7, ALL NINE
GATES GREEN (F47); chain Q5 → LP v7, eight of nine (F48; pass complex 14 of 22 has no provable route under the frozen
proof — ADQ-132, a v24 shaping fix under test by a subagent). THE CANDIDATES ARE NOW ET v7
(`rf1/drainage_integrity_20260926_v7_ela_tarem`) and LP v7 (`rf1/drainage_integrity_20260926_v7_lp`)**, plates
`S12_sheet_build_v6/`; D24, D27 and D28 closed on both. New questions: **batch 20, ADQ-129…132**. Archive top-ups 4–5
(4,637 files, 13.83 GB; catalogues day4/day5); registry **`GENERATION_REGISTRY_20260927_v1`**; the patcher manifest
refreshed (164 files). The candidates ET v5 / LP v6 and the ET v6 record are superseded, kept.

---

## 1. Read first, in this order

1. **This file.**
2. `AGENTS.md` S12-10 (this session) and S12-9 (the night session: the candidates and their numbers).
3. `prompts/CEAROI_MASTER_PROMPT_physical.md` (ask, don't decide; tracked runs; never overwrite; null paths; plates
   before building; preserve everything; the pre-flight before wide compute).
4. **`AUTHOR_RULINGS_2026-09-26_R100.md`** — the direction package as recorded: R100-1 (ADQ-106), R100-2 (ADQ-110 and
   the 28-region schedule), R100-3 (ADQ-111, the island contract), R100-4 (ADQ-112), R100-5 (ADQ-113), R100-6 (what
   stays open), R100-7 (the expanded fidelity rules and the order of work).
5. The direction itself and its evidence: `ChatGPT/terrain_direction_20260926/INSTRUCTIONS.md`, `EVIDENCE.md`,
   `REFERENCE_INDEX.md`, `reference_notes_v1.json`, `plate_views_v1/`, `reference_review_v1/`.
6. **The locator ledger:** `rf1/rough_country_locator_20260926_v1/LEDGER.md` and the plates
   `Review/overlays and ai output/S12_rough_country/<slug>_rough_country_plate.png` (eleven sheets).
7. **The island inventory:** `rf1/island_inventory_20260926_v1/INVENTORY.md` and the plates
   `Review/overlays and ai output/S12_island_inventory/<slug>_island_inventory_plate.png`.
8. `AUTHOR_DECISION_QUEUE.md` batch 14 (five rows now RESOLVED — R100; seven open).
9. `CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md` §3 (R100 row), §4 (**F40**, the D27 repair), §6 (D27 status).
10. The night handoff `CEAROI_S12_HANDOFF_2026-09-26.md` §3 (the candidates' numbers), §7 (how to run, resuming the
    archived tiles), §8 (preservation).
11. Memory: `cearoi-model-method` (new item: bind place-words from range edges, show candidates), `host-tooling-pitfalls`.

---

## 2. What this session did (exact names)

### 2.1 The record

| file | change |
|---|---|
| `AUTHOR_RULINGS_2026-09-26_R100.md` | new: the author's five answers in substance, the 28-region schedule (locations = the author's; feature mixes = proposals), the island contract, the expanded rules §7–§11 adopted, what stays open |
| `AUTHOR_DECISION_QUEUE.md` | batch 14: ADQ-106, 110, 111, 112, 113 marked RESOLVED — R100 with the substance; a note that 102…105 and 107…109 stay open and the candidates are baselines |
| `CEAROI_CURRENT_STATE_MANIFEST.md` | the CURRENT box: authority through R100; the terrain row (the new bindings, driver v16, the candidates as baselines); the `next` row = R100-7's order |
| `AGENTS.md` | S12-10 (this session) above S12-9 |
| `CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md` | §3 R100 row; §4 F40; §6 D27 status |
| memory `cearoi-model-method.md` | the locator lesson |

### 2.2 The rough-country locator (R100-2), `rf1/rough_country_locator_20260926_v1`

Producer **`c1_rough_country_locator_v1.py`** (tracked; authority R100-2). Method, all of it a proposal recorded in
`ledger.json.method`:
- rough country = the drawn hill (class 6) and lone (class 5) stamps of the current partition (R3);
- a **province** joins stamps across gaps of up to **50 km** (a morphological closing) and adds a **20 km fringe**
  (the transition zone); provinces under 300 km² of stamps are dropped; the morphology runs at 1/2 resolution with
  max-pooled masks, the areas are summed at full resolution with physical cell areas;
- **size classes (proposal): small < 60,000 km², medium < 250,000 km², large above;**
- each province carries: province and stamp areas (hill / lone), the number of lone stamps and their highest record
  summit, centroid (native and lat/lon), bbox and extent, sea distance (centroid and minimum), the ranges it touches
  (within 10 km), **the distance to every range's nearest edge and the side of that range it lies on** (sheet frame:
  image up = north as drawn; no sheet is registered with a reflection), and the district instances it overlaps;
- each of the 28 regions has a locator rule (range anchors measured from the range's nearest edge; district-instance
  anchors by overlap; keyword anchors — the sheet centre, the south tip, the west coast, the north-west lake, the
  Riftlands, the Carrand, the registered isthmus, the island bodies) and lists up to five candidates ranked by
  province area (a size-class mismatch demotes).

**The provinces per sheet (the tracked run):** Alturëasia 106 (4.96 M km²), Arisca-Ulthwain 130 (5.75 M), Ela Tarëm
121 (4.10 M), Kal Torith 49 (0.82 M), Kal Ushar 87 (2.32 M), Karas Guran 174 (3.94 M), Kethara 277 (3.43 M), LP 524
(9.97 M), Maris 4 (0.92 M), Sironia 10 (0.96 M), Polnaria 59 (2.81 M; no proposal region — the general rules apply).

**The primary candidates (all "candidate — awaiting the author's confirmation"):**

| region | primary candidate | province km² | class | lones | how it was found | other candidates |
|---|---|---|---|---|---|---|
| ALT-1 | ALT-RC17 | 70,762 | medium | 1 | 287 km west of AL-R05's edge | RC71, RC72, RC89 |
| ALT-2 | ALT-RC01 | 888,843 | large | 18 | the largest central province | RC02, RC03, RC07 |
| ALT-3 | ALT-RC04 | 209,275 | medium | 8 | 297 km NW of AL-R07's edge (the wording says "small": RC28/RC30 are the small ones) | RC08, RC28, RC30 |
| ALT-4 | ALT-RC26 | 49,355 | small | 0 | 242 km south of AL-R01's edge | RC29, RC37, RC44 |
| UA-1 | UA-RC01 | 2,348,714 | large | 35 | overlaps the D08 hinterland ARISCA_ULTHWAIN-E003 (the Y's interior) | RC13, RC29, RC50 |
| UA-2 | UA-RC03 | 373,783 | large | 6 | 204 km SE of AU-R02's edge | RC05, RC07, RC27 |
| UA-3 | UA-RC02 | 606,819 | large | 4 | 196 km from AU-R03's edge | RC04, RC08, RC15 |
| UA-4 | UA-RC32 | 22,911 | small | 0 | 325 km from lake 4 in the NW peninsula | RC38, RC41, RC56 |
| **ET-1** | ET-RC03 | 243,951 | medium | 3 | **on the WESTERN flank** of ET-R06 (339 km); see the flag below | RC04, RC07, RC08 |
| ET-2 | ET-RC05 | 190,548 | medium | 5 | 523 km north of the south tip | RC77, RC86, RC91 |
| KT-1 | KT-RC01 | 122,368 | medium | 2 | 273 km from KT-R02, within 300 km of the shore | RC02, RC03, RC04 |
| KU-1 | KU-RC05 | 83,865 | medium | 1 | central; the heart is a mosaic of many small provinces (RC01 150k, RC03 102k west) | RC07, RC08, RC14 |
| KG-1 | KG-RC02 | 198,289 | medium | 2 | south of KG-R01's edge (551 km), within 600 km of KG-R02/R03 | RC17, RC22, RC58 |
| KG-2 | KG-RC06 | 92,188 | medium | 1 | 240 km west of KG-R02's edge | RC09, RC10, RC12 |
| KG-3 | KG-RC03 | 129,234 | medium | 3 | SW of KG-R03's edge (598 km), within 600 km of KG-R04/R08 | RC16, RC54, RC68 |
| KE-1 | KE-RC01 | 79,145 | medium | 1 | lone-led, within 250 km of the west coast | RC03, RC08, RC09 |
| KE-2 | KE-RC01 | 79,145 | medium | 1 | 502 km east of KE-R04's edge (also the KE-1 primary: the author splits them) | RC06, RC08, RC12 |
| LP-1 | LP-RC01 | 430,761 | large | 11 | 483 km north of LP-R02's edge (the range ringing the Riftlands) | RC04, RC15, RC21 |
| LP-2 | LP-RC02 | 426,622 | large | 7 | 545 km east of LP-R02's edge (R04's east side gives RC04/RC07/RC17) | RC04, RC07, RC17 |
| **LP-3** | LP-RC105 | 21,362 | small | 0 | within 900 km of the Carrand; see the flag below | RC106, RC113, RC165 |
| **LP-4** | LP-RC11 | 173,691 | medium | 4 | 3,488 km from the registered neck, beside LP-R11; see the flag below | RC13 (134,520), RC32, RC61, RC70 |
| LP-5 | LP-RC22 | 88,983 | medium | 2 | 268 km west of LP-R01's edge, north of its centre | RC68, RC94, RC99 |
| LP-6 | LP-RC10 | 177,888 | medium | 4 | 229 km west of LP-R01's edge, south of its centre | RC20, RC36, RC58 |
| MA-1 | MA-RC01 | 654,217 | large | 63 | inside MA-R01's arc, overlapping the D08 plateaus MARIS-E008/E009 | RC04 |
| MA-2 | MA-RC02 | 181,536 | medium | 14 | 185 km from MA-R02, within 300 km of the shore | RC03, RC04 |
| SI-1 | SI-RC02 | 156,250 | medium | 4 | 281 km north of SI-R01's edge | RC03, RC06, RC07 |
| SI-2 | SI-RC01 | 338,308 | large | 8 | on Pantal Island (SIRONIA-ISL-001, 1,347,515 km²) | RC09, RC10 |
| SI-3 | SI-RC05 | 78,743 | medium | 6 | on Enidar Island (SIRONIA-ISL-002, 147,119 km²) | — |

**Three regions the wording does not settle (the ledger shows the possibilities; the author decides):**
- **ET-1 "the eastern side of the western ranges":** on the registered sheet (reflect False, rotation 0) every Ela
  Tarëm range lies along the continent's EASTERN flank and the drawn rough country lies WEST of the ranges; east of
  them only coastal slivers exist. The candidates are on the western flank. The author confirms the flank or names
  the range.
- **LP-3 "between the two central ranges on either side of Carrand":** the Carrand Sea (lake 1) is flanked by LP-R01
  and LP-R03 to the west, LP-R02 to the east and LP-R04 to the south, all 1,400–2,500 km from its centre. The
  candidates are every province within 900 km of the Carrand, small ones. The author names the two ranges.
- **LP-4 "the isthmus":** the registered neck (`modeling/COAST_AUDIT_2026-09-14.md`: about 102 mi wide at −8.9° N /
  39.0° E) falls at the far southern tip of the LP sheet, where the drawn land is still about 1,350 km wide; the neck
  itself is below the sheet's drawn coast or on the world map. The ledger lists the provinces of the whole southern
  tongue up to LP-R09 and LP-R11 with their distances from the neck. The author confirms which ground it means.

**What the ledger does not yet carry** (the direction §11 asks for it per region; it follows the confirmation): the
chosen feature systems, the transition design, the drainage destination.

### 2.3 The island inventory (R100-3), `rf1/island_inventory_20260926_v1`

Producer **`c1_island_inventory_v1.py`** (tracked; authority R100-3). Every separate land body on the eleven current
partitions (8-connected; `land = not water/lake/channel`), physical km², matched to gazetteer v3 by position (within
the island's radius + 60 km, the same rule Stage C uses), the authored exceptions flagged from the gazetteer's
`special_geology`.

| totals | |
|---|---|
| land bodies (besides the eleven mainlands) | **992** |
| by bin (km²: islet < 100; small < 2,000; medium < 20,000; large < 200,000; massive above) | islet 590 / small 90 / medium 151 / large 130 / **massive 25** |
| eligible for the plateau recipe (≥ 100 km², ≥ 12 cells, not an exception) | **386** |
| authored exceptions (Titha; Empire, Prince, Duke, Earl; Grand Fain, Sana Ger, Murtal, Nifay; Ersend; ARISCA_ULTHWAIN-ISL-007) | 11 (10 on sheets) |
| world-only islands (stage H) | 6 (Titha, Mon Alar, W-ISL-02/03/04/06) |
| the old 150,000 km² rule would have excluded | the 25 massive islands and part of the large bin — including Pantal (1,347,515 km²), Majoranas (1,231,134), Empire (820,200), Nurscanara (705,588) |
| unmatched to the gazetteer, ≥ 20,000 km² | LP bodies 119, 125, 129, 130 (24,000–67,000 km²): identity to confirm |

**The proposed classification (R100-3; every number a pilot design choice, displayed before calibration):**
- plateau class (the envelope maximum, never exceeded): massive/large **2,000 m** by default with a seeded minority in
  the 2,500 m (15%) and 3,000 m (10%) classes; medium 1,200 m; small 500 m; islets none. Realized: 109 / 22 / 14 of the
  145 large+massive in the 2,000 / 2,500 / 3,000 m classes (**the majority in the 2,000 m class: yes, 75%**);
- the plateau top drawn in [0.85, 1.0] × class; islands with drawn mountain stamps keep their summits above the plateau
  and the plateau under 0.6 × the stamp top (carried from R98, a proposal);
- plateau cover target drawn in [0.30, 0.60]; 1–3 blocks (busy 2–4);
- **feature category by count: busy 39 / medium 154 / low 193 of 386 (10.1 / 39.9 / 50.0%)**, stratified by bin with
  busy weights massive 0.30, large 0.20, medium 0.10, small 0.05 (largest-remainder rounding; a seeded draw with a
  mild size bias orders the islands inside a bin): busy = 4 massive, 19 large, 12 medium, 4 small; **busy area share
  21.7%**, medium 43.5%, low 34.9%;
- seeds: `cearoi_seeds_v1` keyed by the gazetteer id where matched, else by (sheet, centroid to 0.01°): stable across
  partition reruns unless an island moves;
- islets under 100 km² (590): UNDER-RESOLVED, delivery = Stage G shoreline feathering and rolling relief in Stage F, no
  plateau; the author may name any to raise.

### 2.4 D27 repaired at source: driver v18 (v16 and v17 are the recorded steps)

**Cause (audit D27):** the v12 "plateau HILLS" block lifts hill stamps that touch a transient upland onto the plateau
(start = plateau level + authored relief) but the ceiling lift after the raise covers only the upland mask, so those
hills kept the R19 cap of the record (record + 100 m) and the guard clamp held about half their cells flat on it. The
window tests then showed a second cause behind the first: the plateau hills are excluded from the ordinary hill
rescale (v12: a fit about their low record start would drop their flanks), so the relief the model grows on them during
the run (about 250 m on the test patches, twice the authored 128 m) is never fitted back; the clamp had hidden it.

**The D27 driver: `l3_mountain_lem_v18.py`** (patchers `_s12_patchers/make_mountain_lem_v16.py` and
`make_mountain_lem_v18.py`, from v14; v15 and v17 are not carried), two flags, both off = v14 bit-for-bit:
- **`--plateau-hill-ceiling`** (v16): the plateau hills' ceiling rises by the same amount as their start; at the upland
  fit it follows the plateau's fitted height change (`efs`); they take the class-6 soft knee; report
  `plateau_hill_ceiling_v16`;
- **`--plateau-hill-base-fit`** (v18): after the ordinary hill rescale, each plateau-hill component's grown relief is
  rescaled about a **per-cell base** (the plateau level of the raise, `bgp`, plus the plateau fit's change at the cell)
  so that its p99 relief above the base meets the stamp's authored relief (record p99 − record minimum), `HILL_CLIP`
  as for ordinary hills, cells below the base untouched — the R19 rule ("variance on the local mean") applied on the
  plateau; report `plateau_hill_base_fit_v18`.
- `l3_mountain_lem_v17.py` (`--plateau-hill-fit`: one base per component, the 5th percentile of its surface) was
  generated, window-tested and **rejected**: a component spanning the plateau and the plain took the plain as its base
  and was dragged below its lifted start on the plateau (`d27_window_zoom_v17on.png`, patch y7083 x3239). Never used
  by a tracked run.
The tile arithmetic and the tile signature are unchanged by v16–v18: the archived v13/v14 tiles resume.

**Evidence (scratch, untracked; `_s12_patchers/scratch_2026-09-26/d27_window_tests.sh`, `d27_window_measure.py`,
`d27_window_zoom.py`; outputs archived in `intermediates/archive_s12_20260925/d27_window_20260926/`; plates published
in `Review/overlays and ai output/S12_d27_window/`):** the largest ET v4 patch (audit D27: near y6947 x3142), window
6750/2950/400×400 on the ET v4 field, every run on the same tiles (the v14 tiles, resumed).

| measure (4,271 plateau-hill cells in 20 stamp components; the Stage D start stands 20 / 61 / 189 m above the record at p10 / p50 / p90) | v14 | v16 (ceiling) | v17 (one base per component) | **v18 (per-cell base fit)** |
|---|---|---|---|---|
| null path | — | v16 off == v14 **bit-exact** | v17 ceiling-only == v16 bit-exact | v18 ceiling-only == v16 **bit-exact** |
| the tiles | run (2 of 2) | resumed (0 of 2 run) | resumed | resumed |
| cells on the run's own cap (within 0.5 m; the driver's report) | **2,587 (60.6%)** | 2 (0.8% within 5 m) | — | **0 (0.0% within 5 m)** |
| final − record on the plateau hills, p50 / p90 | **100.0 / 100.0** m (the cap) | 116 / 212 m | 81 / 144 m | 50 / 147 m |
| 5-cell local relief, p10 / p50 / p90 (ordinary hills p50 72.7 m) | 9 / 58 / 108 m | 24 / 88 / 196 m | 11 / 61 / 120 m | 15 / 54 / 142 m |
| smooth cells (5-cell relief under 10 m) | **11.9%** | 3.4% (but knee domes: zoom) | 9.2% | **5.0%** |
| the run − v14 on the plateau hills, p10 / p50 / p90 | — | 0 / +16 / +112 m | −39 / −3 / +44 m | −58 / −33 / +47 m |
| the run − v14 anywhere else in the domain | — | 0.0 m | 0.0 m | **0.0 m** |
| ceiling lift p50 / p90 / max (v16 part) | — | 92 / 245 / 362 m | same | same |
| the fit scale (grown → authored relief) | — | — | 0.55 p50 | 0.51 p50 (grown 250 m → authored 128 m, 2 of 3 components ≥ 5 px) |
| Stage D gates | all green | all green | all green | all green |
| verdict | the defect | the clamp is gone; the knee compresses the unfitted growth into smooth domes (`d27_window_zoom_v16on.png`, patch y6949 x3147) | **rejected** (components spanning plateau and plain dragged below their start) | **the D27 driver** |

Plates (`S12_d27_window/`): `d27_window_6750_2950_v1{6,7,8}on.png` (the window pair at 1 km/px, the plateau hills
outlined) and `d27_window_zoom_v1{6,7,8}on.png` (the two largest patches at 0.25 km/px with the record / start /
ceiling / v14 / run row profiles). In v14 the profile runs along the ceiling over the patch; in v18 it carries the
carved relief of the authored size above the plateau, below the lifted cap.

---

## 3. What the author is asked (batch 15: confirmations, not new decisions)

None of these reopens the five R100 answers.

1. **The 28 bindings** (§2.2): confirm each primary candidate, or name another province on the plate. ET-1, LP-3 and
   LP-4 need a word (the flank; the two ranges; the isthmus ground). Also: KE-1 and KE-2 share a primary (KE-RC01) —
   which is which; KU-1's "heart" is a mosaic — which provinces it spans; ALT-3 says "small" but the nearest NW
   province is medium (RC04) — RC28/RC30 are the small ones.
2. **The island classes** (§2.3): the size bins, the plateau classes and their minority shares, the cover range, the
   10/40/50 stratification weights, the islets' delivery, and the four unmatched LP bodies' identities.
3. **The D27 refit (§5): a go.** It replaces the candidates under review with ET v5 and LP v6 (the same tiles; the
   plateau hills' ceiling and fit repaired, driver v18). It is a bug fix, not an art choice, but it is wide compute and
   the pre-flight rule applies.

---

## 4. D27 window evidence: what it shows and what it does not

- **The mechanism is confirmed.** On the window's plateau hills the v14 final surface sits at exactly record + 100 m
  for the median and the p90 cell (the cap), while their Stage D start already stood 61 m (p50) to 189 m (p90) above the
  record: the clamp, not the carve, set their height.
- **The isolated ceiling repair is not enough.** With the cap lifted (v16) the cells rise 116–212 m above the record,
  but the close-up shows smooth domes where the model's growth (about 250 m, twice the authored relief) exceeded the
  headroom and the class-6 knee compressed it: uncarved ground in a softer form. The plateau hills had never been
  fitted; the clamp had hidden it.
- **The per-cell base fit closes it (v18).** Rescaled about the plateau level under each cell to the stamp's authored
  relief, the hills end 50 m (p50) to 147 m (p90) above the record, with no cell on the cap, the smooth share down from
  11.9% to 5.0%, and their texture of the same order as ordinary hills (p50 54 m against 73 m). v17's single base per
  component was tried first and rejected (a component spanning plateau and plain was dragged below its start).
- **The change is confined.** Outside the plateau hills every run agrees with v14 to 0.0 m; each flag's null path is
  bit-exact; the tiles resume.
- **What the window does not prove:** the full-sheet numbers (ET 19,109 / LP 32,564 cells) and the downstream stages
  (E, F, integrity); those come from the refit (§5) and `hill_cap_check.py` on its outputs. Whether a 54 m median
  relief reads as hills at 1:1 is the author's judgement at the refit's review plates. The knee band is the v13 class-6
  band, not re-tuned.

---

## 5a. Pre-flight: the ET and LP REBUILD as complete candidates — **GO given (R103-6, 2026-09-26 17:0x)**

**Execution:** chain P4 (ET v6) launched at 17:0x on `uplift_field_20260926_v5_ela_tarem` (nothing in batches 18–19
touches ET). Chain Q5 (LP v7) runs on a NEW LP field `uplift_field_20260926_v6_lp` — Stage C v17 with the regions
file v2 (the R103-2 tilts; only LP-8 changes on LP) and the fjord regions v2 (the R94 tail over LP-3, R103-1) — built
and proven by Agent C (third task) while ET runs, then tracked (bindings v2, fjord regions v2, Stage C) after the ET
chain ends, then Q5. §10.3 records the outcomes.

- **Scope:** chain P4 (`c1_s12_chain_p4_v1.sh`, ET → `*_20260926_v6_ela_tarem`) and chain Q5 (`c1_s12_chain_q5_v1.sh`,
  LP → `*_20260926_v7_lp`), one after the other: Stage D **driver v20** with `--plateau-hill-ceiling
  --plateau-hill-base-fit --pass-saddles --lone-prominence` on the **tracked v5 fields** (`uplift_field_20260926_v5_*`:
  Stage C v17 with the bound rough-country regions and the 60 km regional envelope; KE-1 excluded), then Stage E v2,
  F v6, integrity v3, QA v2, plates v3 (`S12_sheet_build_v5/`), review sites and crops, the LP fjord review, the D27
  measure. **Fresh tiles: nothing resumes (the fields changed).**
- **What it carries that the current candidates do not:** R100-2/R102-1 (continuous rough-country uplands at the
  regional envelope: ET 1.6 M upland cells against 0.83 M, LP 5.7 M against 4.2 M), R100-4/R102-4…6 (every pass a
  proven saddle; the driver reports the route proof per pass), R100-5/R102-7 (every lone above its ring; the
  submerged ET lones and LP 148 raised), D27 (from v5/v6).
- **Cost (from the measured rates: about 15 min per million domain cells at 8 workers on ET, LP slower):** ET Stage D
  about 45–60 min (the domain grew), then 15 min of Stages E to the plates; LP Stage D about 2.5–3.5 h at 14 workers,
  then 40 min. **About 4–5 h in all**, sequential, on the host that crashes at random (three passes per chain; the
  tiles checkpoint).
- **Known before running:** the pass rims may read as one-cell walls on LP (ADQ-127); LP-3 will stay flat (ADQ-124);
  the tilts of batch 18 are not in the v5 fields (a cheap Stage C rerun, 3–8 min per sheet, if the author confirms
  them — the Stage D tiles then re-roll only where the field changed… in practice every tile with a region); the
  one-cell membership walls on KU-1c/ALT-4/KE-2 do not touch ET or LP.
- **Risk to the record:** none (new generations); the v5/v6 sets stay.
- **Launch:** `bash c1_s12_chain_p4_v1.sh <fresh work root>; bash c1_s12_chain_q5_v1.sh <fresh work root>` from
  `scripts/`, logged to `logs/chain_p4_20260926.log` and `chain_q5_…`.

## 5. Pre-flight: the D27 refit of both sheets (EXECUTED after R101-4; kept as the record of what was asked)

- **Scope:** chain P3 (ET → `*_20260926_v5_ela_tarem`) and chain Q4 (LP → `*_20260926_v6_lp`): Stage D
  `l3_mountain_lem_v18 --plateau-hill-ceiling --plateau-hill-base-fit` with the chain P2/Q3 arguments, `--work` pointed at COPIES of the
  archived tiles (`intermediates/archive_s12_20260925/_work_chain_p2/ela_tarem/`, 52 files; `_work_chain_q2/lp/`,
  195 files) in a fresh work folder — **never at the archive** — then Stage E v2 → F v6 → integrity v3 → QA v2 →
  plates v3 → review sites and crops → (LP) the fjord review; `hill_cap_check.py` on the results.
- **Assumptions:** the tiles resume (same field paths, the same signature); the only change is the fits, the ceiling
  and the knee; every other number should reproduce chain P2/Q3 except on the plateau hills. Chains run one at a time.
- **Cost:** about 45 min per sheet from the fits to the plates (the night handoff's estimate for exactly this refit),
  plus the host's random native crashes (each chain gets 3 passes; a bit-exact replay is the integrity check).
- **Risk:** none to the record (new generations); the candidates under review are superseded by v5/v6.
- **Not in this pre-flight:** the ADQ-110…113 proofs and the regional rollout (§6), which are new design work, not a refit.

---

## 6. The next work after the go: the bounded proofs (R100-7 item 3)

**Status at the end of the session (after the fan-out, §10.2):** of the proofs below, the cluster-to-cluster join
(Stage C v16, the ET-1 window), the detailed pass (driver v19, ET corridors 2 and 4) and the low-lone conflict
(driver v19, LP 148 and ET 16/25) are BUILT and window-proven, each with an open author question (batches 16 and 17)
and a listed v20 item; the isolated lone on a plain (KE-1), the canyon margin and the island plateaus are not started.
**The next session's order:** (1) the author's batches 16 and 17; (2) Stage C v16 with the height rule chosen, on ET
and LP, tracked; driver v20 (the LP wind gaps: the divide spur held to 15 km, the approach drop capped; the masked
flatness test; the cone centred on the stamp core) with v19's flags; (3) the remaining proofs (the island plateau
contract on a busy, a medium, a low and a massive island; the canyon margin; KE-1); (4) D22, D16, D25; (5) the ET/LP
rebuild as complete candidates on v16 fields with v20 — the tiles will NOT resume (the fields change); (6) the rollout.

Each proof is a window test (about 5 min per 2,048² window) whose plate precedes any broad run; every producer change
is a new version with a null path.

| proof | site | producer change | measure and plate |
|---|---|---|---|
| a cluster-to-cluster / cluster-to-range join | a confirmed region with two neighbouring provinces (e.g. UA-1's interior, KG-1) | Stage C v16: region-aware membership from the confirmed ledger (the province union as the core, the fringe as the transition), a continuous height field with saddles and local basins, no double-counting in overlaps | cross-sections through the join and the outer fade; no rings, walls or lost plain corridors |
| an isolated lone on a plain | KE-1 (a lone-led province on the flat west-coast plain) | Stage C v16: a local apron / short gorge only, no plateau; D26's cone widening for 1–4 px stamps and membership noise | the plain stays flat beyond the apron; no fried-egg ring |
| the low-lone conflict | LP lone 148 (y1966 x6133, D24) and every lone below its base | driver v17: the all-lone prominence gate (summit above the local base by a minimum prominence; the upland fitted lower over a broad transition where a cap prevents raising) with the old/new summit, base and prominence report | the gate table; a 1:1 crop |
| a detailed pass | ET corridor 4 (throat y3588 x3946, the wide saddle) and an authored pass (D23) | driver v17: classes 7 and 9 inside ranges released with a crest-line hold (the authored height on the crossing line; the approaches carved), then the route proof (a monotone usable path within the R15-8 limits) | along-route and cross-route profiles; the surviving width |
| a plateau-to-plain canyon margin | the ET large R99 system's rim | Stage C/F: a varied perimeter and transition width; outliers and benches continuing into the plain (R100-1) | the outer transition cross-sections; inflow and outlet checked |
| split island plateaus, the three categories, a massive island | a busy, a medium and a low island from the inventory; Pantal Island (SI-2) | Stage C v16: the island plateau contract (blocks, envelope class, hills above, union area, the before/after cover rule frozen first) | per-island cover before/after carving, hill prominence, the category's feature systems |

Then D22 (a longitudinal valley), D16 (the outlet-preserving rescale) and D25 (textured remnants); then the ET/LP
rebuild as complete candidates; then the nine-sheet rollout (R100-7 items 4–6).

---

## 7. How to run

From `v3_new_world/modeling/scripts`, every producer through the tracked runner, one at a time:
```
python c1_tracked_run_v2.py --authority "R100-2" --why "..." --retries 2 -- c1_rough_country_locator_v1.py --out ../intermediates/rf1/<new name>
python c1_tracked_run_v2.py --authority "R100-3" --why "..." --retries 2 -- c1_island_inventory_v1.py --out ../intermediates/rf1/<new name>
```
(`--slugs` restricts the sheets; `--no-pub` skips the Review copies.) The D27 window test:
`bash _s12_patchers/scratch_2026-09-26/d27_window_tests.sh <scratch dir>` (v14, v16 off, v16 on, then the measure).
The refit chains are written after the go (copy `c1_s12_chain_p2_v1.sh` / `_q3_` with driver v16, the flag, new names
and a fresh `--work` filled from the archive copies).

---

## 8. Preservation (checked at the handoff)

| what | where | check |
|---|---|---|
| **the two new producers** | `scripts/c1_rough_country_locator_v1.py`, `scripts/c1_island_inventory_v1.py` | their generations carry PROVENANCE.json with the code closure (`registry/code_store/`) |
| **the two generations** | `rf1/rough_country_locator_20260926_v1` (14 files: ledger.json, LEDGER.md, 11 plates, PROVENANCE; run 836 s), `rf1/island_inventory_20260926_v1` (14 files: inventory.json, INVENTORY.md, 11 plates, PROVENANCE; run 152 s) | tracked (`c1_tracked_run_v2`, return code 0); the plates copied to `Review/overlays and ai output/S12_rough_country/` and `S12_island_inventory/` with the ledgers |
| **the drivers** | `scripts/l3_mountain_lem_v16.py`, `_v17.py` (rejected, never tracked), `_v18.py`; patchers `_s12_patchers/make_mountain_lem_v16.py`, `_v17.py`, `_v18.py` | generated by their patchers from v14 / v16; none has produced a tracked generation yet; `PATCHER_MANIFEST.json` refreshed (145 files, 7 new: the three patchers, the three D27 scratch tools, the day catalogue) |
| **the D27 scratch evidence** | `intermediates/archive_s12_20260925/d27_window_20260926/` (the v14 tiles, the eight runs, the measures, the plates); the locator/inventory smoke tests `loc_test_*`, `inv_test_*` | archived by a tracked `c1_archive_scratch_data_v1` run (126 files copied; the archive now 2,342 files, 8.69 GB; MANIFEST.json sha256 per file; the day catalogue `scratch_2026-09-26/archive_catalogue_20260926_day.json`). Known gap (as at the night handoff): a top-up of an existing archive folder gets no PROVENANCE.json of its own; the run is in `RUN_LEDGER.jsonl` (`20260926T123806_…_d1edfc`) |
| **the D27 plates for the author** | `Review/overlays and ai output/S12_d27_window/` (v16 / v17 / v18 window pairs, zooms, measures) | plain copies of the archived evidence |
| **run records** | `registry/RUN_LEDGER.jsonl`, `registry/run_logs/`, `logs/rough_country_locator_20260926_v1.log`, `logs/island_inventory_20260926_v1.log`, `logs/registry_20260926_v3.log` | append-only |
| **the registry** | `registry/GENERATION_REGISTRY_20260926_v4.{json,md}` (v3 at 12:39: 958 generations) and its CODE_INDEX / FILE_INVENTORY / GAPS | **v4 (14:16, after the refit): 981 generations** (A 369 / B 162 / C 341 / D 103): the v5/v6 refit sets, the bindings, inventory v2, the D27 measures. v3: 15,587 files, 205.17 GiB. The two new generations grade **B**, not A: the registry's grade A needs hashed argv inputs, and neither producer takes its inputs as arguments (they resolve the eleven partitions, the atlas, the ruled types, the districts and the gazetteer internally and list them in their own `inputs` block). A v2 of each that takes an input manifest would grade A; recorded as a gap, not fixed |
| **decisions and reasoning** | R100; the queue (batch 14 resolved rows, batch 15); the manifest; `AGENTS.md` S12-10; the audit §3 row, F40, D27 status; this file; memory `cearoi-model-method` | — |
| **the direction package** | `ChatGPT/terrain_direction_20260926/` (INSTRUCTIONS.md, EVIDENCE.md, REFERENCE_INDEX.md, reference_notes_v1.json, plate_views_v1/, reference_review_v1/, package_provenance_v1/, scripts/) | untouched; hashed by the registry |

**Added at the end of the session (after R101):**

| what | where | check |
|---|---|---|
| **the refit chains and their generations** | `scripts/c1_s12_chain_p3_v1.sh`, `_q4_v1.sh`; `rf1/*_20260926_v5_ela_tarem`, `rf1/*_20260926_v6_lp` (Stage D through the review crops and the fjord review), `rf1/hill_cap_check_20260926_v5_ela_tarem` / `_v6_lp` (v2, superseded measures), `rf1/hill_cap_check_v3_20260926_v5_ela_tarem` / `_v6_lp` (the measures of record) | every generation tracked with PROVENANCE.json; the Stage D work folders (`_work_chain_p3/ela_tarem`, `_work_chain_q4/lp`, copies of the archived tiles, none re-run) archived under those names; plates in `Review/overlays and ai output/S12_sheet_build_v4/` and `S12_d27_window/` |
| **the bindings and inventory v2** | `scripts/c1_rough_country_bindings_v1.py` → `rf1/rough_country_bindings_20260926_v1`; `scripts/c1_island_inventory_v2.py` + `_s12_patchers/scratch_2026-09-26/island_overrides_20260926_v1.json`, `island_notes_20260926_v1.json` → `rf1/island_inventory_20260926_v2` | tracked; ledgers copied to `S12_rough_country/BINDINGS.md` and `S12_island_inventory_v2/` |
| **the candidate producers (untracked)** | `scripts/l3_uplift_field_v16.py` (patcher `_s12_patchers/make_uplift_field_v16.py`), `scripts/c1_rough_provinces_v1.py`, `scripts/c1_rough_regions_v1.py`; `scripts/l3_mountain_lem_v19.py` (patcher `_s12_patchers/make_mountain_lem_v19.py`); `_s12_patchers/scratch_2026-09-26/hill_cap_check_v2.py`, `_v3.py` | in the registry's CODE_INDEX (v5); the patcher manifest refreshed (152 files; the v19 patcher's final hash replaced the one recorded at 14:46 — the agent regenerated it after that refresh) |
| **the subagents' evidence** | `intermediates/archive_s12_20260925/agent_A/`, `agent_B/`, `agent_C/`, plus `bindings_test2`, `hcc3_*`, `summary_v5`, `summary_v6`, `_work_chain_p3`, `_work_chain_q4` | the tracked archive top-up `20260926T152…`: 971 files copied (126 already present), the archive now 3,313 files, 10.79 GB, sha256 per file; the catalogue `scratch_2026-09-26/archive_catalogue_20260926_day2.json` describes every folder; the key plates copied to `S12_rough_regions_v16/` and `S12_passes_lones_v19/` |
| **after R102** | `scripts/c1_rough_region_bindings_v1.py` → `rf1/rough_region_bindings_20260926_v1` (the `--regions` file, 36 regions, KE-1 excluded); `scripts/l3_uplift_field_v17.py` (+ `c1_rough_regions_v2.py`; patcher `make_uplift_field_v17.py`) → **`rf1/uplift_field_20260926_v5_ela_tarem`** (187 s) and **`rf1/uplift_field_20260926_v5_lp`** (418 s), both **bit-identical to Agent C's proven scratch fields (23 of 23 arrays)**; `scripts/l3_mountain_lem_v20.py` (patcher `make_mountain_lem_v20.py`; untracked); the rebuild chains `scripts/c1_s12_chain_p4_v1.sh`, `_q5_v1.sh` (written, not run) | tracked; the patcher manifest 155 files; the post-R102 scratch archived by a tracked top-up (346 files; the archive 3,659 files, 12.02 GB; catalogue `archive_catalogue_20260926_day3.json`); plates `S12_passes_lones_v20/`, `S12_rough_regions_v16/` |
| **the registry** | `registry/GENERATION_REGISTRY_20260926_v6` (v5 at 15:23: 981; v4: 981; v3: 958) | **v6 (16:52): 984 generations** (A 372 / B 162 / C 341 / D 103) |

**Known gaps (declared):**
- The subagents' window runs and the D27 window runs are scratch EVIDENCE, not generations (untracked; archived with
  sha256 and catalogued). Stage C v16 and driver v19 have produced no tracked generation yet.
- The D27 window runs are scratch EVIDENCE, not generations (untracked; archived with sha256 and catalogued).
- The archive top-up has no PROVENANCE.json of its own (the runner writes provenance only for new top-level entries).
- **Evening addendum (20:02):** archive top-up 4 (tracked `20260926T200139_c1_archive_scratch_data_v1_cac4da`): 761
  files copied, 1,443 skipped, 0 refused — the archive now 4,420 files, 13.63 GB; the catalogue
  `scratch_2026-09-26/archive_catalogue_20260926_day4.json` describes `agent_A2/`, `agent_B2/`, `v22_compose/`,
  `v22_compose_all/`, `_work_chain_p4/` (the ET v6 record tiles), `hcc3_*`, `summary_*`. **Top-up 5** (chain P5's and
  Q5's tiles; catalogue `..._day5.json`) and the registry refresh (`c1_generation_registry_v5`, the next free version
  = v7) run automatically after chain Q5 ends (a background waiter; both tracked, one at a time). The new patchers
  `make_mountain_lem_v21/v22/v23.py` and the day-4/5 catalogues are not yet in the patcher manifest
  (`archive_scratchpad_v2.py`): run it at the next session start. *(Done 21:40 and again 00:50: the manifest holds 166
  files including `make_mountain_lem_v24.py` and the day-6 catalogue.)*
- **Night addendum (2026-09-27 08:30):** archive top-up 6 (tracked, 08:23): 636 files copied — the archive now
  5,273 files, 15.91 GB, catalogue `archive_catalogue_20260927_day6.json` (agent_D, `_work_chain_q6`, the composition
  checks). The registry `GENERATION_REGISTRY_20260927_v2` (08:24) and **v3** (08:4x, after the plates rerun). A new
  archive area `intermediates/archive_s12_20260925/partials/` holds the output folder of a tracked run that died
  before its PROVENANCE.json (the first LP v8 plates run; README there) — the rule: a generation folder without
  provenance is moved there, never left in `rf1/`.
- The locator's provinces and the inventory's classes are proposals; nothing in them has been applied to a height.
- v17 exists on disk as a rejected driver; it must not be used (its docstring and F40 say why).
- The locator and inventory generations grade B in the registry (no hashed argv inputs; their inputs are declared in
  their own JSON). Their exact inputs are nevertheless fixed: the partition names are constants in the producers and
  the producers' code closures are in `code_store`.
- No height changed this session, so no habitability read-out (master prompt §2b) is due; the direction §11's
  travel / water / climate consequences are owed when the first feature is built.

---

## 10. Outcomes after the batch-15 answers (filled as they arrived)

### 10.1 The D27 refit (chains P3 and Q4, driver v18 with both flags)

- **Ela Tarëm v5, Stage D** (`mountain_lem_20260926_v5_ela_tarem`, 13:28–13:30): all 52 archived tiles resumed (0 run);
  gates all green. The driver's D27 report: 31,585 plateau-hill cells in 189 stamp components; ceiling lift p50 120 m
  (p90 276, max 969); 58 of 64 fitted components rescaled (scale p50 0.386: grown relief 291 m → authored 112 m);
  **40 cells on the cap in the Stage D result (0.16% within 5 m; hill_at_cap_share 2.9%, against 9% in v4)**.
- **Ela Tarëm v5, the whole chain** (13:28–13:41, 13.5 min; every generation `*_20260926_v5_ela_tarem` tracked):
  Stage E gates green; Stage F gates green (`heights_v17_20260926_v5_ela_tarem`); integrity v3 and routing QA v2 ran
  (grid alignment 1.832, density 0.274 km/km², against 1.817 / 0.274 in v4); plates in
  `Review/overlays and ai output/S12_sheet_build_v4/`; the candidate surface is
  **`drainage_integrity_20260926_v5_ela_tarem/ela_tarem_elev_integrity.npy`**.
- **The D27 measure on ET v5, corrected** (`hill_cap_check_v3.py`; v2, which the chain ran as
  `hill_cap_check_20260926_v5_ela_tarem`, still counted "z ≥ old cap − 0.5" as "on the cap", which with v18 counts the
  released cells above the old cap — 6,188 of them — and so mis-reports; v3 separates the three cases):

  | ET, hill cells | v4 (driver v13) | **v5 (driver v18)** |
  |---|---|---|
  | plateau hills (the driver's definition) | 31,585 | 31,585 |
  | plateau-hill cells at the old cap, never lifted | 17,351 on the cap | **0** |
  | plateau-hill cells at their (lifted) cap, Stage D / final | — | **6 / 4** (0.02%) |
  | plateau-hill cells released above the old cap | 0 | 6,097 |
  | plateau hills: final − record p10 / p50 / p90 | 35 / 100 / 100 m (the cap) | −17 / 37 / 146 m |
  | plateau hills: 5-cell relief p10 / p50 / p90 (other hills p50 84 m) | — | 29 / 86 / 211 m |
  | plateau hills: smooth cells (relief < 10 m) | — | 1.0% |
  | other hills at the cap (the ordinary class-6 knee's guard) | — | 1,548 (0.8%) |

  D27 is closed on Ela Tarëm. The 1,548 ordinary-hill cells at the cap are the v13 knee's residue (F31), unchanged by
  v18 and outside D27's scope.
- **Everything else on ET v5 is v4 within noise** (`v3_summary.py ela_tarem 20260926_v5` against the archived
  `summary_et_v4.json`, 63 differing fields, all listed in `archive …/summary_v5/`): the driver's hill-at-cap share
  10.8% → 2.9% and the class-6 knee now covering 190,769 cells (the plateau hills joined it); Stage F 1,111 meander
  reaches (1,104), 4,523 oxbows (4,480), 1,565 fans (1,562), plains relief identical to 0.01 m; integrity before
  18.56% (18.68%) of the land, after 0.29% (0.25%) unresolved — 143,852 km² against 125,370, the same worst basins;
  the gorge list identical up to ordering; QA alignment 1.832 (1.817), density 0.274, rivers in valleys 96.4% / 99.7%
  (unchanged). Stage D took 151 s instead of 2,049 s (the tiles resumed).
- **LP v6, the whole chain** (13:41–14:10, 29 min; every generation `*_20260926_v6_lp` tracked): all 195 archived
  tiles resumed; Stage D gates green except **`one_summit_per_lone` (lone 148, D24 — unchanged, ADQ-113's build is
  Agent A's driver v19)**; Stage E and F gates green; integrity, QA, plates (`S12_sheet_build_v4/`), review sites and
  crops, the R94 fjord review all ran; the candidate surface is
  **`drainage_integrity_20260926_v6_lp/lp_elev_integrity.npy`**.

  | LP, hill cells (`hill_cap_check_v3`) | v5 (driver v14) | **v6 (driver v18)** |
  |---|---|---|
  | plateau hills (the driver's definition) | 59,033 | 59,033 |
  | plateau-hill cells at the old cap, never lifted | 32,564 on the cap (the audit's D27 count) | **5** |
  | at their (lifted) cap, Stage D / final | — | **20 / 17** (0.03%) |
  | released above the old cap | 0 | 6,987 |
  | plateau hills: final − record p10 / p50 / p90 | — / 100 / 100 m (the cap) | −34 / 28 / 107 m |
  | plateau hills: 5-cell relief p10 / p50 / p90 (other hills p50 92 m) | — | 28 / 83 / 209 m |
  | plateau hills: smooth cells (relief < 10 m) | — | 0.5% |
  | other hills at the cap (the class-6 knee's guard) | — | 2,091 (0.5%) |
  | the driver's hill-at-cap share | 9.3% | 2.8% |

  **D27 is closed on both sheets.** Everything else on LP v6 is v5 within noise (`v3_summary.py lp 20260926_v6`
  against the archived `summary_lp_v5.json`, 36 differing fields): Stage E 862,912 km of trunks (862,926); Stage F
  1,481 meander reaches (1,483), 6,093 oxbows (6,099), 4,132 fans (4,110), the super river 1,405 km / sinuosity 1.268
  (1,406 / 1.275); integrity unresolved 0.23% of the land (0.18%; 214,319 km² against 167,293, the sanctioned area
  253,605 against 263,109 — the lifted hills moved a few residual basins; the same worst basins); QA alignment 2.040
  (2.052), rivers in valleys 96.9% / 99.4% (97.0 / 99.5). The two candidates for the author's review are now
  **ET v5 and LP v6**; v4 / v5 stay as the record.

### 10.2 The fan-out (R101-5): what the subagents delivered and what the integrator changed

**Agent B (Sonnet): the bindings producer and inventory v2** — accepted after two integrator corrections.
- `scripts/c1_rough_country_bindings_v1.py` (new): parses the ODS directly (zipfile + xml; no odfpy/pandas on the
  host), resolves the author's table against the locator ledger: 37 entries, 0 unknown ids. The agent surfaced two
  defects instead of hiding them: (i) the locator's own KE-1 candidates (KE-RC01, 03, 08, 09, 10) all lie EAST of
  KE-R04 — the locator's "west coast" test used the land bbox, which Kethara's eastern islands stretch — so they
  belong to KE-2; (ii) taking every ledger candidate for the "primary" regions made LP-1 and LP-2 share four
  provinces (RC04, 15, 21, 39) and MA-1/MA-2 share MA-RC04. **Integrator's fixes (in the same v1, untracked until
  then):** KE-1 = the lone-led provinces WEST of KE-R04 (bearing 200–340° from its nearest edge) within 250 km of
  the sea — one province, KE-RC35, 27,506 km², a candidate for the author since KE-1 is not in the table; and a
  one-region-per-province pass: a province the author NAMED belongs to that region, un-named claims yield to it,
  and between two un-named claims the nearer anchor wins (MA-RC04 → MA-2, 23 km from MA-R02). Result: 579 province
  references, 23.79 M km² bound, no province in two regions; KE-2 = 265 of Kethara's 277 provinces (the author's
  "all hills east of KE-R04" is literally most of the continent: the ranges hug the west coast); PO-1 = 8 Polnaria
  provinces inside or within 150 km of the PO-R01/R03/R04 triangle (866,577 km²). **Tracked generation:
  `rf1/rough_country_bindings_20260926_v1`** (37 entries, 579 references; `BINDINGS.md` also in
  `Review/overlays and ai output/S12_rough_country/`).
- `scripts/c1_island_inventory_v2.py` (new): v1 plus `--overrides` and `--notes`, applied after the allocation. The
  agent proved the copy exact (a full eleven-sheet run without overrides reproduces v1's 987 island rows field for
  field) and that the overrides touch only the intended rows: Odar Set (LP-ISL-010) low → busy, 2,000 → 2,500 m class
  (plateau top 1,734 → 2,167 m), notes on Grand Fain, Sana Ger, Murtal and the four Carrand lake islands. Shares by
  count 40 / 154 / 192 (busy area share 21.7% → 22.8%). One warning worth keeping: a `--slugs lp` run reshuffles nine
  LP categories because the 10/40/50 quotas are global — production runs are always all eleven sheets. **Tracked
  generation: `rf1/island_inventory_20260926_v2`** (4 overrides applied, 0 unmatched; busy 40 / 10.4% by count,
  22.8% by area; plates and `INVENTORY.md` in `Review/overlays and ai output/S12_island_inventory_v2/`; v1's stay in
  `S12_island_inventory/`).

**Agent C, second task (after R102): the all-sheet bindings, the LP null proof, the ET/LP regional-envelope fields,
the LP-7 proof, and a helper fix (Stage C v17).**
- `rough_region_bindings_all_v1.json` (+ `.md`, the per-entry kind table, published in `S12_rough_regions_v16/`): all
  37 regions on the eleven sheets in the `--regions` format, the kind assigned per description from the R102-1 table,
  the confirmed tilts (ET-1 270°/0.6, ET-3 270°/0.5, LP-8 270°/0.5), ET-RC11 in ET-3, the parents carried; every
  sheet's recomputed provinces match the ledger (max area error 0.028%); no province bound twice. **Made tracked by
  the integrator as `scripts/c1_rough_region_bindings_v1.py` → `rf1/rough_region_bindings_20260926_v1`, with KE-1
  EXCLUDED from `--regions`** (R100-2's KE-1 row: the west-coast plain is not raised into a plateau; v15's local
  lone-cluster behaviour stands there).
- **LP null proof:** Stage C v16 without `--regions`, with chain Q2's exact arguments, reproduces
  `uplift_field_20260926_v4_lp` on all 21 arrays (the v14 → v15 changes are null at their defaults).
- **The fields with `--regions … --region-env-sigma-km 60`:** ET 1,128,705 region cells (3.27 M km²; uplands overall
  1.60 M px against v15's 0.83 M); LP 1,871,507 region cells (6.62 M km²; uplands 5.71 M px against 4.18 M); each
  rerun bit-exact. Mean rise p50 by region: ET-1 143 m, ET-2 78, ET-3 114; LP-1 88, LP-2 143, LP-4 72, LP-5 70, LP-6
  91, LP-7 79, LP-8 48 — and **LP-3 1 m** (no summit envelope stands above its ground; the author's "fjordlands high
  country" has no fjord upland over it today: batch 18). R100-5 raised two ET specks and LP lone 148 (to 1,754 m,
  above the raised LP-2 ground — the driver's gate validates it).
- **The LP-7 proof** (window 3600/2650/500×500, driver v18, gates green): raised area 31,016 → 461,614 km² (none of
  v14's lost); fringe final-raise gradient over 50 m/km on 0.03% of cells; the outer-edge step p50 0.8 m; every
  overlap's peak equals the larger province's target (RC51 + RC14: 506 m against a sum of 592); the 33,986
  membership-0 plain cells bit-exact; texture coherence 0.231 (Earth 0.31–0.34). Because LP-7 borders LP-R03, the
  range is carved in the same tile and its cells move (mean −50 m, the range's p99 identical, its rescale 0.339 →
  0.342); the hills and lones inside the region now stand on the plateau (+154 / +385 m).
- **Helper fix → `c1_rough_regions_v2.py` and `l3_uplift_field_v17.py`** (patcher `make_uplift_field_v17.py`): v1
  needed 81 GiB for Kethara's 265-province KE-2 and left single-cell pinholes beside water blocks; v2 keeps a running
  minimum and interpolates only where every neighbour is finite; v17 = v16 with the import swapped; **v17 equals v16
  bit-for-bit on ET and LP (23 of 23 arrays each)**. v17 is the Stage C for every sheet from here.
- **Remaining limits:** one-cell membership walls survive on KU-1c (3 cell pairs), ALT-4 (4) and KE-2 (5) where tiny
  land pockets are cut off by the water-block rule — a native-resolution passability fix before those sheets are
  built; only ET and LP have Stage C runs; LP-7 carries no canyon/mesa feature systems yet; the join to LP-R03 is a
  border, not a fade into the mountains; no drainage-corridor mechanism; the escarpment exception (ALT-2's shoreline
  cliffs, SI-3's eastern drop) is not built. Batch 18 carries the readings the author must confirm.

**Agent A (Opus): driver v19 — pass saddles (ADQ-112) and the all-lone prominence gate (ADQ-113)** — accepted as the
candidate driver for both, with its limits recorded; untracked until the author answers batch 17; its scratch is
archived under `archive_s12_20260925/agent_A_20260926/`, its plates in `Review/overlays and ai output/S12_passes_lones_v19/`.
- New files: `scripts/_s12_patchers/make_mountain_lem_v19.py` → `scripts/l3_mountain_lem_v19.py` (1,848 lines; from
  v18). Two flags, both off = **v18 bit-for-bit on every window (verified by the integrator on the ET corridor
  window)**; the pass result reproduces bit-exactly across independent tile recomputations; one LP null run crashed
  with a host segfault and its retry was bit-exact.
- **`--pass-saddles` (D23):** a pass complex = the held class-7/9 cells touching a range plus enclosed margin pockets
  absorbed into it; two approach sides (zones of 10–40 km); a crest = the medial line between the sides, thickened
  until it separates them, held at the control (the record height of the nearest pass cell) rising by at most 2% of
  it toward the mountains; a held divide spur 5 km into the flanks; everything else released into the model (a ≥ 1%
  ramp start with 12/6/3 km relief up to 30 m, erosion only, the nearest range's fields, a ceiling at control + tol);
  the approach-side R91 margins' growth fades toward the pass (in v18 those margins stood 400–700 m ABOVE the
  authored col beside ET corridor 4); after the model a linear pass fit carves at most min(80 m, 35% of the drop)
  and keeps every cell ≥ 1% below its crest; a **route proof** (the least-cost crossing between the two low sides)
  gates each pass: steps ≤ 25%, usable crest share ≥ 50%, counter-climb ≤ max(20 m, 10%), a drop ≥ 10 m to each
  side, flat share ≤ 25%, and **no lower crossing through any land within 15 km of the crest**. ET corridor 2 (765 px,
  control 1,522.8 m) and corridor 4 (3,141 px + a 723-px pocket, control 1,062.3 m): flat share 1.00 → 0.00 / 0.04,
  1 → 752 / 2,904 distinct heights, the proven route's maximum 24 / 13 m above the control on the crest, usable share
  0.94 / 1.00, no bypass; all gates green; the range statistics barely move (range mean 2,752 → 2,689 m).
- **`--lone-prominence` (D24):** the v14 lone fit runs after the hill fit; for every lone the local base (the ring
  median within 5 km) and the ring's p90 are measured; a lone whose target is below base + P_min (P_min = min(200 m,
  15% of its radius) or below the p90 is re-targeted to max(base + max(record relief, P_min), p90 + P_min / 2), capped
  at the lowest R22 tier cap above its summit; a lowering fallback (`--lone-prominence-mode lower`) where the cap
  bites; cones for sliver stamps; two gates (`lone_prominence` on every lone, `lone_no_spike_crater_moat` on the lones
  it shaped). **On the candidates it found what the one-summit gate misses:** ET v4 carries 4 submerged lones (lone 16
  at y2816 x3324 with −1,222 m of prominence — Agent C found the same one — lone 25, and two 1-px lones) and LP v5 lone
  148 (−28 m); the gate skipped lones under 20 px. Fixed on the windows: LP 148 314 → 542 m (prominence +200 m), ET 16
  282 → 1,923 m (+424 m), ET 25 273 → 449 m (+200 m); 57 cells changed on LP, 42 on ET; all gates green. Lowering LP
  148's upland is infeasible (261 of 313 cells hit the record floor) and is reported as such, not waived.
- **What did not work, honestly reported (the limits for a v20):** (L1) any tile holding a shaped pass re-runs as a
  new realisation, so cells elsewhere in the tile change too (up to 3.2 km on ET — the integrator confirmed the 3,160
  m maximum: the pass re-roll changes the range's drainage and its rescale); (L7) on the LP window three of four
  shaped class-7/9 complexes remain crossable at their authored height but a LOWER wind gap opens through the
  neighbouring range 6–15 km away — v18's flat plates had acted as high base levels; candidate fixes: hold the divide
  spur along the mountain boundary out to 15 km, cap the approach drop; (L2) a fan of straight streaks in corridor
  4's east approach margins (coherence 0.45 against the Earth band 0.27–0.37: D22-style combing on a smooth start);
  (L3) the driver's own 5×5 flatness test reads outside small polygons (ET corridor 1 passes it while flat) — a
  masked test for v20; (L4) approaches descend to the lake level (−64 m at corridor 4); (L8) sliver stamps rise as
  tilted ridges with the summit at one end (LP 148, ET 16) — centre the cone on the stamp core in v20; (L9) the
  crater/moat test fails on 66 of 70 ET lones and 243 of 252 LP lones of the CANDIDATES' Stage D surface (closed
  depressions at lone feet, later filled by the integrity stage; the shape gate therefore covers only the lones the
  rule shaped) — this is D26's "fried egg" in numbers; (L10) the driver knows no absolute summits but the R22 tier
  caps. Full-sheet surveys: ET 6 pass complexes (1 one-sided), LP 15; on the current candidates 1 of 6 ET and 0 of 14
  LP passes would pass the proof.
- **The author's questions** are batch 17 (ADQ-120…123) — answered by R102 (all (a)).

**Agent A, second task (after R102): driver v20** (`scripts/_s12_patchers/make_mountain_lem_v20.py` →
`scripts/l3_mountain_lem_v20.py`; no new flags; **both flags off = v18 bit-for-bit on all four windows, verified by
the integrator on the LP pass and ET corridor windows**; final runs match their drafts bit-exactly; its plates in
`Review/overlays and ai output/S12_passes_lones_v20/`).
- **ADQ-122 (a), the LP wind gaps — closed on the window.** The cause, measured: v19 held the divide only 5 km along
  the crest and its erosion-only approaches cut 800–1,000 m deep during the model, so range streams cut back to that
  low base level through a range valley 14 km from the crest (v18's flat plate had sealed it at 2,073 m). v20 holds
  a **rim** — every range or lone cell within one cell of the complex or its approach zones and within 15 km of the
  crest — at crest + tol + a seeded 0–60 m undulation, and multiplies the released approaches' erodibility by 0.1
  (deposits scaled separately, never above the carving). Result: **all four LP complexes pass the frozen proof** (the
  lowest crossing within 15 km 2,034 / 2,106 / 2,070 / 2,069 m against controls of 2,034 / 2,073 / 2,070 / 2,105;
  every route's maximum on the crest within the 2% tolerance; usable share 1.0; steepest steps 11–18%); ET corridors
  2 and 4 still pass (usable 1.0 / 1.0, steepest 12.4% / 4.8%); the range statistics move little (LP range mean
  3,022 → 3,009 m; ET 2,752 → 2,730 m).
- **v19 limit L3 closed:** the driver's flatness test is now the masked 3×3 test on the polygon's own cells; ET corridor
  1 reads 1.0 (flat) where v19's test read 0.219 and passed it.
- **v19 limit L8 closed:** the lone cone is centred on the stamp core (LP 148 and ET 16: the summit 9.1 / 11.0 km off
  the core → 0.0 km; steepest step at the lone 19.8% → 5.2% and 23.1% → 10.9%; craters 0; gates green). The trigger had
  to be widened: R102-6's wording (the raise exceeds the modelled relief) did not fire on either lone (the model's own
  lone already reached the target), so a second clause fires when the modelled summit lies more than one radius off the
  core — recorded as an implementation deviation.
- **What remains, honestly measured:** (L-a) **the held rim is often a one-cell wall** above range valleys carved lower
  than the col: it stands above its free neighbours on 69 / 56 / 87 / 22% of its cells on the four LP complexes (up to
  1,711 m above them); on ET corridor 4 it is a bench (98% below its neighbours), on corridor 2 a wall on 30%. v18's
  plate played the same role but was several cells wide. A post-fit taper was measured and rejected (raises 45 cells by
  up to 1,123 m and makes 48 new closed cells; the rim stays a ridge). **The author sees this on the plates: batch 19.**
  (L-b) lower crossings beyond the frozen 15 km exist within 30 km on LP complexes 2 and 3 (1,131 and 1,111 m); v18 had
  such crossings too. (L-c) more planar approach ground (the fit's grade cap pins 8–15% of approach cells on ET).
  (L-d) the range texture within 15 km of LP complexes 2 and 3 grows more parallel (coherence 0.42 → 0.59, 0.35 →
  0.47; the Earth band 0.27–0.37). (L-e) whole-tile re-roll (v19's L1): a shaped pass re-rolls its tile; on the LP
  window 162,918 cells differ from v18 (max 3.5 km), 139,439 of them outside the pass frames.
- The R102-5 counter-climb reading: the proof uses 10% of the route's relief (both drops), where the ruling says "10%
  of the drop" — batch 19 asks which.

**The registry at the end of the session:** `GENERATION_REGISTRY_20260926_v5` (tracked, 15:23): 981 generations
(A 369 / B 162 / C 341 / D 103), 2,567 code files indexed (the new producers and drivers included).

**Agent C (Opus): Stage C v16 — region-aware rough-country provinces (ADQ-110) with an ET join proof** — accepted as
the candidate producer (untracked until the author answers batch 16); its scratch is archived under
`archive_s12_20260925/agent_C_20260926/`.
- New files: `scripts/_s12_patchers/make_uplift_field_v16.py` → `scripts/l3_uplift_field_v16.py`;
  `scripts/c1_rough_provinces_v1.py` (recomputes the locator's province rasters: max relative area error 0.013% over
  all 121 ET provinces; v16 refuses above 0.5%); `scripts/c1_rough_regions_v1.py` (one membership per bound region:
  a 16-neighbour chamfer geodesic over land — nothing crosses a one-cell water line, proven synthetically — the
  minimum distance over the region's provinces, so the membership is exactly the max over provinces and never a sum;
  fade 1 − smoothstep over 70 km ±25% beyond a 20 km shoulder with a bounded additive edge warp; lakes taper over
  20 km; water 0). Region cells: upl_type 2, upl_group 40000 + index (30000 is the canyon plateaus'), u/k/acc/family
  and the start as v15's lone clusters; the targets from a lone-AND-hill summit envelope with per-kind fractions
  (a proposal table), the whole rise multiplied by the membership so the relief fades with it; where a region meets a
  v15 lone cluster the region wins with a convex hand-over; v15 clusters outside every region keep v15's behaviour;
  a R100-5 rule on the region path (a lone touching a region stands ≥ 100 m above the ring's p90, its record relief
  carried). Without `--regions` v16 is v15 **bit-for-bit (verified by the integrator on all 21 arrays)**; the
  regions field reruns bit-exact twice.
- **The ET-1 join proof** (window 2700/2950/500×650, driver v18 unchanged, `--workers 2`; three runs, all six Stage D
  gates green): the raised area 227,885 → 693,354 km² (465,470 new, none of v15's lost); the fringe's final raise
  gradient over 50 m/km on 0.37% of fringe cells and over 100 m/km on none (v15's edge band to the receiving plain:
  14.4% of cells over 50 m/km — v15's rings were the walls); the outer-edge step p50 1.0 m (v15 18.8 m); over the five
  overlapping province pairs the field peak equals the larger province's own target, never the sum (RC02 + RC33:
  1,845.7 m against a sum of 3,102.8); all 61,928 membership-0 plain cells bit-exact with v15, start and final;
  texture coherence 0.246 (v15 0.259; Colorado Plateau 0.323, Alps 0.298); one lone of six inside the window that
  v15 left 1,544 m BELOW its ring now stands 102 m above it.
- **The finding that needs the author (ADQ-117):** the membership meets R100-2, but under v15's local-summit
  envelope the targets stay halos around the lone stamps — the median region cell rises 14–30 m and hill-only ground
  (the RC37–RC01 join) under 30 m. The agent's regional-envelope option (60 km) lifts the median to 78–143 m with the
  p90 unchanged. The height rule for hill-only rough country is an art choice; three options are in the queue.
- **Also found:** v15's candidates carry a lone 1,544 m below its surrounding ring on ET (a 19-px, 282 m lone at
  y2816 x3327) that no current gate catches — the D24 pattern on ET (recorded in the audit); the driver v19 prominence
  gate (Agent A) is the catch.
- **Remaining limits (the agent's, verified by reading):** no explicit mechanism for "the lowest drainage corridors
  pass through" (the outlet gate is green and the corridors survive where provinces lie more than about 180 km
  apart); no feature systems placed yet; region-to-range joins still run through the unchanged R91 margins; no
  escarpment exception (ALT-2's shoreline cliffs need one); one ET window only; no derivation doc yet.

## 10.3 After R103: the rebuild and the LP field's two changes

**Agent C, third task (R103-1/2), accepted with two implementation decisions of the integrator's:**
- `scripts/c1_rough_region_bindings_v2.py` (patcher `make_rough_region_bindings_v2.py`): v1 plus the R103-2 tilts;
  its JSON differs from the tracked v1 file in exactly the four entries' tilt/ruling/note fields plus two metadata
  strings (14 differences, all listed). → tracked as `rf1/rough_region_bindings_20260926_v2` (18:34, by
  `c1_s12_lp_field_v6_v1.sh`; then `fjord_regions_20260926_v2_lp` at 18:35 and `uplift_field_20260926_v6_lp` at 18:45,
  bit-exact with Agent C's `stageC_v17_lp_v3`).
- `scripts/c1_fjord_regions_v2.py` (patcher `make_fjord_regions_v2.py`): v1 plus `--extend <regions> LP-3`: LP-3's
  province cores join the fjord region mask with w = 1 on the core and a 150 km geodesic taper over land, t = +1 (the
  R94 "ends" level, 700 m mean / 1,000 m heights); without `--extend` v2 == v1 bit-for-bit (region, t, w); with it,
  0 cells differ outside the 123,978-px footprint (513,229 km²; v1's region was 0 on all of it; 0 px on water). In
  Stage C v17 the core sits exactly at 700.0 / 1,000.0 m (rise p50 382 m); LP-3's region cells go from 53,361 to 0
  (the fjord upland governs); every other array differs from `uplift_field_20260926_v5_lp` only in the footprint and
  on LP-8's 240,247 cells (the drop 0.5 → 0.3: mean rise p50 48 → 57 m); the field reruns bit-exact.
- **Two findings, decided as implementation inside R103-1:** (i) the tail is DETACHED — LP-3 lies 1,744 km from the
  fjord coast, across the Carrand Sea, so as specified it joined fit group 95 with the far-east coast 6,400 km away →
  **the extension takes its own region id** (its own fit group); (ii) the tail met the Carrand shore at full height →
  **its w tapers within 30 km of the lake** (R100-2's LP-3 row: "fading to a plain in the centre … preserve Carrand
  controls"; the centre is the lake). Both in `c1_fjord_regions_v3` (Agent C, fourth task; patcher
  `make_fjord_regions_v3.py`): without `--extend` v3 == v1 bit-for-bit; with it the extension is region 2 → Stage C
  fit group 159 (89,481 fjord cells, none from the coast; group 95 back to its 51,096 coast cells); the lake taper
  lowers w on 23,802 cells within 30 km of the Carrand (p50 0.484 → 0.123) and removes 2,045 shore cells from the
  footprint; the core stays at exactly 700 / 1,000 m; the Stage C LP field reruns bit-exact and differs from the
  v2-based field only inside the footprints. The agent caught an inversion in the integrator's wording of the taper
  and implemented the intended direction (0 at the shore, 1 at 30 km). A 24-cell leftover of the LP-3 rough-country
  region on the shore has a largest peak rise of 11 m (noise; LP-3 stays in the regions file). The two Carrand lake
  islands inside LP-3 (LP-RC113, RC165) stay R98 islands (the island contract governs islands). The fjord edge's
  record + 100 m headroom at w ≈ 0 is v15's rule and stays (a limit). **The LP field of the rebuild is
  `uplift_field_20260926_v6_lp`** (`c1_s12_lp_field_v6_v1.sh`: bindings v2 → fjord regions v3 → Stage C v17, each
  tracked, a bit-exact check against the agent's field, then chain Q5).
- The plate `plate_fjord_v2_lp3.png` is in `S12_rough_regions_v16/`.

**The rebuild, first run: chain P4 (ET v6) finished 18:34 — NOT a candidate; chain Q5 (LP v7) HELD before its Stage D.**
Audit **F43** has the run and **D28** the new defect. In short:
- ET v6 (`*_20260926_v6_ela_tarem`, driver v20 on `uplift_field_20260926_v5_ela_tarem`, plates `S12_sheet_build_v5/`):
  three lone gates red (`one_summit_per_lone` on lones 41 and 45 — the "spike" cone centred on the stamp core ties the
  held summit; `lone_prominence` on lone 25 — its base rises after the cone and nothing re-checks;
  `lone_no_spike_crater_moat` on the four acted lones — the pre-existing moats, the smooth analytic cones, and the
  1-px speck 3 on a dissected upland rim that no cone can shape under the frozen spike test → ADQ-129). The pass
  proof passes on all three ET corridors; D27 stays closed.
- **D28 (the larger finding):** `hill_at_cap_share` 0.249 (v5 0.029): 39–44% of the region cells, 50–55% of the
  region HILLS, sit within 5 m of the peak envelope (their ceiling). The transient run grows a +403 m (p50) surface
  where the schedule asks +80–140 m, the mean fit crushes it (scale 0.36–0.94) and the v10 knee pins half the cells
  on the smooth cap: the final 5-cell relief in region hills 104 m (p50) against the raw's 666 m and the record's 57 m.
- **Chain Q5 held at 18:40** (`logs/HOLD_CHAIN_Q5`; the script exits at once while the file exists) — its field
  pointer read `uplift_field_20260926_v5_lp` and its fjord-review pointer `fjord_regions_20260926_v1_lp` (a copy
  error from chain P4's template, caught before the chain ran; both repointed to the v6 field / the v2 fjord regions).
  The LP field v6 itself completed tracked at 18:45 (bit-exact with the agent's proof).
- **The fix in flight (two Opus subagents, 19:00+):** driver **v21** = v20 + `--upland-u-headroom` (the run uplift of
  type-2 cells scaled by their headroom) + `--upland-peak-fit` (mean AND top-1% met; the knee cap at mean + 1.5 ×
  span; the ceiling lifted), window-tested on ET regions 3 and 1; driver **v22** = v21 + the cone repairs (apex on the
  summit, the model's incisions, the moat/crater fill, a second prominence pass, specks reported not gated),
  window-tested on the lones 41/45, 25 and 3 — **delivered 19:27 (audit F45; plates `S12_lones_v22/`): all three
  windows all-green, the null path bit-exact, no analytic cone left; the integrator's one decision on the agent's
  finding: the shape gate counts Stage D domain cells only, held-cell pits listed (`held_depressions`), noted in
  ADQ-129.** **Driver v21 delivered 19:50 (Agent B2; audit F44; plates `S12_regions_v21/`):** with both flags the
  region cells on the driver's ceiling fall from 19.7% / 61.7% to 1.0% / 4.9% on the two region windows (interior
  0.2% / 2.7%), the mean met within 0.3%, e99 1.20–1.23, region-hill relief 2.45× / 1.60× the record, no scratch
  texture; the agent's constants HREF 1,000 m and K 1.4 (against the task's 2,000 / 1.5) are taken. **The integrator's
  composition check (v22 = v21 + the cone patcher) found one more defect, fixed as driver v23 (F46):** a plateau lone
  lowered to its target by the additive v12 fit ends as a mesa of tied tops under the ceiling clamp; v23 fits such
  lones multiplicatively about their edge level (flag-gated; null bit-exact). **The driver of the rerun is
  `l3_mountain_lem_v23.py`** (v20 → v21 patcher `make_mountain_lem_v21.py` → v22 `make_mountain_lem_v22.py` → v23
  `make_mountain_lem_v23.py`; sha256 8a1ccfbc…). Then **chain P5** (`c1_s12_chain_p5_v1.sh`: ET v7 on the v5 ET
  field, driver v23, fresh tiles; **launched 2026-09-26 20:0x after the archive top-up 4**, log
  `logs/chain_p5_20260926.log`, work `<scratchpad>/_work_chain_p5`) and **chain Q5** (LP v7 on the v6 LP field, driver
  v23; release = delete `logs/HOLD_CHAIN_Q5`, then `bash c1_s12_chain_q5_v1.sh <scratchpad>/_work_chain_q5` — never
  while P5 runs).
- **Chain P5 DONE 22:16 — ET v7 ALL NINE GATES GREEN (audit F47): the ET candidate is now
  `rf1/drainage_integrity_20260926_v7_ela_tarem/ela_tarem_elev_integrity.npy`** (plates `S12_sheet_build_v6/`, review
  crops `ela_tarem_v7_review_crops.png`). D28 closed on the sheet (`hill_at_cap_share` 0.249 → 0.026; region cells on
  the ceiling 3.4%; region-hill relief p50 122 m against the record's 57), D27 still closed (2 cells), the pass proof
  5/5, 70/70 lones prominent, one summit each; routing QA, integrity and the range mean within noise of v6. **Chain
  Q5 (LP v7) launched itself at 22:16:46 on the waiter's gate (all gates green, hill share < 5%)**: Stage D ~2–3 h,
  the rest ~1.5 h; log `logs/chain_q5_20260926.log`; then the bookkeeping waiter runs archive top-up 5 and the
  registry refresh. **If LP v7 is all green, both candidates go to the author with batch 20 (ADQ-129…131);** if not,
  its Stage D report and `hill_cap_check_v3_20260926_v7_lp` say where, and the LP field (`uplift_field_20260926_v6_lp`)
  and the tiles in `<scratchpad>/_work_chain_q5` (archived by top-up 5) are the resume point for a v23 refit.
- **Chain Q5 DONE 2026-09-27 00:12 — LP v7 EIGHT OF NINE GATES GREEN (audit F48): the LP candidate is
  `rf1/drainage_integrity_20260926_v7_lp/lp_elev_integrity.npy` with ONE recorded exception** — `pass_route_proof`
  red on complex 14 of 22 (12 of 13 shaped complexes proven; 10 km approaches climbing ~1,300 m find no route with
  every step under 25%; **ADQ-132**; a subagent (agent_D) is diagnosing and window-testing a v24 shaping fix under
  the frozen proof). Everything else: one summit per lone green (D24's lone 148 coned), D28 closed
  (`hill_at_cap_share` 0.015), D27 closed, the fjord band against Norway unchanged (0.85 / 1.04 / 1.78), routing QA
  and integrity within noise of v6. Plates `S12_sheet_build_v6/` (`lp_v17_*.png`, `lp_v7_review_crops.png`,
  `lp_v7_fjord_review.png`). Archive top-up 5 (217 files; 4,637 files, 13.83 GB) and the registry
  **`GENERATION_REGISTRY_20260927_v1`** ran tracked at 00:12–00:13.
- **Agent D delivered at 00:50 (audit F49; plates `S12_passes_lones_v24/`):** complex 14 is a cliff, not a wall (the
  least possible maximum grade 0.42 against the frozen 0.25: the corridor is 9–20 km thick, the crest band fills its
  south half and the model cut the 10 km south approach ~490 m below its start). **Driver v24 `--pass-ramp`** (a graded
  approach floor at 0.9 × the limit, raise only, only where the proof fails; off = v23 bit-exact on the full sheet)
  proves the route on the full LP sheet with 101 cells raised and nothing else changed; every gate green. Patcher
  `make_mountain_lem_v24.py` → `l3_mountain_lem_v24.py` (sha256 778b4586…). **Chain Q6 launched 00:54
  (`c1_s12_chain_q6_v1.sh`: LP v8 = `*_20260927_v1_lp`, driver v24 with `--pass-ramp`, the Q5 tiles resumed from a
  copy in `<scratchpad>/_work_chain_q6/lp`; pub-dir `S12_sheet_build_v7/`; log `logs/chain_q6_20260927.log`; ~40 min),
  followed by a bookkeeping waiter (archive top-up 6 with catalogue day6, the registry refresh).** LP v8 is the
  candidate under ADQ-132 (a); LP v7 stays the record and the (b) candidate.
- **2026-09-27 01:13 – 08:15:** the integrator's session died during chain Q6's routing-QA step (Stage D, E, F and
  the integrity pass had completed tracked: **LP v8 Stage D ALL NINE GATES GREEN in 424 s on the resumed tiles; 13 of
  13 complexes proven; exactly 101 cells differ from LP v7 (rows 2448–2458, cols 5430–5460, max 1,206.5 m), the ramp
  and nothing else**). The chain was resumed at 08:15 (its finished steps skip; the QA, plates, sites, reviews and
  the hill-cap check rerun), the bookkeeping waiter relaunched behind it. Audit **F50** carries the result.
- **Chain Q6 DONE 08:22 (+ the plates step rerun 08:3x after a silent host crash): LP v8 = `*_20260927_v1_lp` is
  COMPLETE — the LP candidate under ADQ-132 (a): `rf1/drainage_integrity_20260927_v1_lp/lp_elev_integrity.npy`,
  plates `S12_sheet_build_v7/`.** Against LP v7: Stage D/E differ in the 101 ramp cells only; Stage F only inside the
  ramp beyond sub-millimetre shifts (its log identical); the routing QA identical; the integrity pass re-decided 429
  small breach-or-fill sites elsewhere (the largest a hollow inside a lone at y800 x5077, filled 106 m + breached
  414 m in v7, breached 520 m in v8; the gaps are within ADQ-109's ≤ 800 m barrier limit) — the flip of a marginal
  choice in `l3_drainage_integrity_v3`, now **D29**, filed with ADQ-109. Archive top-up 6 (636 files; 5,273 files, 15.91 GB; catalogue day6); registry
  **`GENERATION_REGISTRY_20260927_v2`**.
- **Where this leaves the order of work:** both rebuilt candidates (ET v7 all green; LP v7 with the complex-14
  exception, or LP v8 with the ramp once Q6 lands) await the author with batch 20 (ADQ-129…132). ET is untouched by
  v24 (the flag is off unless a proof fails; ET's five complexes pass).
- **R104 (2026-09-27 morning): ADQ-129…131 (a); the ET v7 worst-basin crops are intermountain valleys (accepted);
  then "after this round roll to all plates, no more tuning or corrections" (R104-5) — THE ROLLOUT IS ORDERED.** The
  round's contents and the order from here (`AUTHOR_RULINGS_2026-09-27_R104.md`):
  1. the per-kind dissection calibration — driver **v25** `--region-kinds` (subagent E; delivered 09:35, audit F51,
     plates `S12_region_kinds_v25/`): the pick for the rollout = hill and valley + rolling 0.35 / 50 Myr, raised
     ridge and hill + canyon and hill 0.55 / 35, plateau kinds 0.75 / 25 (set at the head of `c1_s12_rollout_v1.sh`
     as `KIND_SET`); a side effect (lones on a region followed its clock: their mean −20%) removed as **v26** (the
     lones keep v24's start and clock; W1 proof, F51) — **`scripts/l3_mountain_lem_v25.py` and `_v26.py` are built
     from their patchers (sha256 8f44fc3d… / e339b5a8…) and v26 is the rollout's driver**; the rollout runs as
     `bash c1_s12_rollout_v1.sh <slug> <tag> <scratchpad>/_work_rollout_<slug>` per sheet, ET and LP first (tag
     `20260927_v2`; LP reuses `fjord_regions_20260926_v2_lp`), then the nine others (tag `20260927_v1`), one at a
     time, each logged to `logs/rollout_<slug>_<tag>.log`;
  2. the island plateau contract — Stage C **v18** `--island-contract` (subagent F; delivered 10:35, audit F52,
     plates `S12_island_contract_v18/`; installed in `scripts/` from its patcher, sha256 431de9af…): ET 18 and LP
     149 islands built to the 10/40/50 split, levels under 3,000 m, covers 0.26–0.61; the rollout runs it with
     `--island-contract-lake-islands` (R101-3's mid-mountain lake islands) and `--island-contract-keep-fjord`
     (R94 wins on fjord cells, R104-6). Two follow-ups in flight inside the round: **Stage C v19** (a bound region
     keeps precedence over the contract on island cells — Sironia's SI-2 / SI-3) and **driver v27** (the type-3 peak
     fit: the plateau top reaches its level instead of a smooth cap at 0.92 × it — **delivered 11:10, audit F53,
     installed, sha256 223f5f23…**; the 15% headroom admits promontories only where hills already stand above the
     level, so R100-3's "seeded high hills" stay unbuilt, recorded); **R104-7 (11:20): the author accepted the
     contract on the plates and asked that 20–25% of the islands stay lower-detail, lower-relief like the v17 kind
     (Kamsanding's middle panel) → Stage C v20 `--island-contract-plain-share 0.225` (seeded per sheet over all
     bins and classes, never the authored exceptions or the mid-mountain islands; agent F, after v19) — delivered
     11:55 with v19 (audit F54): ET keeps 4 of 18 islands plain, LP 36 of 160, the plain-kept cells bit-exact with
     v17; v20 also carries `--island-contract-region-taper` (no plateau walls beside a region: Enidar), taken;**
     **THE ROLLOUT STARTED 2026-09-27 12:0x: archive top-up 7 (catalogue day7), then `c1_s12_rollout_v1.sh
     ela_tarem 20260927_v2` (Stage C v20 with all five island flags, driver v27 with the per-kind pick; log
     `logs/rollout_ela_tarem_20260927_v2.log`); LP next (`20260927_v2`), then the nine sheets (`20260927_v1`);**
     **Ela Tarëm DONE 13:43 — all nine Stage D gates green (audit F55): the rolled ET candidate is
     `rf1/drainage_integrity_20260927_v2_ela_tarem/ela_tarem_elev_integrity.npy`** (D27/D28 closed, 5 of 5 passes
     proven, 70 of 70 lones prominent, the QA within noise of v7, the island contract on 374,159 cells with 4
     islands kept plain); **LP DONE 16:42 — all nine gates green: the rolled LP candidate is
     `rf1/drainage_integrity_20260927_v2_lp/lp_elev_integrity.npy`** (13 of 13 passes proven with the ramp on complex
     14, 252 of 252 lones prominent, the Norway band 0.87 / 1.06, the QA within noise of v8, 146 island groups under
     the contract with 36 kept plain); **Kethara launched 16:43** (`logs/rollout_kethara_20260927_v1.log`), the
     first sheet with a new fjord upland (the R90-3 zone) — then Kal Torith, Arisca-Ulthwain, Sironia, Maris,
     Alturasia, Karas Guran, Kal Ushar, Polnaria;
     **THE ROLLOUT PAUSES AFTER KETHARA (the author, 21:05: "pause after this one, make sure that progress is being
     captured as overnight reboots/crashes have been common").** Kethara's Stage D (59 tiles, 75 groups; a few tiles
     of 1–2 M cells run for hours on one worker) had 28 tiles done at 21:02, the running tiles writing chunked
     `*_part.npz` checkpoints in `<scratchpad>/_work_rollout_kethara/kethara` (the scratchpad is under
     `%LOCALAPPDATA%\Temp\claude\…`, which survives a reboot). A waiter runs archive top-up 8 (the ET, LP and Kethara
     rollout tiles; catalogue `archive_catalogue_20260927_day8.json`) and the registry refresh when Kethara's chain
     prints DONE, and launches NOTHING further.
     **R104-8 (21:15): Kethara's fjords are to be carved with MORE detail than LP (the comparator), measured against the
     Norway reference; if the interior of the fjord area reads flat (D25), a second pass adds multiple levels of
     detail.** Agent G (running from 21:20) builds driver **v28** `--fjord-detail` (nested-scale seeded start relief and
     erodibility variation on the fjord upland, an optional longer fjord time; the R94 means untouched) and
     window-tests it on Kethara's fjord zone against the Norway ETOPO window and LP's fjord interior. When Kethara's
     baseline lands, its full-sheet fjord measures are read against Norway; the second pass = a Kethara-only Stage D
     refit with v28 (the fjord tiles re-roll, the rest resume) → Kethara `20260927_v2`, its fjord review beside Norway
     for the author. Nothing else runs; Kal Torith waits.
     **Agent G delivered 22:30 (audit F56; plates `S12_fjord_detail_v28/`; v28 installed, sha256 b3e3a269…): the
     flat fjord interior (D25) is the D28 mechanism on the fjord upland — the group fit's knee crushing the model's
     relief onto a cap; the fix is the peak fit for fjord groups (`peakfit=1`) plus a 50 Myr fjord time ("G5": the
     R94 means within 3%, the flat share 0.23 → 0.07, 5 km relief at Norway's level, 2× LP's fine carving); "J1"
     gives Norway's fine relief but 5–11% over the ruled heights → ADQ-133. v29 (the fjord time inside the detail set
     so only fjord tiles re-roll) delivered 23:00 and installed (sha256 f2ba5d92…): `t=50` in the detail set = G5
     bit-exact, the base signature unchanged; the dry listing on a copy of Kethara's work folder: 49 of 59 tiles
     resume (1.83 M cells, no fjord cells), 10 re-roll (5.16 M cells, 74% of the domain, all 1,794,237 fjord cells)
     — the giant tile 2 (4.0 M cells: the fjord upland and the big range system are ONE domain group under the 4-px
     grouping) re-rolls whatever the flag, so the refit's Stage D costs about as much as the baseline's (that tile
     alone runs ~6–8 h). **THE REFIT COMMAND, to run when the baseline's chain prints DONE and top-up 8 has run:**
     ```
     cp -r <scratchpad>/_work_rollout_kethara/kethara <scratchpad>/_work_rollout_kethara_v2/kethara
     ROLLOUT_DRIVER=l3_mountain_lem_v29.py ROLLOUT_EXTRA_D="--fjord-detail --fjord-detail-set rel=24:0;kvar=0;peakfit=1;t=50" \
       ROLLOUT_FIELD=uplift_field_20260927_v1_kethara ROLLOUT_FR=fjord_regions_20260927_v1_kethara \
       bash c1_s12_rollout_v2.sh kethara 20260927_v2 <scratchpad>/_work_rollout_kethara_v2 > ../logs/rollout_kethara_20260927_v2.log 2>&1
     ```
     (chain v2 = v1 + the environment overrides; the field and fjord regions are reused, not duplicated; Stage D
     resumes the 49 tiles and re-rolls the 10; then E to the plates and the fjord review beside Norway).** **The
     waiter set at 23:05 for this was STOPPED at 01:50 (28 Sep) before it launched:** Kethara's baseline (DONE 01:46,
     all nine gates green; audit F55 row; top-up 8 and the registry `GENERATION_REGISTRY_20260928_v1` done 01:49)
     showed **D28 recurring on region KE-2** ("hill and valley" at 0.35 / 50 with a 75 m headroom: the mean-fit scale
     hit its clip of 20, 42% of the region pinned on the cap). **Driver v30** (an additive lift of the group when the
     mean-fit scale would exceed 3, then the peak fit; agent E, in flight) fixes it without re-rolling KE-2's tiles;
     the refit then runs ONCE with G5 (the fjords) + v30 (KE-2): the command above with
     `ROLLOUT_DRIVER=l3_mountain_lem_v30.py`, everything else the same. **v30 delivered and installed 02:06 (audit
     F57, sha256 6e454ae5…; the KE-2 dry estimate: rel_err 0.0, 1.4% on the cap, s 0.22 of the model's dissection
     kept — the ruled peak margin bounds it); THE REFIT LAUNCHED 02:07 (28 Sep): log
     `logs/rollout_kethara_20260927_v2.log`, work `_work_rollout_kethara_v2`, followed by archive top-up 9 and the
     registry; nothing else launches.** If the refit dies mid-way, rerun the same command with
     `ROLLOUT_DRIVER=l3_mountain_lem_v30.py` (its guards skip the finished steps; Stage D resumes from
     `_work_rollout_kethara_v2/kethara`; move any `rf1/*_20260927_v2_kethara` folder without PROVENANCE.json to
     `archive/partials/` first).
     **Kethara `20260927_v2` DONE 09:14 (28 Sep) — all nine gates green (audit F55 row): the fjord interior's smooth
     share 0.245 → 0.048 (final 0.032), its relief at 2.5 / 5 / 10 km doubled to 67 / 196 / 595 m, KE-2's cap gone
     (42% → 1.4%; the mean met by v30's lift with 22% of the model's dissection kept); THE KETHARA CANDIDATE IS
     `rf1/drainage_integrity_20260927_v2_kethara/kethara_elev_integrity.npy`; plates
     `S12_rollout_v1/kethara_20260927_v2_*` (v1's as `kethara_20260927_v1_*`); bookkeeping 9 done 09:16, registry
     `GENERATION_REGISTRY_20260928_v2`.**
     **R104-9 (28 Sep morning): "Kethara and LP fjord refit look good continue to kal torith" — the rollout
     RESUMES.** A waiter (armed after the author's word) starts, when the refit's bookkeeping 9 prints DONE, the
     eight remaining sheets in order — kal_torith, arisca_ulthwain, sironia, maris, alturasia, karas_guran,
     kal_ushar, polnaria — each through chain v2 with `ROLLOUT_DRIVER=l3_mountain_lem_v30.py` (+ the G5 fjord detail
     on kal_torith and arisca_ulthwain), tag `20260927_v1`, log `logs/rollout_<slug>_20260927_v1.log`, work
     `<scratchpad>/_work_rollout_<slug>`, then an archive top-up and a registry refresh per sheet; it STOPS at the
     first sheet that does not print DONE (the integrator resumes that sheet by hand with the same command; the
     partial-folder rule applies). Per-sheet 8k renders: none — the author: "that's fine wait until stich" (the
     world-map render after the stitch, S11 §4). LP's fjords stay as rolled unless the author asks for the G5
     resume-refit (~2.5 h).
     **Kal Torith `20260927_v1` DONE 21:03 (28 Sep) — SEVEN of nine gates green (audit F55 row, F58): the at-ceiling
     share 5.1% (the growth rescale floored at 0.2 on 13 of 71 components on these 0.56 km cells — the two largest
     range systems wear ceiling caps; D30) and 5 of 40 passes unproven under the frozen proof (four by the counter-climb
     limit, one with no usable crest); KT-1 flattened by its 33 m ruled peak margin (s = 0.0073; D31); the fjord strip
     taper-bound (target mean 618 m against the ruled 2,000 → 700; interior 5-cell relief 38 m, a combed dome; D32).
     ALL RECORDED, NOT FIXED (R104-5); the questions are ADQ-134…136 (batch 21). The rolled surface:
     `rf1/drainage_integrity_20260927_v1_kal_torith/kal_torith_elev_integrity.npy`; plates
     `S12_rollout_v1/kal_torith_20260927_v1_review_crops.png` and `_fjord_review.png`; the Stage D tiles archived
     21:03 (`archive_s12_20260925/_work_rollout_kal_torith/`), registry `GENERATION_REGISTRY_20260928_v3` 21:05.
     Stage D took 11.4 h (the group tile of the fjord strip + KT-1 + the ranges, 22.2 M cells, 600 steps on one
     worker). Arisca-Ulthwain launched by the waiter at 21:05 (log `logs/rollout_arisca_ulthwain_20260927_v1.log`;
     Stage D from 21:09); its three small fjord regions will show D32 the same way — recorded when it lands.**
     **R105 (21:2x, 28 Sep) — THE SMALL-CELL CORRECTION (`AUTHOR_RULINGS_2026-09-28_R105.md`): "correct the issues found
     with kal toriths lesser variety on the smaller cells for maris and sironia … add a case in the driver that can add
     details to those smaller cells without overcarving the bigger ones like Karas Guran".** The v30 sequence waiter
     (task b5pc3smdk) was STOPPED at 21:2x by killing its loop shell only; Arisca-Ulthwain's chain (bash 9780, Stage D
     from 21:09 on v30, 57 tiles) runs on untouched; a watcher (task balfmdb0x) waits for its DONE line, runs its archive
     top-up and the registry refresh, and launches NOTHING. Driver **v31** `--small-cell-case` is being built by Agent G
     (patcher `_s12_patchers/make_mountain_lem_v31.py`; off = v30 bit-exact; on = active only where the sheet's cell
     step < 1.0 km — Kal Torith 0.71, Sironia 0.55, Maris 0.40; Kal Ushar 1.22, Alturasia 1.49, ET / Kethara / Karas
     Guran 1.76–1.78, LP 2.04, Arisca-Ulthwain 2.08 stay bit-exact): part 1 the texture-preserving envelope fit (a
     range component whose plain fit ratio is < 0.40 is fitted as a 12 km low-pass scaled to the envelope with no floor
     plus its texture at ≥ 0.40, the composite p99 solved onto the envelope; D30), part 2 the hill-kind headroom (KT-1's
     33 m ruled peak margin floored at 150 m, or e99 over plain cells — decided on the window; D31), part 3 optional
     erodibility variation on the case's tiles (0 / 0.3 / 0.5, decided on the plates). Window proofs on Kal Torith's
     tracked field (the largest range system; the KT-1 window; an ET large-cell null), plates
     `Review/overlays and ai output/S12_small_cell_v31/`, notes `<scratchpad>/agent_G/NOTES.md`.
     **Arisca-Ulthwain `20260927_v1` DONE 22:50 (28 Sep), bookkeeping 22:54 (registry `GENERATION_REGISTRY_20260928_v4`): seven of nine gates green — 2 of 7 passes unproven (complex 5 a 224 m back-climb, complex 8 no route) and lone 17 (7 px) keeping a 123 m spike; UA-4 (ruled margin 24 m) flattened like KT-1 (D31 on a large-cell sheet → ADQ-135 amended); its three compact fjord regions MET their band (D32 withdrawn for it: interior relief 412 m, Norway 1.03 / 1.22); the rolled surface `rf1/drainage_integrity_20260927_v1_arisca_ulthwain/arisca_ulthwain_elev_integrity.npy`; plates `S12_rollout_v1/arisca_ulthwain_20260927_v1_*` (audit F55 row). NOTHING launched after it (R105).**
     **v31 DELIVERED and CHECKED 23:55 (audit F59; sha256 fc9ff4e8…f339; the null proofs bit-exact incl. the full Kal
     Torith sheet flag-off and the full Ela Tarëm sheet flag-on). THE ROLLOUT RESUMED 2026-09-29 00:0x — a waiter runs
     sironia → maris → alturasia → karas_guran → kal_ushar → polnaria on v31 with `ROLLOUT_DRIVER=l3_mountain_lem_v31.py
     ROLLOUT_EXTRA_D="--small-cell-case split=pos;lo=4;rtex=1.0;acc=6"` (active on Sironia and Maris; inactive = v30
     bit-exact on the four large-cell sheets), tag `20260927_v1`, logs `logs/rollout_<slug>_20260927_v1.log`, the archive
     top-up and the registry after each, STOPPING at the first sheet without DONE (resume that sheet by hand with the same
     command; the partial-folder rule). Kal Torith's refit on v31 waits for the author (ADQ-134/135).**
     **Sironia `20260927_v1` DONE 06:22 (29 Sep), bookkeeping 06:25 (registry `GENERATION_REGISTRY_20260929_v1`): eight of nine gates green (2 of 18 passes unproven); the small-cell case ACTIVE (step 0.554) — the ranges fitted without caps (0.01% on the ceiling, fine band 0.63–0.86 of Earth; D30 closed here), the hill regions low/hummocky and SI-2a pinned 20.6% on the widened cap (D33, with ADQ-135); the rolled surface `rf1/drainage_integrity_20260927_v1_sironia/sironia_elev_integrity.npy`; plates `S12_rollout_v1/sironia_20260927_v1_review_crops.png` (F55 row). Maris launched 06:25 (Stage D from 06:38: 8 tiles, one giant group tile of ~37 M cells — a day's run).**
     **R106 (29 Sep 09:1x–09:2x; `AUTHOR_RULINGS_2026-09-29_R106.md`): ADQ-135 RESOLVED (a), point 1 accepted; THE SEAM RULE
     added; the fixes roll to the remaining plates and are RE-RUN on the finished ones keeping the compute.** Done at once: the v31
     sequence waiter's loop shell (bash 15608) was stopped (Maris's chain 48892 runs on; a watcher does its bookkeeping and
     launches nothing); Agent H builds driver **v32 `--hill-headroom`** (patcher `_s12_patchers/make_mountain_lem_v32.py`; the run
     uplift of the hill kinds by a 150 m margin, the lone surroundings excluded from the fit statistics, the symmetric fit for
     every hill-kind group; the signature change only on tiles holding hill-kind cells so range tiles resume; windows KT-1,
     SI-2a, UA-4, KE-2 + three bit-exact nulls; plates `S12_hill_headroom_v32/`; notes `<scratchpad>/agent_H/NOTES.md`);
     Agent I builds the producer **`l3_seam_grade_v1.py`** (between D and E; feature-unit seams, the extreme threshold
     calibrated on the ETOPO Colorado Plateau edges, 12% of each interior join kept sharp, the rest graded as a dissected
     escarpment; gates: extreme share ≤ 15% per sheet and class, protections bit-exact, ceiling, outlet-connected; tests on
     Sironia/Pantal, ET, LP, Kethara; plates `S12_seam_grade_v1/`; notes `<scratchpad>/agent_I/NOTES.md`).
     **R106-4 (09:3x): water-facing cliffs are not all sharp — a water-facing cliff over 50 km long gets seeded graded patches (gentle grades or canyons down to the water): ~5% of its length at 50–250 km, ~10% at 250 km+; passed to Agent I.**
     **v32 DELIVERED and CHECKED 10:3x (audit F60; `l3_mountain_lem_v32.py` sha256 21faad93…843f; nulls bit-exact incl. the
     range-only resume proof): the pick for the rollout and the refits is `--hill-headroom "margin=150;sloc=30"` (KT-1 50 m,
     KE-2 61, UA-4 111, SI-2a 37 at 5 cells; nothing pinned; the D33 share 20.6% → 0.05%); `margin=200;sloc=30` is the
     author's stronger option. The seam producer (Agent I) is still building.**
     **THE SEAM PRODUCER v1 DELIVERED and CHECKED 12:1x (audit F61; `l3_seam_grade_v1.py` sha256 4c088dff…a810): the
     plateau grading is right (Pantal north 28.7 → 18.4% extreme, south 64 → 10%; the R106-4 coast shares met); v2 ordered
     (the ramp outward with the foot's ceiling lifted, the plateau edge rounded only within w/3, coast patches at the natural
     grade, half of them canyons; range fronts at apron 0 → ADQ-137); chain v3 written (`c1_s12_rollout_v3.sh`: v32 +
     the case on small-cell sheets + the seam grade + the refit mode via ROLLOUT_FIELD / ROLLOUT_FR / ROLLOUT_TILES_FROM;
     pub-dir `S12_rollout_v2`); the remaining sheets launch on it when v2 is in.**
     **SEAM v2 CHECKED 13:5x (audit F62; `l3_seam_grade_v2.py` sha256 e7e36579…dba8): the outward ramp with the foot's
     ceiling lifted, the canyon / gentle coast patches; the island-plateau class still 0.165–0.291 → v3 ordered (the adaptive
     ramp position, keep 0.10). MEANWHILE (13:54) the four remaining sheets' Stage C + Stage D (driver v32, hill headroom
     margin=150;sloc=30) run in order under chain v3's stop-after-D mode — `ROLLOUT_STOP_AFTER_D=1 bash c1_s12_rollout_v3.sh
     <slug> 20260929_v1 <scratchpad>/_work_rollout_<slug>` for alturasia, karas_guran, kal_ushar, polnaria, logs
     `logs/rollout_<slug>_20260929_v1.log`, each sheet's tiles archived after its Stage D — in PARALLEL with Maris's v31 Stage D
     (the tracked runner's claim risk is only the seconds between a driver creating its out folder and its provenance:
     the driver writes its folder at the END). When seam v3 is in and checked: rerun the chain per sheet WITHOUT the
     stop flag (the guards skip C and D) → seam grade → E … hill cap → the report; then the refits.**
     **SEAM v3 CHECKED 14:5x — IT ROLLS (audit F63; `l3_seam_grade_v3.py` sha256 4fdf95c7…f0f7): the island-plateau
     class ≤ 0.15 on all four test sheets (Sironia 0.093, ET 0.083, LP 0.117, Kethara 0.074), every gate true; the cost —
     small plateaus beside a foot river lose their top (Enidar 1,650 → 1,100 m) — is ADQ-138 for the author. A CONTINUATION
     waiter takes each of the four remaining sheets from its `STAGE D DONE` line through the chain again without the stop
     flag (seam grade → E → F → integrity → QA → plates → review → hill cap; log appended) and refreshes the registry; a
     REFIT waiter then runs the finished sheets on chain v3's refit mode after the four sheets' Stage D sequence completes
     (ela_tarem, arisca_ulthwain, lp, sironia, kethara, kal_torith; Maris by hand when its v31 run is done):
     `ROLLOUT_FIELD=<field> ROLLOUT_FR=<fjord regions> ROLLOUT_TILES_FROM=<archive>/_work_rollout_<slug>/<slug>
     ROLLOUT_EXTRA_D="--fjord-detail --fjord-detail-set rel=24:0;kvar=0;peakfit=1;t=50" (kethara, kal_torith, arisca_ulthwain
     only) bash c1_s12_rollout_v3.sh <slug> 20260929_r1 <scratchpad>/_work_refit_<slug>`, then the archive top-up and the
     registry. The rolled generations stay as the record; the refits are the `20260929_r1` tags.**
     **R106-5 (15:0x): MARIS's v31 run STOPPED (`taskkill /T` on its chain root 48892; 8.5 h on the ~90 M-cell finer-axis
     tile without a checkpoint; no Stage D folder was written) and RERUN ONCE on chain v3m (`c1_s12_rollout_v3m.sh` = v3 +
     `ROLLOUT_ISO`) with `--iso-mode coarse` (0.63 km isotropic) — driver v32 + the small-cell case + seam v3 → the plates, tag
     `20260929_v1`, the v1 field reused, work `_work_rollout_maris_c`, log `logs/rollout_maris_20260929_v1.log`, its own
     waiter archiving and registering it. Maris needs no refit afterwards.**
     **R106-6 (17:45): KAL USHAR ALSO COARSE ("a border case on feature scale"): the three waiter loops (C+D, continuation,
     refits) were stopped — Karas Guran's Stage D chain (bash 27848, from 16:59) runs on — and ONE orchestrator replaces them:
     (1) waits for `STAGE D DONE (karas_guran, 20260929_v1)`, archives, continues it on chain v3 (seam → plates), registry;
     (2) `ROLLOUT_ISO=coarse bash c1_s12_rollout_v3m.sh kal_ushar 20260929_v1 …` then `ROLLOUT_ISO=fine … polnaria …`, each
     with bookkeeping; (3) the six refits as listed above. Maris runs beside it on v3m coarse (from 17:44). Alturasia
     `20260929_v1` DONE 17:14 — the first sheet through v32 + seam v3 (audit F55 row to follow).**
     **21:0x, 29 Sep — STATE:** Karas Guran `20260929_v1` DONE 18:52 and Kal Ushar `20260929_v1` DONE 20:32 (coarse axis,
     R106-6): BOTH ALL NINE GATES GREEN with the seam grade's gates true (F55 rows). Polnaria FAILED at Stage C (no azeq geometry
     in the S12 producers — audit F64; Agent J builds the Polnaria set: `cearoi_sheet_geom_v1` + new producer versions + chain
     v4). Maris's `--iso-mode coarse` run was STOPPED at 20:5x: the driver never resamples a tile whose E-W cell is the coarser
     axis (fiso 0.40), so the run was the fine run again (F64; Agent H2 builds driver v33 with the inverse resample; Maris then
     rolls once on v33 coarse: `ROLLOUT_ISO=coarse ROLLOUT_FIELD=uplift_field_20260927_v1_maris ROLLOUT_DRIVER=l3_mountain_lem_v33.py
     bash c1_s12_rollout_v3m.sh maris 20260929_v1 <scratchpad>/_work_rollout_maris_c2`). THE REFITS RUN NOW (task bzgjegobw:
     ela_tarem → arisca_ulthwain → lp → sironia → kethara → kal_torith, tag `20260929_r1`, logs `logs/refit_<slug>_20260929_r1.log`,
     each archived and registered; stops at the first failure). Plates of the R106 sheets: `S12_rollout_v2/`.**
     **23:0x, 29 Sep:** driver **v33** delivered and checked (F65: the inverse resample for E-W-coarser tiles + the Windows
     handle fix in the resume paths; bit-exact with v32 elsewhere). **Maris launched 22:53 on v33 coarse** (chain v3m, work
     `_work_rollout_maris_c2`, ~12 h for the 15.8 M-cell giant tile). The refits: **Ela Tarëm `20260929_r1` DONE 21:14 (all nine
     green) and Arisca-Ulthwain `20260929_r1` DONE 22:46 (eight of nine)** — both candidates now (F55 rows); LP's refit runs on
     v32 (from 22:46); a waiter then runs Sironia, Kethara and Kal Torith on **v33** (`ROLLOUT_DRIVER=l3_mountain_lem_v33.py`)
     and reruns LP on v33 if its v32 run fails. Agent J builds the Polnaria set (F64). Plates `S12_rollout_v2/`.**
     **23:3x, 29 Sep — THE POLNARIA SET (audit F66): `cearoi_s12_sheet_geom_v1` + Stage C v21, driver v34, seam v4, glacial v3,
     plains v7, integrity v4, QA v3, plates v4, review v2, hill cap v4 (every patcher `--check` identical; each bit-exact with its
     predecessor on Alturasia / Kal Torith); **chain v4 = `c1_s12_rollout_v4.sh`** (v3m + the names). **Polnaria launched 23:3x on
     chain v4** (`20260929_v1`; log `logs/rollout_polnaria_20260929_v1.log`; work `_work_rollout_polnaria2`; ~1 h Stage D at 14
     workers, then the rest; its own waiter archives and registers it). D34: Polnaria's range circles survive as margin class
     (ring ridges, smooth shelves) — with ADQ-137. From here every NEW run uses chain v4; the running refits (LP on v32, then
     Sironia / Kethara / Kal Torith on v33) and Maris (v33) keep their v3 / v3m producers, bit-exact with v4's on those sheets.
     **After all eleven: the stitch (Stage H / I) and the world-map render; Polnaria's 20% polar reduction (R6 / R8) is applied
     there, not in the sheet chain.**
     **01:1x, 30 Sep — POLNARIA `20260929_v1` DONE 00:58 (eight of nine; the seam and glacial gates true; D34 noted) — ALL ELEVEN
     SHEETS HAVE A ROLLED SURFACE except Maris (running on v33 coarse: its giant tile passed step 50 at 00:04, ~14 h for 600 →
     done ~13:00). LP `20260929_r1` DONE 00:28 (ALL NINE GREEN; its candidate is now the `_r1` array). Sironia's refit launched
     00:41 on v33 (2 of 3 tiles re-roll, ~6 h), then Kethara (~7 h) and Kal Torith (~11.5 h) — the refit waiter (task bu7jvskxk),
     each archived and registered. THEN: every sheet's candidate is its latest tag (ET / AU / LP `20260929_r1`; Alturasia, Karas
     Guran, Kal Ushar, Polnaria, Maris `20260929_v1`; Sironia / Kethara / Kal Torith `20260929_r1` when in) → the stitch (Stage H / I)
     with Polnaria's 20% polar reduction (R6 / R8) → the world-map render (ADQ-57).**
     **12:5x, 30 Sep — MARIS `20260929_v1` DONE 12:31 (seven of nine: 4 passes and lone 66's spike; the case and v32 in; the
     giant tile 13.1 h at the coarser axis) and SIRONIA `20260929_r1` DONE 09:34 (eight of nine; D33's pinning gone). Kethara's refit
     runs (from 09:45, ~7 h), then Kal Torith's (~11.5 h). Candidates now: ET / AU / LP / Sironia `20260929_r1`; Alturasia, Karas
     Guran, Kal Ushar, Polnaria, Maris `20260929_v1`; Kethara and Kal Torith `20260927_v2` / `_v1` until their `_r1` land.**
     **21:4x, 30 Sep — KETHARA `20260929_r1` DONE 17:51 (ALL NINE GREEN; KE-2 90 m of relief, the G5 fjords kept) — its candidate
     now. KAL TORITH's refit runs from 18:02 (v33 + the case + G5; its group tile re-rolls; step 150 of 600 at 21:10, ~63 min per 50
     → done ~07:00, plates ~07:30, 1 Oct). Then all eleven candidates are final and the stitch (Stage H / I) follows.**
     **06:1x, 1 Oct — ALL ELEVEN SHEETS ROLLED (audit F67: the candidate table). Kal Torith `20260929_r1` DONE 06:12 (eight of
     nine; the caps gone — D30 closed; KT-1 48 m of relief; its fjord review resumed by hand after a transient exit 127). NEXT: the
     stitch (Stage H world islands + Stage I assembly) with Polnaria's 20% polar reduction, then the world-map render (ADQ-57).**
     **06:2x: STAGE H STARTED as a PROPOSAL (Agent K; R85-1: each world island's interior is a plate for the author's correction
     BEFORE any heights): the six bodies (Titha, Mon Alar = W-ISL-05, W-ISL-02/03/04/06) identified on the world art, a native
     1 km/px sheet design per body, the coastline treatment, the interior layouts by the hotspot-age recipe (Titha as authored),
     plates `S12_world_islands_H/`, dossier `<scratchpad>/agent_K/STAGE_H_PROPOSAL.md`, the questions as ADQ-139…. Nothing is
     built until the author answers.**
     **1 Oct, evening — R114 (batch 27 answered) + R114-10, THE BATHYMETRY HANDOFF: the order is (1) the BASE STITCH (Agent N, building per
     `ChatGPT/world_stitch_instructions_20260925/WORLD_STITCH_INSTRUCTIONS.md`: the 65 km grid, the fine-master 93,368 × 43,766 land / water
     layers, the 32k grid, manifests / contracts / tile ledger; first the four clip-coast completions incl. Larens Island), (2) DETAILED
     BATHYMETRY (`ChatGPT/bathymetry_creation_instructions_20260925/`; Worker B1 prepares the input manifest, protection atlas, goal register,
     province registry, reef ledger, reference catalogue, pilot plan + pre-flight and the worker-package plan), (3) the marine acceptance
     report, (4) the MEDIUM terrain / hydrology update (`ChatGPT/s12v2 audit/medium_handoff_v1/`, which also governs the PROCESS: worker
     packages, an independent reviewer, a single integrator), then the final assembly and the 32k release + images (R114-3).**
     **1 Oct, ~20:30 — F87 (the pre-flight run; findings) and THE BATHYMETRY + MEDIUM HANDOFF
     `CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md` (the author: other agents run the bathymetry and the fine land tuning
     feedback run; the hand-over point is the first real marine recipe).**
     **1 Oct, late evening — R116 (`AUTHOR_RULINGS_2026-10-01_R116.md`): batch 29 answered — B3 in 12–35°N; B10 exact −11,500 m;
     reef widths 4 / 10 / 18 km varying with warmth, depth, island size and type (a width model, on a plate first); LP's R13 fjords
     OPENED (a mouth-cut producer + a delta stitch of the LP tiles; the sill a bathymetry contract); LP-ISL-141 accepted.**
     **1 Oct, late evening — THE BASE STITCH (F86): Agent N's design installed (16 files, sha256 verified); a Sonnet RUNNER executes
     `<scratchpad>/agent_N/RUNBOOK_stageI_v1.md` as TAG `20261001_b1` (log `logs/stageI_20261001_b1.log`; report
     `<scratchpad>/runner_stageI/REPORT_stageI_20261001_b1.md`); then an independent Sonnet CHECKER (§8). On a crash: the chain
     resumes by rerunning the same STAGEI_STOP_AFTER stage (master / map tiles resume by dependency digest; a finalize interrupted
     half-way is a STOP). The bathymetry pre-flight runner works beside it (scratch only). Batch 29 now ADQ-178…182.**
     **1 Oct, late evening — R115 (batch 28 answered; R115-4: Opus designs, SONNET agents run compute and checks from runbooks) and
     the BATHYMETRY FRONT v2 (F85): Worker B1 fixed R1's 13 defects; the D37 QA fix `c1_terrain_routing_qa_v4` waits for its
     continent proof (runbook R-1); `RUNBOOK_bathymetry_preflight_v1.md` goes to a Sonnet runner (scratch only, on Agent N's 2 km
     prototype as the stand-in) then a Sonnet checker; `SPEC_trench_rerealization_v1.md` (bed v9) waits for batch 29
     (ADQ-178…180). The base stitch (Agent N) is still being designed; its runbook goes to a Sonnet runner next.**
     **1 Oct, evening: STAGE I PROPOSAL IN (F82; dossier `CEAROI_S12_STAGE_I_PROPOSAL_2026-10-01.md`; plates `S12_stitch_v2/`):
     batch 27 (ADQ-164…174). CORRECTION: the polar rules (R6 / R8 / R15) are ALREADY in every sheet since heights v13 —
     the lines saying "applied at the stitch" are wrong; the stitch verifies only (ADQ-164). The tracked Stage I chain waits
     for batch 27.**
     **1 Oct, 15:14: STAGE H DONE (F81) — the world islands' rolled surface `rf1/drainage_integrity_20261001_v2_farhold_group`. NEXT: Stage I.**
     **1 Oct, 15:02: THE THREE-ISLAND REBUILD LANDED (F80) — the FINAL CANDIDATE TABLE is in F80. Stage H's tracked run started.**
     **1 Oct, R113 (ADQ-163 accepted): a waiter runs `c1_stageH_chain_v3.sh 20261001_v2 <scratchpad>/_work_stageH_v2` (log
     `logs/stageH_farhold_group_20261001_v2.log`) when the rebuild prints ISLAND REBUILD COMPLETE, then the archive and registry.**
     **1 Oct, 13:3x: THE THREE-ISLAND REBUILD LAUNCHED (F79): `c1_s12_island_rebuild_r2_v1.sh` — inventory v3, Stage C v22 (pinned),
     chain v6 on KG / KE with driver v36's tile plan (tag `20261001_r2`), Kal Torith spike + collapse (`20261001_c2`; pin B = its
     candidate field). Preservation gap closed: Kethara / Sironia refit finals archived as `_work_refit_<slug>__final_20261001`.
     Stage H v5 installed; `c1_stageH_chain_v3.sh` runs tracked after ADQ-163.**
     **1 Oct, R112 (batch 26): the rift raise; glacial v5 (no ice below ~2,500–3,000 m, natural cirques / troughs); the radial
     canyon islands W-ISL-02 / 03 / 06 more varied and natural (field v3 / spec v3) — Agent K, then the tracked Stage H chain v2.**
     **1 Oct, afternoon: STAGE H v4 installed (F78): the post-D chain runs on farhold_group in scratch (geometry by the data generation
     `rf1/c1/refit_drymatched_20260918/farhold_group/`; L8; the h13/h14 stand-ins; districts v11 + loader v2; glacial v4, plains v8,
     integrity v5, plates v5, hill cap v5; field v2's seam-unit fix); `c1_stageH_chain_v2.sh` is the full Stage H chain. Batch 26
     (ADQ-161 the R111 plan; ADQ-162 the young shield's glaciation) gates the tracked run.**
     **1 Oct, R111 (ADQ-160): Titha gains 2–3 rift zones + a second smaller shield with a ridgeline → layout spec v2 (Agent K, with the
     post-D enablement); the Stage H `20261001_v1` run through D (all green, 11:00) is the record; the R111 plan reruns outline → D.**
     **1 Oct: STAGE H v3 installed (F75): outline v2 (core v4 feather ADOPTED; the V inlet; the bays), layout v1, field v1, spec v1,
     chain `c1_stageH_chain_v1.sh` (Stage D on driver v36 = Agent M's v35 tile plan + Agent K's geometry). Tracked run through Stage D:
     tag `20261001_v1`, log `logs/stageH_farhold_group_20261001_v1.log`. Agent K builds the post-D enablement + Stage H chain v2.
     ADQ-160 (Titha's smooth shield) to the author.**
     **1 Oct, R110 (ADQ-159): spikes flattened and graded — `l3_spike_grade_v1` + CHAIN v6 (`c1_s12_rollout_v6.sh`); after the
     c1 collapse sequence a waiter (task: SPIKE+COLLAPSE) runs ET / LP / AU / Alturasia on v6 → `20261001_c2`; KG / KE / KT on v6 with
     Agent M's rebuild (→ `20261001_r2`). The FINAL CANDIDATES then: ET / LP / AU / Alturasia `_c2`; KU / Maris `_c1`; KG / KE / KT
     `_r2`; Sironia `20260929_r1`; Polnaria `20260929_v1`.**
     **1 Oct, R109 (`AUTHOR_RULINGS_2026-10-01_R109.md`): batch 25 answered — Titha's V a bay with a narrow inlet; reef rule A; the
     reef types + some Solis barrier reef; the completed coasts with a few inward bays. Passed to Agent K (Stage H v3, running).**
     **1 Oct, 10:07: the COLLAPSE (F72): `l3_sea_cliff_collapse_v1` + the gate `c1_sea_cliff_check_v2` + CHAIN v5 (`c1_s12_rollout_v5.sh`:
     the collapse after Stage F, `ROLLOUT_UPSTREAM_TAG`, `ROLLOUT_INVENTORY`, plates to `S12_rollout_v3`). The collapse-only refits run
     (task botmkp7tz: ela_tarem → lp → arisca_ulthwain → alturasia → kal_ushar → maris, tag `20261001_c1`; each:
     `ROLLOUT_FIELD=<field> [ROLLOUT_FR=<fjord regions>] ROLLOUT_UPSTREAM_TAG=<candidate tag> bash c1_s12_rollout_v5.sh <slug> 20261001_c1
     <scratchpad>/_work_collapse_<slug>`). Karas Guran / Kethara / Kal Torith wait for Agent M (R108-4 rebuild + the collapse, one refit).
     D36 (an Ela Tarëm one-cell spike) → ADQ-159.**
     **1 Oct, evening: R108 (`AUTHOR_RULINGS_2026-10-01_R108.md`): the cliff COLLAPSE on nine sheets; canon land 155.29 M sq mi = 28.96% (lakes counted, as R44 — F70's 28.3% was dry land only); Eversummer (gazetteer v4); the three islands rebuilt. Stage H v2 in (F71; the group frame 3,296 × 2,304; the adapter v2; the outline producer; the completions; the reefs; the world-island areas 941,393 sq mi) → batch 25 (ADQ-155…158). Agents L (the collapse producer) and M (the three-island rebuild) build; chain v5 follows.**
     **1 Oct, later: ADQ-148 ANSWERED — the GROUP FRAME (R107-10). The islands remeasured (`rf1/island_areas_20261001_v2`, F70; D35: the
     inventory's areas were wrong on six rotated sheets) and the 1,100 m check (`rf1/sea_cliff_check_20261001_v1`: 9 of 11 sheets
     exceed it at the cell scale) → batch 24, ADQ-151…154. Agent K builds the frame-agnostic Stage H parts on the group frame.**
     **1 Oct, R107 (`AUTHOR_RULINGS_2026-10-01_R107.md`): batch 23 answered except ADQ-148 (frames: the author asked for the pros and
     cons). New world constant: sea cliffs ≤ 1,100 m. Reefs on the tropical chains (proposal first). Agent K continues (ADQ-140 completions,
     reefs, adapter v2, outline producer, world-island areas). The island areas remeasured (`c1_island_areas_v1` →
     `rf1/island_areas_20261001_v1`) and the 1,100 m check (`c1_sea_cliff_check_v1` → `rf1/sea_cliff_check_20261001_v1`) run tracked.**
     **07:1x, 1 Oct: the STAGE H PROPOSAL IS IN (audit F68; `CEAROI_S12_STAGE_H_PROPOSAL_2026-10-01.md`; plates `S12_world_islands_H/`):
     batch 23 = ADQ-139…150 in the queue. Nothing runs until the author answers; then the Stage H build (the adapter v2, the per-slug
     inputs, Stages C–G on the island frame(s), native L8) and the stitch v2 (Stage I).**
     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31 (its watcher: archive + registry) → v32 and the seam producer
     checked by the integrator (audit F60/F61), the chain v3 written (`c1_s12_rollout_v3.sh`: C → [fjord] → D v32 (+ the case
     on small-cell sheets) → seam grade → E → F → integrity → QA → plates → review → [fjord review] → hill cap) and the refit
     chain (`c1_s12_refit_v1.sh <slug> <src_gen> <new_gen>`: copy the archived tiles to a fresh work folder → D v32 resumes,
     only the hill-kind tiles re-run → seam grade → E … hill cap) → the four remaining sheets on chain v3 (Alturasia, Karas
     Guran, Kal Ushar, Polnaria) → the seven finished sheets refit (ET, LP, Kethara, Kal Torith (~11.5 h: its group tile),
     Arisca-Ulthwain, Sironia, Maris) → the stitch. One tracked run at a time; each sheet reported with its plates.
     *(The older order below stands as the record of the v30/v31 sequence.)*
     **THE ORDER FROM HERE:** AU finishes on v30 → (v31 installed, its window proofs checked by the integrator, audit F59)
     → Sironia and Maris on v31 with the case (`ROLLOUT_DRIVER=l3_mountain_lem_v31.py ROLLOUT_EXTRA_D="--small-cell-case"`
     — they have no fjord regions, so no fjord-detail pair) → Alturasia, Karas Guran, Kal Ushar, Polnaria on v31 with the
     flag (inactive on their cells = v30 bit-exact; the report's `small_cell_case_v31` shows the step and the decision)
     → the stitch. Kal Torith's refit on v31 (~11.5 h) only on the author's word (ADQ-134/135). Each sheet by hand:
     `ROLLOUT_DRIVER=l3_mountain_lem_v31.py ROLLOUT_EXTRA_D="--small-cell-case" bash c1_s12_rollout_v2.sh <slug> 20260927_v1
     <scratchpad>/_work_rollout_<slug> > ../logs/rollout_<slug>_20260927_v1.log 2>&1`, then the two bookkeeping commands
     (the archive top-up, the registry) — one tracked run at a time; never while another chain runs.
     **HOW TO RESUME after a reboot or crash:** (1) if Kethara's chain died mid-Stage D: move any `rf1/*_20260927_v1_kethara`
     folder WITHOUT a PROVENANCE.json to `intermediates/archive_s12_20260925/partials/`, then rerun
     `bash c1_s12_rollout_v1.sh kethara 20260927_v1 <scratchpad>/_work_rollout_kethara` — the fjord regions and Stage C
     are skipped by their guards and Stage D resumes from the tile checkpoints (the done tiles and the `_part`
     checkpoints; never point `--work` at the archive — copy the tiles back to a fresh scratch folder if the scratchpad
     is gone: `intermediates/archive_s12_20260925/_work_rollout_kethara/` after top-up 8); (2) if the waiter never ran
     (no `BOOKKEEPING 8 DONE` in the task output): run the two tracked commands by hand (the archive top-up with the
     day-8 catalogue, then `c1_generation_registry_v5.py`); (3) the next sheets, when the author says go, one at a
     time: `bash c1_s12_rollout_v1.sh kal_torith 20260927_v1 <scratchpad>/_work_rollout_kal_torith`, then
     arisca_ulthwain, sironia, maris, alturasia, karas_guran, kal_ushar, polnaria, each ~2–6 h (Stage D scales with the
     largest range group's tile), each recorded in audit F55 and its review crops copied to `S12_rollout_v1/`.
  3. the other sheets' fjord regions by `c1_fjord_regions_v3` with LP's parameters, as the producer gives them —
     dry-run 08:42: Kethara by its confirmed R90-3 zone (`fjord_zone_20260925_v1_kethara`, terrain-weighted centre),
     Kal Torith (853,000 km², N–S) and the south of Arisca-Ulthwain (three regions, 127,000–254,000 km²) by their
     D15 districts; **Sironia and Maris have no D15 blocks and no confirmed extent → no fjord upland** (a targeted
     refit later if the author marks them); the generic chain `scripts/c1_s12_rollout_v1.sh <slug> <tag> <work>`
     (written 08:50; the Stage C/driver names, the island inventory, the regions file and the calibration pick are
     set once at its head) carries all of this per sheet;
  4. ADQ-132 taken as (a) (LP v8's ramp) unless the author says (b);
  5. the ET/LP fields regenerated (Stage C v18), the ET/LP Stage D rerun on v25 (fresh tiles), then the nine sheets
     one at a time by a generic rollout chain (Stage C → fjord regions → D → E → F → integrity → QA → plates → review
     → hill-cap check), ~2.5 h per large sheet; defects found on the rolled sheets are recorded, not fixed.
  Not in the round: the family-roughness amplitude, D22, D25, D29, the Stage C peak-margin floor, the pass apron's
  texture — listed limits.
- **R104-6 (09:50): "when you carve the fjords, make sure to give them character similar to the norway reference,
  other than that all looks good. proceed."** The calibration pick and the island contract in flight are accepted;
  the rollout proceeds. Checked for the new fjord sheets: Stage E's ice sources are the fjord/old-glaciated district
  FAMILIES (8, 17) plus the snowline proxy from each sheet's `l8_routing_20260924_v16_p2d_<slug>` (present for all
  eleven; the R33-1 overlay is LP-only and skipped elsewhere), so the U-troughs reach the coast on Kethara, Kal Torith
  and AU-south exactly as on LP, with the same Norway-calibrated parameters (fjord T 35 Myr; troughs w0 2 / wmax 5 km,
  g0 200 / gmax 1,000 m, rcap 0.5); Kethara's upland takes the R90-3 zone (1.72 M px, 5.39 M km²) and its troughs the
  D15 family (2.01 M px) — the same extent within 15%; each fjord sheet gets the R94 fjord review plate beside Norway
  (the chain's `plates_fjord_review_v1` step, LP's transects only on LP). Then the island plateau contract (Stage C), the canyon edge rule, KE-1, D22/D16/D25,
  the family calibrations, the fjord regions of the other sheets, the nine-sheet rollout (§11's estimate stands: the
  rollout's Stage D is now ~2 h per large sheet at 14 workers on fresh tiles), H, I.
  New questions for the author: **batch 20, ADQ-129…131** (`AUTHOR_DECISION_QUEUE.md`) — none blocks the rerun.
- *To watch on the rerun (ET v6 against v5, otherwise unremarkable):* the fine texture of the RANGES against Earth
  slipped a little with the fresh v20 tiles — the 2–6 km band on the alps window 0.74 → 0.64 of Earth, the Himalaya
  front 0.37 → 0.31, the 6–15 km band 0.82 → 0.73 / 0.59 → 0.50; the Andes and Allegheny windows unchanged; the range
  mean 2,417 → 2,381 m (record 2,975). The pass saddles hold rims and release approaches inside the ranges (the tiles
  re-rolled), which is the likely cause; v7 should land near v6 here. If the band keeps slipping, F32's `--family-rough`
  amplitude is the lever (not a v22 change).

## 11. The distance to the full rollout and the stitch (the author's question, 2026-09-26 15:40)

**Measured basis for the compute:** Stage D (the landscape model) is the cost. ET v4's Stage D took 2,049 s on a
2.35 M-cell mountain domain with 8 workers (about 15 min per million domain cells); LP's took about 1 h 50 min on a
domain of about 7.5 M cells (4.1 M mountain + 2.4 M fjord upland + 0.9 M lone clusters + islands, 14 workers, one
crash and resume). The other nine sheets' mountain-class domains (classes 4, 5, 6, 11; the partitions of record):
Maris 8.96 M cells (0.26 × 0.63 km cells), Alturëasia 5.93 M, Kal Torith 4.60 M, Karas Guran 4.26 M, Sironia 4.14 M,
Arisca-Ulthwain 3.13 M, Kal Ushar 2.25 M, Kethara 2.00 M, Polnaria 1.84 M — 37 M in all, before the R94 fjord uplands
(five of these sheets), the R100-2 regions (all of them) and the R98 islands are added, which took LP from 4.1 M to
about 7.5 M. Planning figure: 45–55 M domain cells across the nine sheets, about 12–15 h of Stage D, plus Stages E to
the plates at 30–40 min per sheet: **about 18–20 h of sequential compute for the nine-sheet rollout**, one chain at a
time (the tracked runner forbids overlap), on a host that crashes at random (each chain gets three passes).

**What stands between here and the rollout (the order R100-7 / the direction §10), with the state at 15:40:**

| step | state | what remains | cost |
|---|---|---|---|
| D27 refit | DONE (ET v5, LP v6) | — | — |
| the region-aware Stage C (v16) and the height rule | built; ET join proven; the regional envelope chosen (R102-1); the all-sheet bindings and the LP field in progress (Agent C) | tracked ET/LP fields; per-sheet kind mapping | hours (today) |
| passes and lone peaks (driver v19 → v20) | v19 built and proven on ET; v20 for the LP wind gaps in progress (Agent A) | re-proof on both windows | hours (today) |
| the island plateau contract (ADQ-111 / R100-3) | conventions confirmed; the inventory made; **the Stage C island recipe (blocks, envelope classes, hills above, union cover before/after erosion) NOT built** | a new Stage C island block with a null path; window proofs on a busy, a medium, a low and a massive island; the cover rule frozen | one session of design + proofs |
| the canyon edge rule (R100-1) and KE-1 | not started | a Stage C/F edge treatment; a lone-led apron rule | half a session |
| D22 (enclosed margins), D16 (deep basins), D25 (fjord remnants) | open, diagnosed | a longitudinal-valley mechanism (Stage C+D); an outlet-preserving rescale (Stage D); a textured pre-carve fjord plateau (Stage D) | one session |
| the uncalibrated families (D14: dissected, volcanic, trellis, rift/plateau) | open | window calibrations against the ETOPO anchors before the sheets that carry them are built (KT, Maris, Sironia = old glaciated; KG = rift shoulders; AU = collision + hinterland; volcanic arcs on AL, LP, KG) | half a session |
| **the ET and LP rebuild as complete candidates** (v16 fields, v20) and the author's review | pre-flighted below | full chains, fresh tiles | about 1 h (ET) + 2.5 h (LP) of compute, then the review |
| the rollout prerequisites per sheet | fjord regions exist only for LP; Sironia's and Maris's fjord extents still need the author's word on a regions plate (R95 standing); the cliff shares and KG's two super rivers are chain arguments; bindings exist for every sheet | `c1_fjord_regions_v1` on Kethara, Kal Torith, Maris, Arisca-Ulthwain (+ Sironia after the confirm); the regions plate for the author | half a session |
| **the nine-sheet rollout** | not started | one chain per sheet, in the order that proves new families first (a smaller old-glaciated sheet before Maris); review plates and the author's sign-off per sheet | 18–20 h of compute over 2–4 sessions |
| stage H: the world-island sheets (Titha, Mon Alar, W-ISL-02/03/04/06) | not started | a producer for heights on the world grid with Titha's authored geology | half a session |
| stage I: the stitch and L8 rerouting | the stitch producer exists (`world_stitch_20260921_v1`, S9) and the L8 chain exists | re-stitch the eleven v17 sheets + H with the shoreline feather; connectivity ledger; the L8 rerun on the stitched world | one session; L8 hours of compute |

**In sessions of today's size: roughly 3 more before the rollout can begin, 2–4 for the rollout itself, 1–2 for H and
the stitch — about 6–9, with 30–40 h of mostly sequential compute inside them.** The two variables that move this
most: the island recipe's design (the largest untouched piece) and the author's sign-off cadence per sheet.
"Final detail resolution" is the native sheet grid the candidates already carry (the fine axis at 0.5–2.3 km per
cell); no further resolution step is planned before the stitch — the 32,768 × 15,360 world map (S11 §4) is a render
of the stitched result, not a re-carve.

**Adjustment after the night (2026-09-27 00:30).** One of the "3 more" sessions is spent: the rebuild ran twice
(the first run found D28 and the cone faults; the second, on driver v23, produced ET v7 all green and LP v7 with one
pass exception). What remains before the rollout can begin: ADQ-132's shaping fix if the author takes (a) (an LP
Stage D refit, ~2.5 h), the island plateau contract in Stage C (ADQ-111, the largest piece), the canyon edge rule
(ADQ-106), KE-1, D22/D16/D25, the family calibration lever (the fine band slipped to 0.62 / 0.30 of Earth on ET's
alps and Himalaya windows), the fjord regions of the other sheets (Sironia and Maris extents need the author) — about
2 sessions. The rollout's compute is now measured: Stage D on fresh tiles is ~2 h per large sheet at 14 workers (ET
7,341 s; LP 5,795 s) plus ~30 min for Stages E to the plates, so the nine sheets are ~20 h of sequential compute (§11's
18–20 h estimate stands). Total from here: **about 5–8 sessions**.

## 9. The author's words in this line

No new verbatim words entered this repository this session: the author's answers were given in the ChatGPT review
conversation and pasted as the direction document, which is preserved with its evidence in
`ChatGPT/terrain_direction_20260926/` and recorded in substance in R100. The direction's own caveat stands: it "does
not claim a terrain rebuild or candidate sign-off".
