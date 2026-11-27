# LP instance ledger, 23 November 2026

Released by the author on 23 November ("Yes, build it") after the readiness audit recommended it. One row for each of the 105 mapped Lishan/Palantine district instances. It is a read-only join of existing inventories. **It binds nothing**: no subtype is assigned, no source is admitted and no gate changes.

**25 November planning use.** The 105 IDs and 111 contacts are the denominator for scheduling LP work. The source JSON retains its historical contract descriptions and author notes. The CSV presents the same IDs and measurements, with the source-note text available in the JSON. The LP-E008 face at LP-E024 is eastern hinterland. The old front prototype tested drainage mechanics there. Its front shape and the 5064 fits cannot qualify this face.

The [revised block table](out/D09_BLOCKS_r2.json) records proposals from the [author's corrections](AUTHOR_CORRECTIONS_2026-11-23.md). The later [answers](AUTHOR_ANSWERS_2026-11-23.md) put island interiors under their island rules, leave twelve mainland blocks unlabelled, and define lake country by distance from four shores. The [27 November geological map](lp_geology_20261127/RULING.md) distinguishes uplifted sea bed from surrounding high plains and supersedes the proposed diagonal in LP-E021. Use these rulings when preparing S3. The seven-instance list and the parent elevation columns are historical.

- [Planning table](out/LEDGER.md), [full records and input hashes](out/LEDGER.json), [CSV](out/LEDGER.csv) and [contract counts](out/CONTRACT_GAPS.json).
- [Original proposals](out/D09_PROPOSALS.md) and [layout receipt](out/LAYOUT_USE.json). The plate is retained in the main checkout under `ChatGPT/lp_instance_ledger_20261123/out/PLATE_D09_SUBTYPES.png`.

## What it joins

| Input | Used for |
|---|---|
| `rf1/districts_20260920_v9/lp_districts.json` and `.npz` | Instance identity, class, block footprint, block areas, author notes |
| `rf1/boundary_contracts_20260920_v4.json` (LP rows) | Neighbours, shared crossings, physical relationship, priority review |
| `rf1/partition_20260924_v17d_lp/lp_partition.npz` | Native land and water classes, lake bodies, water contact |
| `rf1/drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy` | C2 parent elevation percentiles (hint only) |
| `evidence/nq13/retained_r1/out/BANK_QUALIFICATION_STATE.json` | Qualified counts for the eleven no-bank banks |
| `profiles/lp_production_manifest_v6.json` | Recorded subtype status per instance |

Every input's SHA-256 is in `LEDGER.json`.

## Results

**Pass condition met.** 105 of 105 rows, unique identifiers, 3,184 blocks matching the v9 class counts, and neighbour entries equal to twice the 111 LP contracts.

| Class | Instances | Land km² | Share of instanced land | 50 m cells | Subtype bound | Operator |
|---|---:|---:|---:|---:|---:|---|
| D09 quiet veined plain | 44 | 51,022,648 | 54.8% | 20.41 billion | 1 | Rolling form run on LP-E024 only; level form on fixtures |
| D02 collision front and hinterland | 4 | 10,065,106 | 10.8% | 4.03 billion | 0 | Unqualified prototype on LP-E008 only |
| D13 lake-rich lowland | 4 | 6,353,690 | 6.8% | 2.54 billion | 0 | None |
| D08 plateau and escarpment | 7 | 6,026,434 | 6.5% | 2.41 billion | 0 | None |
| D01 alpine massif | 11 | 5,819,762 | 6.2% | 2.33 billion | 0 | None |
| D17 river-mouth and lake-margin lowland | 10 | 5,037,471 | 5.4% | 2.01 billion | 0 | None |
| D15 fjord coast | 15 | 3,373,880 | 3.6% | 1.35 billion | 0 | None |
| D07 rift corridor | 1 | 2,244,639 | 2.4% | 0.90 billion | 0 | None |
| D06 basin and range | 2 | 2,021,301 | 2.2% | 0.81 billion | 0 | None |
| D11 piedmont | 3 | 499,281 | 0.5% | 0.20 billion | 0 | None |
| D05 rounded uplands | 2 | 494,334 | 0.5% | 0.20 billion | 0 | None |
| D16 rocky coast | 2 | 151,363 | 0.2% | 0.06 billion | 0 | None |
| **Total** | **105** | **93,109,909** | | **37.24 billion** | **1** | |

What the table changes about the plan:

1. **Plains are more than half the plate.** D09 holds 54.8% of instanced land. Eight instances hold half of all LP land, and seven of those eight are D09 (the eighth is the D13 instance LP-E037). Getting the D09 subtypes bound and their forms proven moves more cells than every other class together.
2. **D02 is second by area, at 10.8%.** That raises the stakes on the height-budget question from the audit (TA-043).
3. **One instance of 105 has a recorded subtype binding** (LP-E024, to the A1 rolling bank). All 105 have zero qualified banks. 57 instances have no operator of any kind.
4. **LP-E024 is 6.99 million km² and already carries two subtypes in practice**: the A1 rolling form at the LP-E008 contact (attempt 26) and the level-interior class on the inland frame (D-40). Binding by whole instance is too coarse for the large plains. They need sub-instance bindings.
5. **45 instances have no land neighbour.** They are isolated in the block raster (119 blocks, 2.85 million km², 3.1% of land: 28 D09, 10 D15, 7 D01). Contracts and block adjacency agree exactly at 111 pairs, so nothing is missing from the v4 contracts. These instances join only to water, and no coastal or marine contract exists for them.
6. **Every D17 instance touches a lake** (8 lake only, 2 lake and ocean), which is evidence for the lake-margin and river-mouth split. **40 of 44 D09 instances touch the ocean.** 20 of the 44 have a median parent elevation above 800 m, 17 between 100 and 300 m.
7. Across all contracts there are 9 channel crossings, 8 authored pass crossings, 76 lake contacts and 328 ridge crossings at block-face granularity. 19 instances have at least one contract flagged for priority review. Three instances (LP-E002, LP-E008, LP-E052) carry the author-round note that their mountain type is a candidate to be corrected by ID.

## Limits

- **Area measure.** Land area is native land pixels times the saved block area per pixel. The total, 93.11 million km² instanced plus 3.02 million km² of land outside instanced blocks, is about 6% above the 90.78 million km² implied by the canon figure of 35.05 million square miles (R44). I did not resolve the difference. Cell counts inherit it: about 37.2 billion here against the audit's 36.3 billion.
- **Land outside instanced blocks.** 834,592 land pixels sit in blocks without an instance. The v9 inventory assigns most of them to an adjacent instance and the rest to islands by a pixel-level rule that is not saved as a raster, so they are reported as one total here and are not attributed to rows.
- **Water contact is contact, not drainage.** A row shows "ocean" when any of its land pixels has an ocean neighbour. The pixel counts are in the JSON. Receiving water in the hydrological sense needs routing and is not in this table.
- **Bank columns.** Qualified counts exist only for the eleven no-bank banks. For D01, D15 and the D09 subtypes the table restates recorded decisions and shows no count.
- **Islands.** The separate island inventory (`rf1/island_inventory_20261001_v3`) was not joined.
- **Execution.** Two in-process read-only scripts, a few seconds each, run with the project virtual environment. No owned worker, no ledger write, no charge. If the integrator wants this under the evidence ledger it should be re-run through the supervisor.

## Correction to the audit

The 23 November audit said the architecture's instance-binding step "has no artifact". That overstated it. Manifest v6 already lists all 105 instances with class, legacy area and a `subclass_status` field, 104 of them `needs_binding`. What did not exist was the joined view with land area, neighbours, water contact, bank state and operator state. The audit's conclusion (one instance bound, step not done) stands.

## Questions as recorded on 23 November

These were the questions at the time of the ledger. Consult D-91 to D-104 and the current lookup before using them.

1. **D09 subtypes.** 43 plains instances are unbound. Do you want a proposal per instance (A1 to A5 or level interior, with sub-instance splits for the largest), built from the hints in this table and shown on plates for your correction?
2. **D17 split.** May the two instances that touch both lake and ocean be proposed as river-mouth and the eight lake-only instances as lake-margin, for your confirmation?
3. **The 45 water-bounded instances.** Should they be treated as islands under the island banks, or stay in their mainland classes?
4. **The three candidate mountain types** (LP-E002, LP-E008, LP-E052): LP-E008 was resolved to D02 by R35-4. Are LP-E002 (D01) and LP-E052 (D02) correct as mapped?
