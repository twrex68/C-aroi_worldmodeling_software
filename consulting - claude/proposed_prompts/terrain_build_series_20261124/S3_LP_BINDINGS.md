# S3. Bindings for Lishan and Palantine

**Goal.** Every land cell of the sheet has one owner: a class, a subtype or form, a role within it, its neighbours and its receiving water, each traced to a ruling or to measured evidence the author has confirmed.

**Why.** One instance of 105 has a bound subtype. The 15 large plains hold 83% of plains land and each is a mixture, so binding by whole instance is too coarse. Three author corrections of 23 November are not applied.

**Read.** The instance ledger (`ChatGPT/lp_instance_ledger_20261123/`), `records/AUTHOR_CORRECTIONS_2026-11-23.md`, `records/AUTHOR_ANSWERS_2026-11-23.md`, the carry-over groups "S3 Bindings".

## Work

1. **One binding table at block level** (the 96 pixel blocks of the v9 inventory), not at instance level. Columns: instance, class, subtype or form, role (front, hinterland, interior, margin, floor), rough-country region if any, fjord district if any, raise mask membership, receiving water, the registry rows that fixed each value, and whether the value is ruled, measured-and-confirmed or proposed.
2. **Apply what the author has ruled.** Look each block up. In particular:
   - LP-E008: front faces west, east face is hinterland (R89-1, confirmed 23 November).
   - LP-E021: highland plains.
   - Purple high plains: fjordland inside the fjord outlines on the northern coast; the island contract on islands.
   - The interior lake system: high lake and valley country, at the author's lake levels, inside the raise mask.
   - Regions LP-1 to LP-8 with their ruled kinds and tilts (R100, R101, R103).
   - The fjord districts as outlined on 2 October (R121-6, R125); LP-3 as fjordland high country.
   - Range types and front azimuths (R89, R90); lone tiers (R22); the continent split line (R126).
3. **Propose the rest from measurement** using the block proposals in `D09_BLOCKS_r2.json`, and mark them proposed. A proposal never overrides a ruled value.
4. **Name the classes the sheet needs that have no operator.** High lake and valley country has no class, roster, bank or operator. The hinterland of a collision range has a roster and no operator. List each with the Earth setting it corresponds to, for the author.
5. **Coasts and islands.** 45 instances join only to water and have no coastal contract. Join the island inventory. Give every island its size class, climatic band and formation.
6. **One confirmation plate**, on the author's release of one layout: the binding map with instance IDs, a locator, scale, latitude and longitude, a legend, and the question "correct any block or instance by ID". Proposed values are drawn differently from ruled ones.
7. **Write the rows.** Each confirmation by the author becomes a registry row in the same turn.

## Registry rows this stage carries

The 16 rough-country region rows and the 3 boundary and class rows of the carry-over list. Their carrier changes when the binding table holds them and a ruling test (a label resolving to its ruled kind) passes.

## Pass

- Block areas sum to the instance areas and to sheet land within rounding.
- No block has two owners; no ruled value is contradicted by the table.
- Every value is marked ruled, confirmed or proposed, with its row.

## Stop

- A block whose ruled values conflict: do not choose. It goes on the plate as a question.
- The 6% difference between measured land area and the canon figure stays unresolved: report it; do not rescale.

## Needs from the author

One layout. Corrections by ID. LP-E021 as A3 or A5. The extent of the lake country. The meaning of "western back edge" for LP-8.
