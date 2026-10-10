# Precision and uncertainty policy

The author accepted the October 10 consultation's uncertainty-budget direction: physically plausible, defensible geography; known area errors around 0.1–1% can be acceptable for the atlas. This is a product target, not a blanket relaxation of geometry, conservation, topology or author controls. The [consulting assessment](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/model_update_review_20261009/CONSULTING_REVIEW_2026-10-10.md>) records evidence, sources and qualifications. Specific product tolerances remain explicitly declared and reviewed.

| Contribution | Present evidence | Work priority |
|---|---|---|
| Native midpoint area arithmetic | Worst selected legacy difference 2.19e−9 relative; 240 comparisons across ten sheets | Adequate; no area-only terrain/climate rerun |
| Polar midpoint approximation | Worst of 24 present-fit samples 3.84e−10; not a global/coarser-grid bound | Sample-check actual grid/domain changes |
| Binary coastline interpretation | Inner boundary band 0.181–0.546% per sheet; half-band is a heuristic | Measure explicit fractional coverage and boundary sensitivity |
| Resampling/stitch area | Historical R43 full-cell coastal inflation 13.48 M sq mi | Conservative weights, seam ownership, tiny-island/channel checks |
| Registration | Exact recorded transform is reproducible; drawing/placement uncertainty is not a measured universal km range | Declare native/world alignment and actual feature support |
| Lake depth/storage/outlet law | Illustrative topographic prior permitted; no validated Carrand bathymetry/rating | Compare stated scenarios, honor authored surfaces and outlets |
| P/E/runoff forcing | Earth examples are method/time-scale-specific; Cëaroi bias uncalibrated | Declare sensitivity ranges, dependence and period/units |

Use the fast degree-affine formula in a bounded row/block consumer; keep `cell_area.py` unchanged as the reference. No special interval-area cache/streaming subsystem is planned. The cap belongs to reference calls, not to a production cell count. Bounded data reads/reductions remain necessary: a full Kethara float64 area array alone exceeds the current memory policy.

Separate three tests: **(1) accounting correctness** for fixed inputs, **(2) numerical discretization/solver accuracy**, **(3) sensitivity to uncertain physical/artistic inputs**. Every forcing case must independently conserve supplied water and actual storage within its declared numerical tolerance. A scientific range cannot excuse a missing term, double-counting, nonconvergence, invalid index or failed gate.

Initial ±10% P / ±15% E values may be explicitly labelled *illustrative sensitivity assumptions*, with wider or regime-specific cases where appropriate. They are not validated Cëaroi confidence intervals. Runoff responds to P and other states; retain that dependence. Record any P/E covariance assumption. If a case dries, spills or leaves rating support, report that result/refusal rather than forcing it into a finite symmetric error bar.

Report named low/central/high scenarios and the resulting lake-level/area/flow ranges with readable significant figures matched to their evidence. Keep full machine precision and IDs in scientific products for reproducibility. A range about zero, a threshold crossing or alternative topology needs an explicit label; percentages alone can be misleading.

Numerical work on a term more than 100× below a demonstrated dominant uncertainty is normally deferred. Exceptions are required correctness/integrity gates, accumulation/threshold effects, authored exact carry, severe local sensitivity or a cheap fix needed by the real pilot. Do not use this prioritization rule to skip provenance, unit/datum checks, acyclicity, schema validation or fixed-input conservation.

Land/lake fractions require a declared boundary interpretation, overlap geometry and source/destination coverage. Global preservation cannot hide opposite regional errors or lost small islands/straits. Compare the same covered domain; report clipped polar/export contributions separately. The consultant's ±0.5% resampling criterion remains a proposed product gate, not a proof from the inner boundary band.

Carrand is the first real system pilot. Its bed may be labelled **“illustrative bed, estimated from surrounding topography”** with a stated range and support limits. This approval does not establish a physical shoreline, navigable channel depth or a reconstructed bathymetry. Present physical reconstruction's additional data, implementation and measured-run cost alongside the approximation before a terrain/water product is adopted.
