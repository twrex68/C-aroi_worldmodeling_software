# LP test plate: author decisions D1 to D5, 12 November 2026

Answers to the five decisions in `2026-11-12_LP_TEST_PLATE_SHORTEST_PATH.md` section 5. Recorded by Claude (advisory). The integrating session should carry them into `AGENTS.md`, the decision queue and the manifest; this file does not edit root records.

## Author replies, verbatim

> D1 accepted
> D2 accepted
> D3 needs to be addressed in a decision tree with representative plates and facts presented for decision making.
> D4 there is a storage drive with over 8 terrabytes currently free that has a maximum capacity of 18 tb.
> d5 execution allowance for a production run is 60% of system resources.

## Effect

| ID | Decision | Effect |
|---|---|---|
| D1 | **Accepted.** Bathymetry spacing for the LP plate: 250 m on shelves and coastal water, 1 km in deep basins | Sizes the marine stage at about 0.3 to 0.5 x 10^9 cells. Supersedes "spacing to be selected" for this plate only |
| D2 | **Accepted.** Marine extent: the Libera and Kunis seas plus the shelf to the shelf break off the remaining LP coast | Snapped polygons still need their confirm plates (P1 drafting is already authorized) |
| D3 | **Answered after the decision tree and discussion: "1a 2b 3b"** | See `2026-11-12_D3_DISTRICT_COVERAGE_DECISION_TREE.md` and the D3 section below |
| D4 | **Storage drive available.** Measured this session: drive `F:\`, 20.0 TB decimal capacity (18.2 TiB), 9.69 TB free (8.8 TiB) | Full 16-field stage retention for the whole plate (1.7 to 2.7 TB at 68 bytes per cell) fits on F: with large headroom. The "final heights plus recipe only" compromise is no longer necessary; retain all stages for the plate. The 64 GiB free-disk floor stays on C:. A retention floor for F: and the path convention (no hardcoded `F:\` in code; a configured storage root) are for the integrator to set |
| D5 | **Production-run allowance: 60 percent of system resources.** Measured host: i9-14900F, 24 cores / 32 logical processors, 63.7 GiB RAM | About 19 logical processors and about 38 GiB RAM for a production run. This is a resource fraction, not a count of attempts or layouts, and it applies to "a production run"; the standing 32 GiB / 4 CPU limits remain for other work unless the author says otherwise. Questions for the integrator to confirm with the author: whether it also covers the unit-1 and 3 x 3 block proofs, and whether storage on F: has its own ceiling |

## Not changed

No run was launched, no allowance was spent, no manifest or ledger was edited. Holds and guards are unchanged until the integrator binds these decisions with a cost plan.

## D3 answer, verbatim: "1a 2b 3b"

Given after the decision-tree dossier, its 13 plates and a discussion of options.

| Branch | Decision | Classes and area | Work it creates |
|---|---|---|---|
| **1a** | Bind the 43 unbound D09 instances to A1 to A5 now | D09, 43 instances, about 48 M km2 | A binding proposal per instance (parent elevation, relief, coastal position, climate band) with grouped review plates; author confirms or corrects. Unlocks A2 to A5 as their banks qualify |
| **2b** | Raw-bank classes get labelled fill now and are re-carved when their banks qualify | D09 instances bound to A2 to A5, D01 alpine, D15 fjord; about 59 M km2 | The fill dispatcher (path piece S4) with a provenance label and a coverage legend; bank qualification for A2 to A5, E1 to E3 and alpine GM/MV/UP in order of area and authored load; re-carve from retained stages on F: |
| **3b** | No-bank classes: approve rosters, collect and qualify banks, then carve Earth-informed. No fill and no parent-detail placeholder for them | D02, D08, D13, D17, D07, D06, D11, D05, D16; 35 instances, 33.4 M km2 (33.5%) | Category splits and rosters for nine classes (proposals already exist in the assembly brief except D06 placement), acquisition and qualification, then their carvers |

**Consequence to settle:** under 3b these nine classes cannot be generated until their banks qualify. The full LP plate is therefore either held until then, or produced in two passes: first the bank-informed and fill areas with the no-bank districts left ungenerated, then those districts carved and joined to their already generated neighbours through the fixed-collar interfaces. The two-pass route needs the tiler to treat an ungenerated district as a held region with fixed boundary ports.

**Proof gate:** not answered. With 3b the plateau block drops out; the remaining fill proof would be one D15 fjord block (strong parent structure, heaviest authored load) and one unbound D09 plains block.

## Plate timing, verbatim: "hold the plate, propose process to accelerate the creation of the roster for the nine classes"

The full LP plate is **held** until the nine no-bank classes (D02, D08, D13, D17, D07, D06, D11, D05, D16) have qualified banks. No two-pass build. Work on the software, 1a binding, 2b fill and raw-bank qualification can continue meanwhile. The roster acceleration proposal is `2026-11-12_NINE_CLASS_ROSTER_ACCELERATION.md`.

## Stage 0 answers for the nine-class rosters (T1 to T8)

Selected by the author from the questions in `2026-11-12_NINE_CLASS_ROSTER_ACCELERATION.md` section 2, Stage 0.

| # | Question | Author's choice | Effect |
|---|---|---|---|
| T1 | Banks per class | **One per class** | Split later only where LP districts measurably differ |
| T2 | D02 collision front and hinterland | **Two banks** | Separate collision-front and hinterland banks under the mountain-family rule |
| T3 | D06 basin and range family | **Own family** | Extensional (basin and range) family with its own bank |
| T4 | D17 river-mouth / lake-margin | **Two banks** | Separate river-mouth (delta/estuary) and lake-margin banks |
| T5 | D05 vs alpine uplands | **Separate bank** | D05 rounded dissected uplands is not served by M-ALP-UP |
| T6 | Genuine global shortage | **Proceed at 5+, gap logged** | A bank may proceed with at least 5 qualified examples when open bare-earth data genuinely cannot supply 7 or three continents; the shortage is documented per bank. This is a scoped exception to the 7-15 law for these nine classes; the integrator should record its exact scope in `AGENTS.md` |
| T7 | Cross-category reuse of retained windows | **Yes, flagged** | Retained windows may be proposed as examples, flagged; signature, variety and no-copy checks still apply |
| T8 | Screening download | **Approved** | A small screening download (coarse 30 m tiles or provider overviews, "a few hundred MB" as offered) to rank candidates; screening data never qualifies a source. The executor states the exact byte cap before downloading |

**Resulting banks: 11.** D02 front, D02 hinterland, D05, D06, D07, D08, D11, D13, D16, D17 river-mouth, D17 lake-margin.
