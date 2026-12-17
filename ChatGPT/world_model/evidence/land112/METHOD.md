# LP regional relief construction and readback

## Inputs and comparison

regions_r1 reconstructs the open107 fields from the coupled regional archives and checks all test109 member elevations. Each of five rectangles extends 14 native samples beyond the complete upstream subtree including both donor groups. Each contains the original receiving domain and the surrounding terrain. The five locations are separate bounded tests. They are not a continental solve.

The nest110 local sites retain their original indices. Each native contributing cell owns fine samples on its footprint with deterministic ownership at ties. The total contributing area of each parent is redistributed by physical cell area. Each pass verifies the same two inflows and ten-step sediment series against nest110. The 4,448 fixed transects and offsets remain identical. The mobile cohort can change in number and location. Sampling is 2× and 4× on both axes. The same two seeds are used across new runs, but field phases differ from slope111 because the new coordinates are global.

## Changes

1. Reproduce the previous midpoint substrate from saved arrays. Its face diagonal always favored the lower endpoint. In sloping terrain that repeatedly depresses the same part of each native square. Equal midpoints lacking their own lower neighbor were omitted by the older mesh. Both operations occurred before erosion.
2. Construct a complete rectangle independent of drainage membership. Normalize a Gaussian substrate over editable land and sample it with cubic interpolation. Restore fixed controls. Evaluate oblique relief in three-dimensional planetary coordinates, independent of panel origin. Use channel accumulation and physically scaled transverse distance to form valleys and interfluves. The initial experiment used native accumulation, the later two use provisional fine-grid drainage over the rectangle.
3. Certify descent from required heights through the original escape chains. Apply the final minimum grade only to the receiving footprint after building the relief. The first build allowed a one-sided change along that footprint. The second and third share the final boundary through erosion and propagate the grading adjustment into adjoining terrain over a 2.5 native cell halo. This is one-way terrain and sediment coupling. The upstream series remains fixed throughout.
4. The third build relaxes curvature in the elevation correction surrounding fixed paths and runs another interfluve construction on the provisional connected surface. Both changes affect the result. It is a combined test, with more relief added before erosion. No erosion coefficient or lighting adjustment is used to recover detail.
5. Run ten steps of the previous implicit incision and sediment kernels, coefficient 7.5 and exponent 0.45. Read the saved arrays in a separate worker. Check complete finite fields, receiving sample footprints including ties, fixed heights, physical area accumulation, strict descent, fixed terminal stage and net sediment balance. The rectangle includes context outside the erosion experiment. Only the receiving catchment is scored for routing. Adjoining donors are included in the regional relief and deliver the previous inflow series.

## Measurement

The phase metric uses identical supported three-point stencils shared with slope111. For each axis it takes absolute second differences, clips at the 95th percentile and groups by fine index modulo refinement factor. Sum the two ranges of phase means, in metres. A large value indicates repeated differences in curvature at the native cell interval. It cannot rule out all forms of directional bias. The stages are original midpoint subdivision, previous eroded terrain, smooth replacement substrate, proposed profiles, graded heights and eroded heights.

The normal-light rasters use valley87's exact illumination, palette and local exposure at native resolution without terrain exaggeration. Each shows the complete rectangle including the adjoining context. The mobile sample requires contributing area of 10–100 km² and two side samples at one native step, each at least 1 m above the center for a pass. The 2 km measure follows qualifying connected downstream sections. Read comparisons together with the matched fixed-section rates. The number of mobile sites changes when paths move and the footprint fills.

Source fragments and exact supervised worker snapshots are retained. The three construction/readback pairs are build_r1/audit_r1, joint_r1/review_r1 and fit_r1/verify_r1. No accepted terrain or author input was edited.
