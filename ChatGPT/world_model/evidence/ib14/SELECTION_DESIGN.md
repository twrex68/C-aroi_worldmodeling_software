# Fixed-forest selection diagnostic

Serves the S1 initialization defect. The leaf-first candidate is not a repair:
on the unchanged 33 by 33 fixture its slope median falls from 0.118593 to
0.018106 degrees. Retain it as a negative result. No production integration.

The next discriminating oracle minimizes sum((z-request)^2) on exactly the
existing forest, closed intervals, fixed cells and positive witness drops.
Clarabel is installed and is used only on the 1,089-cell analytical fixture.
This does not authorize a large sparse solve or a real terrain candidate.
Float64 optimum and subsequent representable-feasibility correction are reported
separately. If this also destroys variation, stop changing selection and return
to path construction; do not install another heuristic.

If the oracle supports this direction, the proposed scalable implementation is
bottom-up tree pooling, not a full-grid sparse quadratic program. Subtract the
cumulative root-to-node witness drop to make each parent <= child constraint.
Every node starts as one block with its original request sum/count, intersected
bounds and bounded mean. Process children before parents. Repeatedly merge the
current block with its lowest-valued adjacent child block while their values
violate order. Merge its frontier with that child's frontier. A meldable min
heap, stable node-ID ties and disjoint block representatives avoid scanning or
copying whole subtrees. Restore cumulative drops, then apply the unchanged
float32 feasible selector and measure its correction. No exact float32 optimum
is claimed. Fixed singleton intervals and closed bounds remain mandatory.

The priority-order requirement follows the tree pooling discussion in Stout,
Strict L-infinity Isotonic Regression, section4.2, and its cited L2 tree result:
https://web.eecs.umich.edu/~qstout/pap/StrictIso.pdf
The bounded-loss extension and rounding behavior require independent numerical
oracles; the source alone is not a proof of this implementation.

Before adoption, test independent quadratic optima on branching forests, chains,
multiple roots, fixed interior nodes, active lower/upper bounds and unequal
drops. Compare default outputs bit-for-bit. Confirm linear array storage and
measure one bounded analytical scale case. Keep one selection lever only;
request clipping, forest search, budgets, seed and source targets are unchanged.
