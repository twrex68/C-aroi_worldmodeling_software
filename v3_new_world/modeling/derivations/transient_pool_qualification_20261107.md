# Below-sill water qualification — 7 November 2026

Reuse `cearoi_route_v3.lake_level_pool` and derivation44 section4. Its equation
is dS/dt=I-E-Q, Q=C w max(h-h_sill,0)^1.5. Route4 adds an opt-in test of
the same implicit equation using an explicit monotone stage-storage table
S(h), an explicit initial volume, durations and net phase input. It changes
none of route3's functions and is not wired into terrain admission.

For a substep, solve S_new + dt Q(S_new) = S_old + net_volume. The left
side is monotone, so bisection between zero and the available volume is
well-defined. If net losses exhaust storage, report the unmet loss separately;
do not invent negative physical water. Reject stages above the verified bank
table; do not extrapolate a receiving bank or silently clip overflowing water.
No periodic mass rescaling is allowed. Report every unmodified mass residual.

Units: S in m³; h in m; dt in seconds; w in m; C in m^0.5/s. The source
legacy value C=1.7 is used only for controlled equation tests, not adopted as
a calibrated small-valley coefficient. Stage-storage interpolation is linear
between explicitly supplied knots; tests use exact constant-area and stepped
area geometries. Transient substep sensitivity is reported, not hidden by
annual conservation.

**Limits:** one hydraulically connected pool, not a depression hierarchy.
A component's final spill envelope may contain several basins separated by
lower internal sills; its all-cell hypsometry is not proof that water reaches
every low cell before those sills spill. No actual saved Cëaroi multi-pit
component is fed into this kernel without that proof. No bed, lake ID, climate
freeze, outlet or author feature changes. All original terrain is immutable.

[Barnes, Callaghan & Wickert2021](https://esurf.copernicus.org/articles/9/105/2021/)
was already identified on3November and is reread here for this distinction:
storage, spilling and merging must retain basin connectivity; global filling
is not a sufficient water-volume solution. This patch is the existing
level-pool equation, not an implementation or adoption of Fill–Spill–Merge.

Qualification: empty below-sill pool, exact no-outlet storage, connected
stepped-area truth, drought/unmet loss, steady analytical weir outflow, legacy
periodic output parity at constant area, independent scalar root, substep
sensitivity, and refusal of unknown geometry or bank overrun. Actual local
runoff must come from frozen approved forcing on qualified fine terrain;
old native accumulated discharge cannot be reused as new fine-catchment inflow.
