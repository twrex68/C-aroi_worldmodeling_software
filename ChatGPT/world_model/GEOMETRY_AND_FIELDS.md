# Seasonal fields, sparse rivers and geographic coordinates

These implementations are reusable, standard-library code. Cëaroi names, paths, 16 phases and a 620-Earth-day year belong to the separate legacy trace adapter. No inherited terrain/climate kernel has yet been switched to these interfaces.

Continuation: [registration and numerical operators](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/REGISTRATION_AND_NUMERICS.md>) now adds the explicit native chain, fitted polar adapter, small primitive payload reader and discharge-volume integral. Statements below about those adapters being future work describe this guide's earlier milestone; the current handoff controls implementation status.

## Seasonal and field interfaces

`PhaseAxis` declares world/axis identities, a period in seconds, strictly increasing interval edges from zero to that period, an epoch description and authority. Unequal intervals are supported. `validate_world` requires exact agreement with the explicit world year; it does not guess a day length or rescale intervals. At most 4,096 intervals are supported by this version.

`aggregate(values, meaning=...)` adds interval totals, or takes the duration-weighted mean of interval means. It refuses stored end-of-interval states and other meanings. With intervals of 10, 30 and 60 seconds, mean rates 30, 2 and 1 yield 4.2; interval totals 30, 2 and 4 yield 36. Annual maxima, snow storage, water balances and changes of units need their own explicit operators. A mean discharge is not itself a transported volume; multiply it by its declared interval duration in a quantity-aware consumer.

`TensorFieldSpec` declares exact ordered axes, layout, quantity, units, world/grid IDs, dtype/storage order, temporal meaning, datum where applicable, validity identity and a coupled index identity for sparse fields. It supports:

- Grid arrays with row/column axes and an optional phase axis, in the declared order.
- Indexed grid arrays with an entity axis and optional phase axis. The entity count must match `CellIndexSpec`; river phases are R×K when declared that way, never automatically reshaped to K×H×W.
- Coordinate/forcing arrays on named axes, such as latitude rows or phase×latitude radiation.

Temporal meanings are `static`, `interval_total`, `interval_mean`, `interval_end`, `cycle_total`, `cycle_mean` and `cycle_maximum`. A phase axis must accompany an interval meaning. Cycle aggregates still bind to their period's `PhaseAxis`. Unknown schema keys/types, transposed shapes, storage-order differences, wrong worlds/grids, missing phase/index bindings and unsupported dtypes are refused. Zero entities are supported for an empty river network. Vector component frames, hierarchical tiles and unstructured meshes require subsequent schemas; this version refuses a component axis.

`CellIndexSpec` accepts explicitly typed signed 32/64-bit C-order indices. A cell index is `row * columns + column`. It checks exact index headers and offers budgeted small-list validation for integer range, representability and uniqueness. It does not load or stream million-row indices. Receiver sentinel semantics and routing-cycle checks still need their own numerical adapter.

`validity_asset_id=None` explicitly means every supplied element is valid. With an identity, the consumer must resolve and validate that mask, including any broadcast relationship. Neither form interprets zeros as missing values. Unit and datum strings are declarations: the types do not perform conversions, prove physical meaning or approve terrain. Call `validate_world`, `validate_bindings` and `validate_header`; each addresses a different boundary. Mask payloads, finite values and conservation remain numerical gates.

JSON constructors use `seasonal-axis-v1` and `tensor-field-v1` with exact keys. `AxisSpec`, `TemporalSpec` and `CellIndexSpec` are typed nested records. Dataclasses are immutable. `ArrayHeader` remains the independent existing primitive-array header schema. The original two-dimensional `FieldSpec` API is unchanged.

## Geometry and support limits

`AffineRegistration` declares world/grid/registration IDs, shape, coordinate adapter, six affine coefficients and the origin's `center` or `corner` convention. Coefficient order follows the [GDAL geotransform equations](https://gdal.org/en/stable/tutorials/geotransforms_tut.html): X=t0+t1·column+t2·row; Y=t3+t4·column+t5·row. A corner-origin transform evaluates a cell center at row+0.5, column+0.5. Rotation/reflection are supported; dimensions and indexing remain independent of coordinate orientation.

`xy` and `row_col` have explicit sample reference and bounds checking. The inverse tolerates at most 1e-9 pixel of outward rounding at a mathematical boundary; forward input bounds stay strict. Singular or poorly conditioned normalized Jacobians with determinant magnitude at most 1e-12 are refused. This numerical support limit is not a physical calibration. `bounded=False` explicitly requests extrapolation. `validate_grid` compares all registration metadata; no file or newest-frame discovery occurs.

`GeographicGrid` requires degree coordinates and an explicit radius. It validates latitude bounds and a longitude span of at most one turn. Longitude output is normalized to [-180,180); inverse queries unwrap around the supplied frame center. At the full-world seam, the equivalent western corner is selected. `great_circle_m` computes the shortest spherical distance as R·atan2(|a×b|,a·b) for unit position vectors, avoiding acos precision loss near coincident points.

Axis-aligned longitude/latitude cell area is exactly R²·|Δlongitude|·|sin(latitude2)-sin(latitude1)|. Rotated degree-cell area is deliberately refused pending an independent spherical polygon/integration implementation. Large unrepresentable areas are structured refusals. Projected affine coefficients alone do not prove a projection's metric or datum.

`SphericalAEQD` supplies an explicit spherical azimuthal equidistant forward/inverse projection. The radius, origin, world ID and supported maximum angular distance are required. Earth/ellipsoid defaults are never substituted. In a local orthonormal basis, e and n are the target unit vector's east/north components; c=atan2(hypot(e,n), its center component); coordinates are R·c·(e,n)/sin(c). The inverse reconstructs the target unit vector from the central radial direction and the local tangent direction. North/south polar origins have the same declared easting/northing convention.

The local spherical/projected area ratio is sin(c)/c, approaching one at the center. `area_scale_at` returns that local ratio; it is not finite-cell area. Points outside the caller's declared radius are refused; the allowed maximum must remain below 180−1e-6 degrees to avoid the antipodal singularity. There is no ellipsoidal, vertical-datum, legacy registration-chain or raster-resampling implementation in this class. Scope and spherical form were checked against [PROJ's official AEQD documentation](https://proj.org/en/stable/operations/projections/aeqd.html) and [implementation](https://github.com/OSGeo/PROJ/blob/master/src/projections/aeqd.cpp). The maintained code uses a separately written vector construction; no PROJ source was copied or package installed. PROJ/pyproj comparison remains a useful later integration check if installation is approved.

## Evidence and Cëaroi connection

Independent fixtures use hand-calculated non-square affine maps, arbitrary-angle boundary inversions, exact equatorial/polar/dateline arcs, a whole-sphere and polar-cap area sum, north/south AEQD rings and separate trigonometric projection equations. They change radius, world year, phase count, interval length and datum profile. They also exercise malformed types, overflow, coupled sparse-index mismatches and unsupported geometry. The current [bounded fixture report](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/portable_fixtures_v4.json>) gives measured residuals and exact source/configuration identities.

The Cëaroi-only [trace adapter](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/model_update_review_20261009/tools/trace_pass1_pilot_v1.py>) applies these contracts to all eleven historical pass-1 river-index/phase-discharge headers and matches the explicit seasonal period to the world profile. Its grid IDs distinguish historical pass 1 from rebuilt candidate terrain. It declares registration and payload validation pending, rather than combining them silently. A separate trace reconstructs eight immediate Kal Ushar reads, including the lake-level file relocated by the exact move ledger. It streams hashes, executes no legacy source and loads no numerical arrays.

These fixtures do not demonstrate imported-map extraction, approval, topographic generation, scientific validity, useful fine map detail or complete second-world workflow. Those remain stage 3's exit proofs. Native affine-chain conversion, polar fitted-scale matching, mask/value/index validation and uninterrupted-versus-resumed numerical equality come before production integration.
