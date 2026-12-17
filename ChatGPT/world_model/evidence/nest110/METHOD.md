# Nested catchment experiment

Reconstruct from the hash-checked test109 pre-erosion arrays. In each of the five distinct fixtures take the complete subtree closest to 5,500 cells by initial flow accumulation. Select two disjoint upstream donor catchments near 17% of the subtree each, with different downstream contacts. Compute ten steps of donor erosion on their original paths at fixed receiving stages. Replay their contributing areas as uniform runoff proxies and their exported sediment at the two contacts. The downstream domain reroutes every step. This is one-way coupling across adjoining subcatchments. It does not move material across divides or feed downstream changes back to the donors.

Retain original nodes, then insert edge and diagonal midpoints recursively. Select the lower-endpoint diagonal on crossing faces. Exclude unsupported level midpoints before distributing area conservatively from parent nodes. Maintain original fixed samples, the two port heights and a single outlet. Distances use the LP transform and great-circle metric. All new relief starts by interpolation, so this isolates numerical refinement without generating new subgrid terrain. Boundaries and original controls constrain migration. No new randomness or direct bank carving.

Reuse implicit stream power, coefficient 7.5, exponent 0.45, ten unit steps and the test109 sediment rule, including the fixed-donor deposition restriction. These steps have no assigned geological duration. The comparison arms are

- **Shared** passes both upstream supplies and permits local deposition.
- **Local** supplies upstream water alone and permits local deposition.
- **Bypass** passes all sediment downstream without deposition within the receiving domain.
- **Distance** replaces 0.32 per step with 1 − 0.68^(1/f), where f is the refinement factor. This preserves the uncapped fraction over a native step in the same direction. Diagonals, grade and available accommodation still matter. This tests resolution sensitivity of the fraction alone.
- **Intercept** counts and removes outgoing sediment at each crossing from below 10 km² to at least 10 km² of contributing area. Water continues. This isolates supply from small headwaters inside the receiving domain.

Measure the fraction of small-channel sections with both side samples at least 1 m above the center. The transverse offset and direction of each fixed section stay identical across grids. The mobile cohort uses current 10–100 km² accumulation and direction at each step, at the same nominal native offset. Membership changes. Neither measure establishes bank width or visual acceptance. Light contrast is an ancillary normal-light gradient proxy.

Each step checks drainage and mass conservation. verify_r1 independently reads the 60 outputs of nested_r1 and distance_r1, comparing base arrays, inlet series, receiver adjacency, strict descent, local accumulation, fixed heights, outlet, net sediment balance and fixed section counts. head_r1 adds 15 interception controls with in-worker net mass checks including intercepted export. Worker snapshots are the exact executable sources. See jobs.csv and identities.csv for receipts.
