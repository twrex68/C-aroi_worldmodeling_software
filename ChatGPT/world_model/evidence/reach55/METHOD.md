# LP-E031 · Reach test design

## Scope

Test on the connected 64 km LP-E031 terrain at 50 m spacing. Extract the original 40 km square after fitting, with unexaggerated northwest light. Use C-053 and its saved pre-enforcement design as the common input. C-050 is the drainage and relief reference. C-051 is the texture reference. This is one real district.

## Construction

1. Use the verified downhill graph to identify minor channels draining 0.16 to under 1 km². Start new reaches at heads, junctions or about 550 m along a path. Derive tangents from the main upstream path and the downstream path. Exclude incomplete cross sections at the panel boundary.
2. Apply 18 trial sweeps of the flow inequalities to the proposed displacement. Measure both flanks of each trial reach. Compare the nominal width, 83% and 118% widths, and two rotations of about 12° each at nominal width. Choose the least costly geometry, weighting the worst station more than the mean and penalizing unnecessary changes. The trial estimates what survives projection. It does not prove feasibility.
3. Form sparse bilinear operators for inner rise, change of grade and height above the common bed. Bound the desired changes using the trial response. In ten alternating steps, give weak stations within each reach additional weight, spread corrections over nearby samples and reapply the flow inequalities.
4. Project against the original C-053 downhill choices. Limit short-wavelength projection effects while retaining broad hillside tilt, project again, then apply a fraction of the feasible displacement. Recheck the rounded heights in downhill tie order. Restore any affected neighborhoods to C-053 until no further correction is needed. Recompute the complete drainage graph and compare the saved surface independently.

The matched control uses the same station set, reach boundaries, weak-station weighting, smoothing, protection and projection steps with nominal widths and orientations throughout. Its comparison with C-055 isolates adaptive geometry. The comparison with C-053 tests the combined method. No district coordinates, review pixels or lighting direction enter the solver.

## Evaluation

Readback uses fixed sections independent of the chosen widths and orientations. At 50, 150 and 250 m on each flank, check whether grade eases beyond 150 m. The paired measure also requires mean height at 150, 200 and 250 m above the bed on both sides. Sustained breaks require positive inner grades throughout consecutive sections. Six stations span at least 250 m.

The normal-light contrast check uses two rising flanks and a difference of at least two grayscale levels between them at every station for six consecutive stations. Count in each quadrant separately. Aspect affects this proxy. Overlapping starts are descriptive counts. The 32 C-054 probes are diagnostic examples of past losses, not a representative sample. Their identifiers appear only in the evaluation.

The existing diagnostic checks allow 5% drift in median 1 km relief against C-050 and C-053 and at most 2% above C-051 for the southeast median absolute residual from a 50 m Gaussian smooth. The candidate must improve median grade change and flank rise relative to C-053 and preserve the drainage graph. Visual acceptance remains with the author.
