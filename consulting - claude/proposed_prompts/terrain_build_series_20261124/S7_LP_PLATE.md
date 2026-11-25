# S7. LP manifest, plate run, verification and review

**Goal.** One reproducible build of Lishan and Palantine: 50 m land and islands, final shore, 250 m shelf to the break, 1 km basins, with every current LP ruling carried and tested, independently read back, and put to the author.

**Read.** Stages S2 to S6 results, `GLOBE_FINISHED_PRODUCT_CHARTER_2026-10-29.md`, `TESTING.md`, the retention registry.

## Before the request

1. **Carry-over closed.** Every current LP row is carried, with its ruling test passing on fixtures, or is closed by the author. Print the list. A row still uncarried blocks the plate; it is not accepted past.
2. **Every class bound to an operator and a qualified bank**, or covered by the narrow labelled fill the author allowed for named plains, alpine and fjord cases, with its proof.
3. **Manifest at 50 m.** Exact stage identities, seeds, controls, registry hash, tile plan, retained fields, expected time, peak and bytes from measured tiles. Disk and memory headroom checked at launch.
4. **Dry run of the tile plan** with no heights: every tile has its exits, every dependency resolves.
5. **The request to the author**: scope, cost, what will be retained, what the review will show, and that it releases one plate build and its layouts.

## The run

- Through the S4 entry point only. Detached, with checkpoints. An interruption resumes; it does not restart.
- No change to any operator, control or row during the run. A defect found mid-run stops the run and goes to a fixture.

## Verification

1. **Ruling-test runner over the whole plate.** Every row: pass, fail or not applicable, with the measured value. Any fail is reported as a fail.
2. **Independent readback**, by code that shares nothing with the constructors: fixed controls exact, drainage to named terminal waters, seams, shore, depths, datums, masks.
3. **GIS readback** in ArcGIS Pro: land, water identities, depths, river endpoints, lineage.
4. **Morphology** by the pinned referee per class, and the novelty check against the banks.
5. **An audit with prompt v6** by a session that did not build the plate.

## Review

Plates for the author: the whole sheet, each class beside its examples, each named authored feature with its ruling quoted, and every failed or unmeasured ruling listed. Each carries a locator, scale, latitude and longitude, a legend and the question. The author's answers are written as rows in the same turn.

## Pass

The author accepts the plate, or names what must change. Accepted terrain is recorded as accepted by the author, with the build identity. Nothing else is called accepted.

## Stop

- A ruling test fails on the plate: do not ship around it. Fix at the operator on a fixture and rebuild the affected tiles and their dependents.
- The plate meets every test and the author says it does not look right: the author's eye decides. Diagnose shape, not numbers.

## After acceptance

Publish the build identity and retained inputs. Run hydrology and climate on it (the tuned second pass as the baseline for the first pass on new terrain), then one refinement pass, and recompute what the refinement touches.
