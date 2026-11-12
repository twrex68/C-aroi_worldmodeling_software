**12 November author correction - district carvers, not Earth-terrain mosaics.** The 7,774 km2 area and single-use coverage gate belong to the fitting/reproduction test for erosion, carving, stitching, smoothing and preservation. Current collection serves district/subdistrict carvers that generate new terrain types without exact copy/paste mosaics. EACH bank needs 7-15 distinct regional examples, EACH 1,000-5,000 km2, at least 10,000 km2 total and at least three continents where possible. Prefer more high-quality examples within the band; do not weaken quality to meet totals. Samples must show complexity and neighboring-terrain transitions. Record genuine continental feasibility limitations. Source area does not cap generated area. Existing smaller evidence, masks and tests remain preserved, but their old acceptance does not certify these new sample requirements. Stop treating the A1 rigid-placement deficit as a generator-collection blocker. This supersedes earlier per-composition-unit bank sizing for generation. Full author wording and implementation: ChatGPT/world_model/DISTRICT_REFERENCE_GOALS_2026-11-12.md. No new acquisition, footprint, terrain or resource increase is inferred from this policy-record update.

# Terrain category splits and assembly rulings, 9 November 2026

This record carries the author's confirmations for the terrain reference assembly brief (`TERRAIN_REFERENCE_ASSEMBLY_BRIEF_2026-11-09.md`, section 1 item 7: "Category splits need the author"). It records what the author confirmed, verbatim where the author wrote words, and what is still a proposal. Section 5 records the later roster approvals for discovery/acquisition under the standing envelope; qualification and terrain acceptance remain separate.

Root files (AGENTS.md, the decision queue, the manifest) are integrator-only. The 9 November integration carries the decisions below into those records; this document remains their source.

## 1. Author statements and answers, 9 November (this session)

**1a. Mountain split, verbatim:** "mountain should be split into districts for andean, collision, alpine, himilayan, appalachian/eroded, and then subdistricts of uplands, collision front, hinterland, glaciated massifs, eroded inter mountain terrain, mountain valley, mountain plateau."

**1b. Four confirmations (the author chose the recommended option on each):**

| Question | Author's answer | Effect |
|---|---|---|
| How the 7-15 banks attach to the mountain families and subdistricts | **Per occurring pair** | Each family carries only the subdistricts it naturally has; each family-subdistrict pair is its own module with its own 7-15 bank. The pairing table (section 3) is proposed for the author's check. |
| Fjord coast split | **Confirm E1, E2, E3** | Three fjord categories, each with its own bank and module (section 4). |
| Andean, Himalayan and other bare-earth gaps | **Fine DSM above treeline** | Fine stereo surface models are admitted ONLY over unvegetated rock and ice (NASA High Mountain Asia 8 m, ArcticDEM and REMA 2 m and comparable), with vegetation masks and per-example DSM qualification. Bare earth stays required everywhere else. This is an explicit, bounded exception to brief section 5's "no DSM substituted where bare earth is required". |
| Bank sizing against district instances | **Per composition unit** | As in LP-E024: a category bank must comfortably exceed the largest single composition unit it serves, single use per source within a unit; reuse across units is permitted through gradient adaptation (never transplantation). |

**1c. Island instructions and answers (later the same session):** verbatim, "Ensure there is an island class roster of terrain for huge, large, medium and small islands, divided based on latitude and formation type, again with 7-15 examples in each" and "vancouver island, england, scotland, new zealand, hawaii, madagascar, iceland, and greenland are must includes in the list". Answers: banks per size x latitude band with formation per example (sub-banks where 7+ exist); tropical huge and large islands fed by "tropical dsm plus analogue build to provide largest cross set of data for generation" (verbatim); islets fold into the small class; low Arctic tundra counts as unvegetated under the DSM ruling. Then, verbatim: "include japanese islands in must include." Detail: `ISLAND_TERRAIN_CLASS_FRAMEWORK_2026-11-09.md`.

**1d. Confidence-weighted DSM ruling (later the same session), verbatim:** "for target terrain that is desirable due to geographic variation, accept fine grain satellite/photogrammetric that has vegetative cover, but mark the exact topographic confidence by the amount (so tundra gives close to bare rock, jungle has a higher variance), it is still useful data to use and include as long as its confidence is marked appropriately and thus its influence weighted against better sources." Effect: generalizes the rock-and-ice and tropical-island DSM rulings; fine (25 m or finer) satellite or photogrammetric surface models with vegetation are admissible where they add geographic variation, with per-cell confidence tiers by vegetation amount and weighting against better sources (revised 10 November to random-effects pooling: each example weighed by measurement error relative to natural between-example variety, so vegetated data keeps real influence). Scheme: `TOPOGRAPHIC_CONFIDENCE_WEIGHTING_2026-11-09.md` (proposed implementation); gap-fill candidates: `DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md` (subsequently approved, section 5).

**1e. TanDEM-X withdrawn (later the same session), verbatim:** "find another source, DLR TanDEM-X 12 m will only approve for two collections of 250,000 km2 and it is unlikely we will get approval for a personal project". Replacement routes: `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md`. The author then approved installing a stereo pipeline ("Approve install"): `STEREO_PIPELINE_INSTALL_RUNBOOK_2026-11-09.md`.

Why the sizing question arose: the largest LP instances are far larger than any 7-15 bank (D09 LP-E023 9,027,743 km2, D15 LP-E041 2,843,247 km2, D01 LP-E002 2,726,693 km2, measured from `districts_20260920_v9/lp_districts.json`), while a 15-area bank at 40 x 40 km holds about 24,000 km2. The brief's section 4.3 wording ("exceed the largest single district instance") is read through this ruling as "the largest single composition unit".

## 2. Status of every type's split

| Type | Split status | Categories |
|---|---|---|
| A. Plains | Author's own split (9 Nov law text), pre-confirmed | A1 rolling dendritic (approved roster, acquired), A2 lowland, A3 dry highland, A4 wet coastal, A5 mountain plains |
| E. Fjord and glacial coasts | **Confirmed 9 Nov** | E1 deep fjord coasts, E2 low fjard/skerry/strandflat coasts, E3 fjord-backland glacial uplands |
| B. Mountains | **Families and subdistricts confirmed 9 Nov**; pairing table proposed, awaiting check | Section 3 |
| C, D, F, G, H, I, K (and J volcanic terrain on continents) | Brief proposals, NOT yet confirmed | Present each in one batch before its rosters |
| J. Islands (by size class) | **Structure confirmed 9 Nov** | huge, large, medium, small (islets folded in) x tropical, temperate, subpolar/polar; formation per example |
| L. Marine | Gated on the bathymetry spacing and shoreline-polygon decisions | Not started |

## 3. Mountains: proposed family-subdistrict pairing (awaiting the author's check)

Families are read as morphological-tectonic styles. "Alpine" is read as young, high, alpine-glaciated ranges in Alps style regardless of the precise plate setting; each roster records each example's actual tectonic setting so the author can re-sort an example between families.

| Subdistrict | Andean | Collision | Alpine | Himalayan | Appalachian/eroded |
|---|---|---|---|---|---|
| Uplands | | yes | **yes** | | yes |
| Collision front (thrust front) | yes (sub-Andean thrust belt) | yes | | yes | |
| Hinterland | | yes | | yes | |
| Glaciated massifs | yes | | **yes** | yes | |
| Eroded intermountain terrain | | | | | yes |
| Mountain valley | yes | yes | **yes** | yes | yes |
| Mountain plateau | yes (altiplano/puna) | | | yes (Tibetan margins) | yes (Allegheny/Cumberland type) |
| Pairs | 4 | 4 | 3 | 5 | 4 |

Total proposed: 20 mountain banks. Data notes per family under the 9 Nov DSM ruling:

- **Andean:** no open bare-earth lidar is known for the Andes. Above-treeline glaciated massifs and the puna/altiplano are the strongest DSM-ruling candidates, but no open fine (8 m or better) stereo DSM covering the central Andes is known to this session; GLO-30 class products remain discovery only. The likely Earth-qualified members are North American continental-arc ranges (Coast Mountains, Cascades) and Alaska, recorded as same-process analogues.
- **Himalayan:** NASA HMA_DEM8m_MOS (8 m, 2002-2016 stereo, 67-103 E, 26-46 N, Earthdata Login, openly shared) covers the glacier and snow zones; forested and terraced lower slopes stay gaps.
- **Collision:** Zagros, Caucasus and Taiwan are bare-earth gaps; Pyrenees (PNOA, IGN FR), Apennines (Italian access restricted), Alps foreland fronts and Appalachian structural fronts are the qualified routes.
- **Appalachian/eroded:** the best-covered family (3DEP Appalachians, Massif Central, Brittany, Wales/Pennines via EA, Scottish Highlands via the Scottish portal, Norwegian low fjell).
- **Alpine:** rosters drafted this session (section 5).

The brief's earlier B1-B4 proposal (B1 alpine glaciated massifs D01, B2 collision front D02, B3 fault-block basin and range D06, B4 rounded dissected uplands D05) is superseded by the author's split. Basin and range (D06) has no named slot in the author's list; it is proposed to sit under the collision family's "mountain valley" and "hinterland" pairs or as a later author-named family. This is a question for the author, not a decision.

Legacy-class mapping (for the coverage matrix, proposed): D01 maps to alpine and Andean glaciated massifs and valleys; D02 to collision and Himalayan front and hinterland; D05 to Appalachian/eroded uplands; D06 open (above); D11 piedmont stays type D.

## 4. Fjord categories (confirmed)

- **E1 deep fjord coasts:** glacially overdeepened troughs with walls of roughly 500-1,500 m or more, U-shaped cross-profiles, hanging tributaries, threshold sills, narrow strands and steep short side drainage.
- **E2 low fjard, skerry and strandflat coasts:** low relief (under about 150 m), glacially scoured bedrock, knock-and-lochan terrain, dense islands and skerries, strandflat platforms, short irregular drainage and many small lakes.
- **E3 fjord-backland glacial uplands:** the inland fjordland of the author's round-4 description (LP-E041, "300-500 mi inland W/E"): broad low-relief summit plateaus (paleic surfaces) at roughly 800-2,000 m cut by deep U-troughs and cirques, with plateau lakes draining to trough heads.

Which of the 15 D15 instances takes which category is a per-instance determination for the author; this record assigns none.

## 5. Rosters produced against these splits

Approval state: the ten plains, fjord and alpine rosters were **APPROVED by the author on 9 November** ("Approve all"), releasing discovery and acquisition attempts under the standing envelope; the alpine approval accepts the alpine row of the pairing table only. The four island rosters and the DSM gap-fill supplement were then **APPROVED** ("Approve both"). Every roster in this table is now approved for discovery and acquisition attempts; the confidence weighting formula and the mountain pairing rows other than alpine remain proposals.

| Category | Roster file | Areas (core + reserve) |
|---|---|---|
| A2 lowland plains | `PLAINS_A2_LOWLAND_SOURCE_ROSTER_2026-11-09.md` | 9 + 1 |
| A3 dry highland plains | `PLAINS_A3_DRY_HIGHLAND_SOURCE_ROSTER_2026-11-09.md` | 10 |
| A4 wet coastal plains | `PLAINS_A4_WET_COASTAL_SOURCE_ROSTER_2026-11-09.md` | 10 + 1 |
| A5 mountain plains | `PLAINS_A5_MOUNTAIN_PLAINS_SOURCE_ROSTER_2026-11-09.md` | 8 + 1 |
| E1 deep fjord coasts | `FJORD_E1_DEEP_FJORD_SOURCE_ROSTER_2026-11-09.md` | 11 + 1 |
| E2 low fjard/skerry coasts | `FJORD_E2_LOW_FJARD_SOURCE_ROSTER_2026-11-09.md` | 10 |
| E3 fjord-backland uplands | `FJORD_E3_BACKLAND_UPLANDS_SOURCE_ROSTER_2026-11-09.md` | 10 + 1 |
| Alpine x glaciated massifs | `MOUNTAIN_ALPINE_GLACIATED_MASSIFS_SOURCE_ROSTER_2026-11-09.md` | 11 |
| Alpine x mountain valley | `MOUNTAIN_ALPINE_VALLEY_SOURCE_ROSTER_2026-11-09.md` | 9 |
| Alpine x uplands | `MOUNTAIN_ALPINE_UPLANDS_SOURCE_ROSTER_2026-11-09.md` | 8 |

| Islands huge (T / M / P) | `ISLANDS_HUGE_SOURCE_ROSTER_2026-11-09.md` | 9 DSM + analogue set / 10 / 9 |
| Islands large (T / M / P) | `ISLANDS_LARGE_SOURCE_ROSTER_2026-11-09.md` | 10 DSM + analogue set / 13 / 10 |
| Islands medium (T / M / P) | `ISLANDS_MEDIUM_SOURCE_ROSTER_2026-11-09.md` | 8 / 10 / 8 |
| Islands small incl. islets (T / M / P) | `ISLANDS_SMALL_SOURCE_ROSTER_2026-11-09.md` | 11 / 15 / 11 |
| DSM gap-fill supplement (all of the above) | `DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md` | 22 additions, approved (sources revised in `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md`; an earlier note said 18, corrected) |

Shared provider facts: `TERRAIN_REFERENCE_PROVIDER_SHEET_2026-11-09.md`. The alpine rosters depend on the alpine row of the pairing table; if the author re-pairs, they are re-cut, not discarded.

## 6. Border codes for the natural-border sets (adjacency law)

Every roster records each example's natural-border set in these codes, so the module's border set is the union over its bank. Codes for unconfirmed types are provisional and are renamed, not re-surveyed, when those splits are confirmed.

- **A1-A5** plains categories; **E1-E3** fjord categories.
- **M-fam-sub** mountain pairs: families AND (Andean), COL (collision), ALP (alpine), HIM (Himalayan), APP (Appalachian/eroded); subdistricts UP (uplands), FR (collision front), HI (hinterland), GM (glaciated massifs), EI (eroded intermountain terrain), MV (mountain valley), MP (mountain plateau). Example: M-ALP-GM.
- **C1** plateau and escarpment, **C2** canyon systems; **D** piedmont and foothills (fans, bajadas); **F1** rocky coastal mosaic, **F2** cliffed coast, **F3** barrier, lagoon and dune coast; **G** river-mouth, floodplain and lake-margin lowland; **H** lake-rich lowland; **I** rift corridor; **J** volcanic terrain; **K1** drumlin and till fields, **K2** outwash and braidplain, **K3** ice-sheet and ice-cap margin; **SEA** open marine margin where it matters.

Recording rule: a border is listed when it lies inside the example's border-context window (about 30 percent beyond the footprint) or is the immediate regional neighbour the footprint grades into; regional context beyond that is noted in prose, not coded.
