# S4. Production route: drainage controls, tiles, dispatch, joins

**Goal.** One supported entry point builds any LP tile from the binding table and the registry's controls: trunk-rooted overlapping tiles, district dispatch inside them, joins at shared heights, journal and restart. Drainage follows the author's routing.

**Why.** Attempt 26, the only real two-district join, ran from an evidence script (about 42,900 evidence lines against 1,270 module lines in that window). Its drainage targets were the low points of the old surface, which the author has ruled a pilot convenience. Decision 7 is answered: yes to trunk-rooted tiles and dispatch, yes to valleys crossing tile edges at shared heights.

**Read.** `LP_BUILD_PLAN_UPDATE_2026-11-24.md`, `evidence/jn21/REPORT.md` and `candidate.py`, `evidence/pr21/REPORT.md`, `district_carver.py`, `network_first.py`, the carry-over group "S4 Drainage routing controls".

## Work

1. **Controls come from rulings, heights from carvers.** A real-unit request takes, from the registry and the binding table: authored water levels, summit data, floors, limits and positions. Heights read from the 1 October surface are placeholders inside the tile. Remove every code path that holds parent heights as exact controls, except where a row gives a height.
2. **The drainage skeleton first.** Build the sheet's trunk network from the author's routing before any tile: each routed basin to its named receiver (R127, R128, R130), kept closed basins closed (P2, and P1 and P4 as the author settles them), outlets for every other closed mountain basin over 1,000 km2 (R117-9), the drawn through-rivers when supplied, the Carrand connector and falls as fixed courses, and at least one super river left to the hydrology (R97). A drawn course is a direction; the path meanders (R25-4). This skeleton is saved, versioned and reviewable on its own.
3. **Tiles rooted on trunks.** Tile boundaries follow the skeleton so that a tile's exits are trunk crossings with shared heights. Overlap carries the halo each operator needs. A tile writes only its owned interior.
4. **Dispatch.** Inside a tile each block is built by the operator its binding names. A missing operator refuses before construction. Roles (front, hinterland, margin) are passed, not inferred.
5. **Move the join.** Carry the pilot wiring from `evidence/jn21/candidate.py` into `district_carver.py` with the journal and the retained-field schema. Prove it on the two pr21 crops through the supported entry point: both dispatch orders, one interrupted run, identical bytes. Do not replay attempt 26 as a production case: its mountain side has the wrong role.
6. **Gate and tests in the route.** The entry point takes the round's declared regions, calls `require_inside`, and its verifier runs the ruling-test runner on every saved unit.
7. **Costs.** Measure whole-producer time and peak per tile at two sizes. State bytes per cell retained and decide the retained fields. Draft the 50 m manifest that replaces the 25 m planning manifest.

## Registry rows this stage carries

The eight drainage rows of the carry-over list (the Lishan and Palantine routing, R104-4, R97, the three Riftlands rows as inputs for the hydrology layer). Each changes carrier when the skeleton holds it and the routed-basin test passes on the skeleton.

## Pass

- The skeleton reaches every named receiver and leaves no routed basin closed, checked by code that shares nothing with the constructor.
- The two crops reproduce bit for bit through the entry point, in both orders and after an interruption.
- A request that holds a parent height as a control without a row is refused.
- Suite green; attestation written.

## Stop

- A routing ruling that cannot be met without cutting through an authored feature: show the author the overlap and the alternatives. Do not route around it silently.
- Two failed fixes on the same defect across rounds: stop and diagnose.

## Needs from the author

P1 and P4. The through-rivers at the author's pace; the skeleton is built so that they can be added.
