# S2. Ruling tests

**Goal.** Every ruling with a measurable statement is a test that runs on produced terrain. A surface that breaks a ruling cannot be reported as passing.

**Why.** The gate checks that work on a place has the ruling among its inputs. It does not check the output. Before 24 November no test in the suite cited a ruling. The join pilot passed 29 checks with its mountain front on the wrong side.

**Read.** `obligations/README.md`, `terrain_progress_audit_20261124/CARRY_OVER_LP.md` (its last column names the test for each group).

## Work

1. **One module, `world_model/ruling_tests.py`,** with a function per ruling kind taking a surface, its frame on the sheet and the registry row, and returning pass, fail or not-applicable with the measured value. Kinds to start with:
   - a water surface level within the 3% allowance (R23) of its ruled value, and level across the body;
   - land around a lake at the surface plus 35 m as a ring mean (R12-2);
   - no lake cell adjacent to the sea, and the two R13 water bodies connected to the ocean with a sill at 170 m;
   - a range's steep side on its ruled azimuth (cross-range asymmetry measured on the surface);
   - no sea cliff above 1,100 m; cliff share of coast by sheet (R96);
   - a floor inside mountains not below its ruled minimum, exemptions applied (R121-2);
   - a drop of about 400 m in five steps inside the falls box, steps 1 and 2 apart, steps 3 to 5 close (R138, R139);
   - a strait section: Minith's throat length, passable width, shoulder depths and floor (R42-1);
   - a routed basin reaching its named receiver by descent; a kept closed basin staying closed;
   - a drawn feature present: a stroke reaching the coast, a pass with one proven route, an island with its count and identity;
   - a region label resolving to its ruled kind.
2. **A runner** that takes any saved tile or unit, finds the rows whose locators overlap it, runs each applicable test and writes a record. It runs in the verifier of every real unit and is part of the acceptance record of every plate.
3. **Fixtures first.** For each kind, one small manufactured surface that passes and one that fails for the right reason. These go in the suite. No world rasters in suite tests.
4. **Bind tests to rows.** Add a `ruling_test` field to each row naming the kind and its parameters. A current row with a measurable statement and no test is listed in the runner's record as untested.
5. **Run the tests on what exists.** The 1 October base (geography rows only), attempt 23 and attempt 26. Report the failures as they are. They are expected: nothing has carried these rulings yet.

## Pass

- Every kind has a passing and a failing fixture in the suite.
- Every current LP row is bound to a test or carries a stated reason it cannot be measured.
- The runner's record on attempt 26 reports the front-side failure on LP-E008. If it does not, the test is wrong.

## Stop

- A ruling whose wording cannot be turned into a measurement without choosing a number the author did not give: do not choose. Record it as needing the author's number.

## Not in this stage

No carving, no fitting to make a test pass, no change to any registered range.
