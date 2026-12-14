# LP-E031 · matched solver test

Does coupling both banks to their common bed during drainage enforcement preserve more continuous valley definition than C-053 or an otherwise identical solver without coupling?

## Design

Start both arms from the same C-053 terrain and its unchanged pre-enforcement proposal. Measure displacement from C-051 using the fixed C-050 receiver graph. Keep all wet and boundary heights and mapped beds fixed. Only minor tributaries draining 0.16 to under 1 km² are fitted.

For each station use its main upstream branch and downstream path to orient the section. Sample both sides by bilinear interpolation at distances proportional to the flow-dependent proposed width. Two operators measure bank height relative to a common floor and the easing of grade over the shoulder. Spread their residuals back to the participating cells, normalize overlapping contributions and smooth over 65 m. Alternate these corrections with eight sweeps of the downhill inequalities for ten iterations. The control suppresses only the paired corrections.

In the final test the solver constrains the resulting heights, reduces fine errors relative to the proposal and constrains again. It combines the two feasible displacements with weights 0.25 and 0.75. Linear half-space constraints make this combination feasible in exact arithmetic. Recompute the graph from saved elevations to catch numerical violations.

## Evaluation

Independent stations use fixed offsets from the bed. At 50, 150 and 250 m, compare successive 100 m grades. A paired break requires both grades to ease and mean elevations at 150, 200 and 250 m on both sides above the bed. Sustained runs require positive inner grades and breaks at six consecutive stations. The normal-light check separately requires two rising sides and an absolute interflank contrast of at least two grayscale levels at all six stations. It depends on aspect. Overlapping starts are descriptive counts. The other three quadrants are spatial cross-checks on this panel, not independent districts.

Keep the C-053 verification thresholds for relief within 5% of C-050 and fine texture at most 2% above C-051. Compare median shoulder rise and change of grade to C-053. A smaller error against the design is not enough to establish a visual gain.

The first run fitted rise alone. It reduced mean absolute bank error from 1.665 to 1.257 m but increased the southeast texture residual to 0.510 m. Adding shoulder shape and a final correction brought texture down to 0.443 m. Median rise fell from 5.492 to 5.433 m and sustained contrast fell from 1,011 to 945 runs. The last test relaxed the final correction and gave bank height more weight. Each version has its own matched control.
