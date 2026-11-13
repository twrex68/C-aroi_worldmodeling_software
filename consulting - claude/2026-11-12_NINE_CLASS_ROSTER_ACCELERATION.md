# Accelerating the rosters for the nine no-bank LP classes, 12 November 2026

**From:** Claude (advisory). **Requested by the author:** "hold the plate, propose process to accelerate the creation of the roster for the nine classes". **Status:** proposal. Nothing here approves acquisition, a footprint, a split or a resource change.

**Scope:** the nine LP district classes without any Earth bank, which hold the full plate under decision 3b.

| Class | Name | LP inst. | Area M km2 | Brief category | Authored strokes |
|---|---|---:|---:|---|---:|
| D02 | collision front and hinterland | 4 | 10.10 | B2 | 0 |
| D08 | plateau/escarpment country | 7 | 6.38 | C1 (C2 canyons separate) | 171 |
| D13 | lake-rich lowland | 4 | 6.36 | H | 1,513 |
| D17 | river-mouth/lake-margin lowland | 10 | 5.09 | G | 1,598 |
| D07 | rift corridor | 1 | 2.24 | I | 0 |
| D06 | fault-block basin and range | 2 | 2.05 | B3 (family placement open) | 0 |
| D11 | mountain-front piedmont | 3 | 0.50 | D | 39 |
| D05 | rounded dissected uplands | 2 | 0.49 | B4 | 0 |
| D16 | rocky coastal mosaic | 2 | 0.17 | F1 | 1,019 |

## 1. What slowed earlier banks

Taken from the 10 to 12 November records and the 12 November audit.

1. **Collecting before the consumer was defined.** About 94 percent of a 42-hour window went to collection while the carver had no input contract; descriptors later failed stability on mixed windows (carver audit CA-01 to CA-05).
2. **Access stalls, discovered one provider at a time.** IGN France 403, England EA 429, Poland GUGiK and Japan GSI protocol failures, Indonesian and Philippine gaps, a NAIP export timeout. Each cost a round.
3. **Per-class, per-round approvals.** Footprints, masks and plates came back to the author repeatedly.
4. **The fitting-test area target.** A1 chased 7,774 km2 of single-use area for a test that no longer gates banks (12 November correction).
5. **Mixed core and context** in windows, which needed role masks after the fact.
6. **Undecided taxonomy** (splits, D06 placement) discovered mid-collection.

## 2. The accelerated process

Five stages. Steps 1 to 3 need no acquisition and can run in parallel across all nine classes. The author is consulted at two points only: Stage 0 and Stage 3.

### Stage 0. One author sitting: settle the taxonomy questions first

**Answered 12 November** (see `2026-11-12_LP_TEST_PLATE_AUTHOR_DECISIONS.md`): T1 one per class; T2 two banks; T3 own family; T4 two banks; T5 separate; T6 proceed at 5+ with the gap logged; T7 reuse yes, flagged; T8 screening approved. Result: 11 banks.

Answer these before any roster work, so nothing is discovered mid-collection.

| # | Question | Recommendation and reason |
|---|---|---|
| T1 | One bank per class for the first plate, splitting later only where LP instances differ measurably? | **Yes.** Nine banks, not eighteen. The LP instance counts are small (1 to 10 per class) |
| T2 | D02 "collision front and hinterland": one bank, or two under the mountain-family law (collision front, hinterland)? | **Two if the four LP instances show both forms on the plates; otherwise one combined bank labelled as such.** The family law asks for one bank per family/subdistrict pair |
| T3 | D06 basin and range: which mountain family? | Needed before its roster. The brief lists the US Great Basin and Betic basins as the only well-covered regions |
| T4 | D17 combines river mouths and lake margins: one bank or two? | **Two candidate lists inside one roster, one bank,** unless the LP instances are clearly one or the other. Carrand lake margins and coastal deltas are different landforms |
| T5 | D05 "rounded dissected uplands" vs the approved alpine uplands bank (M-ALP-UP): separate? | **Separate.** D05 is the eroded, old-orogen form (Appalachian family); M-ALP-UP is alpine foreland upland |
| T6 | **Genuine global shortage rule:** if a class cannot reach 7 qualified examples or three continents with open bare-earth data (likely for rift corridors and basin and range), what happens? | The current law says record the limitation. Decide now whether such a bank may proceed below 7 with the gap documented, or whether that class waits. Otherwise this is discovered at the end |
| T7 | May retained windows from other banks be proposed as examples for these classes, flagged as cross-category reuse? | **Yes.** The assembly brief permits reuse when flagged; this is the largest single accelerator (section 3) |
| T8 | Approve a small screening acquisition (coarse 30 m tiles or provider overviews, a few hundred MB) to rank candidates before fine downloads? | **Yes.** Screening is far cheaper than fetching and rejecting fine windows |

### Stage 1. Signature cards, consumer first (agent work, no acquisition, about a day)

For each class, write the measurable signature the carver will consume before any area is chosen. This follows brief instruction 1 and the carver contract.
- **Shared descriptors** from the existing extractor (`reference_use.py`, the compliant `district_descriptors.py` measures): slope distribution, 1 km and 4 km relief, drainage density, Hurst exponent, hypsometry.
- **One or two class-specific descriptors:**

| Class | Descriptors |
|---|---|
| D08 | escarpment fraction and step height |
| D13 | lake area fraction and lake size distribution |
| D17 | distributary density and the plain-to-water gradient |
| D11 | fan concavity and toe slope |
| D16 | shoreline indentation and skerry density |
| D07 | graben width and shoulder relief |
| D06 | range spacing and basin fill fraction |
| D02 | thrust-ridge spacing and strike continuity |
| D05 | ridge rounding (curvature) and valley spacing |

- **Ranges** from literature plus the LP parent and authored context.
- **Core vs context rule** stated per class, so role masks are drawn at proposal time rather than after collection.

### Stage 2. Longlists from three sources at once (agent work, catalogue only, one to two days)

For each class, 15 to 20 candidates drawn together from:

**(a) Retained windows (cross-category, flagged).** These are already downloaded and read back at 25 m, and are 2,704 to 4,225 km2, inside the 1,000 to 5,000 km2 band. Whether each one expresses the signature is checked in Stage 2c.

| Class | Retained candidates worth checking |
|---|---|
| D08 plateau/escarpment | llano_estacado (Caprock margins), flat_tops, westfjords_plateau, baffin_plateau, tierra_de_campos (paramos), snake_river_plain (canyon rims) |
| D11 piedmont | guadix_glacis, canterbury_foothills, wind_river front, big_hole and south_park basin margins, matanuska_valley |
| D13 lakelands | victoria_wollaston_lowland, baffin_foxe_lowland, hardangervidda_west, saaremaa, florida_flatwoods (karst lakes) |
| D17 river-mouth/lake-margin | pamlico_albemarle, texas_coastal_prairie, wallum_wide_bay, landes_gascony (etangs), gallocanta (lake margin) |
| D16 rocky coast | blue_hill_bay, froya_hitra, brogger_strandflat, mallorca_tramuntana, corsica_interior coast, kodiak |
| D02 collision front | pallars_prepyrenees, bauges, canterbury_foothills |
| D05 rounded uplands | kiso_uplands, shikoku_interior, ni_raukumara, si_awatere, corsica_interior, western_cascades |
| D07 rift | iceland_odadahraun, iceland_south_lowland, matsumoto_basin |
| D06 basin and range | guadix_glacis (Betic intramontane basin) |

**(b) The assembly brief's provider families** (section 3, categories B to I), restricted to **reachable providers first**: USGS 3DEP, LINZ, ELVIS, Kartverket, IGN Spain/CNIG, HRDEM, ArcticDEM, IDE Uruguay, swissALTI3D. Providers with known failures (IGN France, England EA, GUGiK, GSI) are listed but ranked last, so access risk is known before approval, not discovered after.

**(c) Global screening layers** to find regions by signature, not familiarity: HydroLAKES for lake density (D13), HydroBASINS and river-mouth locations (D17), Geomorpho90m or geomorphon classes for escarpments and fans (D08, D11), and published rift and basin-and-range outlines (D07, D06). Then a coarse screen (Stage 0 T8) ranks each candidate against its signature card. Retained windows are screened from the data already on disk.

The output is a ranked longlist per class with continent tally, provider access status, footprint, core/context sketch and an explicit gap list (brief instruction 2).

### Stage 3. One batch approval for all nine rosters (one author sitting)

One roster file per class on the `LP_E024_GLOBAL_SOURCE_ROSTER` template, delivered together. Each class gets one review plate:
- world locator of candidates;
- signature card;
- screened thumbnails;
- access risk;
- continent tally;
- gaps.

Ask once per class: approve, approve with edits, or hold. Earlier rosters were approved this way ("Approve all"). After approval, the standing 12 November instruction applies: content meeting the established qualifications is accepted without repeat approval. Resource limits and unresolved exceptions still come back.

### Stage 4. Acquisition and qualification by provider campaign, not by class

- **One campaign per provider across all nine classes** (for example, a single USGS campaign covering D06, D08, D11, D13 and D17 candidates), run by Sonnet runner agents from written runbooks (R115-4, R118). An access failure is isolated to its provider and visible immediately.
- **Area-locked footprints** with the known traps applied up front: the per-area raster-ID lock, the 54 km footprint floor, fresh metadata before payload fetch.
- **Qualification through the existing machinery:** the v6 source-use consumer, role masks drawn from Stage 1's core/context rule, the descriptor extractor and envelope tool. Author plates only for exceptions.
- **Each bank's envelope is measured as soon as it reaches 7 qualified examples,** so a class is ready for its carver without waiting for the others.

## 3. Expected effect

| Earlier pattern | Accelerated pattern |
|---|---|
| Taxonomy questions discovered mid-collection | Settled in one sitting (Stage 0) |
| Collect, then find descriptors unstable | Signature and core/context rule first (Stage 1) |
| Download to evaluate | Retained windows and coarse screening rank before fine downloads |
| Provider failures discovered per round | Access status ranked into the longlist |
| Per-class approval rounds | One batch approval, then standing acceptance |
| Per-class collection | Per-provider campaigns across classes |

**Rough timing**, uncertain and not a commitment:
- Stages 1 to 3: a few working days plus two author sittings.
- Stage 4: depends on provider access and the shortage rule. Classes well covered by reachable providers (D08, D11, D13, D17, D16, D05) are plausible within one to two weeks of approval.
- Rift corridors (D07) and basin and range (D06) are likely to hit genuine global data shortages. D02 depends on T2.

That compares with the A1 precedent of several days per bank sequentially, which would put nine banks at months.

## 4. Risks

- Retained windows may not express the signature in their core; Stage 2c screening decides, and a failed screen costs nothing.
- Global screening layers are coarse or DSM-based. They rank candidates; they never qualify them.
- Cross-category reuse can bias two banks toward the same landscape. Flagging and the no-copy and variety checks still apply.
- The shortage rule (T6) is the single decision most likely to determine when the plate can run.

## 5. What the author is asked

Stage 0 questions T1 to T8, in one sitting. Then who executes: the Codex integrating session (the project maintainer) or this session under a scoped approval. Stages 1 and 2 involve no acquisition and could start immediately after Stage 0.
