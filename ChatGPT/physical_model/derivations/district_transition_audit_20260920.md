# District-transition audit: method and reproducibility

This is an audit, not a physical terrain formulation. It makes no new empirical terrain-parameter choices.

Producer: `ChatGPT/physical_model/scripts/audit_district_transitions_20260920_v1.py`. Evidence: `ChatGPT/physical_model/outputs/district_transition_audit_20260920_01/`. Current inputs selected through the manifest: districts v6, partition v3, heights v13, registration transforms and fitted Polnaria azeq geometry.

## Measurements

- Stream NumPy ZIP members in 96-row strips, matching the producer's block size. Count land_final, lake_id>0, treat in {4,5}, and treat==6 in every full block. Count leftover bottom/right land pixels separately. The native land-domain mask includes lake surfaces.
- Missing instance: `(district > 0) & (instance == 0)`. Incomplete land-domain coverage: count native land_final pixels in district-zero blocks, plus cropped strips; this is not automatically unclassified dry land or an authority to fill source-mask artifacts.
- District connectedness: flood-fill each nonzero instance with eight-neighbour adjacency, matching the producer's generous connectivity. Persist sizes of all disconnected pieces; do not silently split them.
- Adjacency: distinct positive instance IDs sharing a north/south or east/west block face. Count a sorted ID pair once, with shared face count. Coast/water, missing-ID and corner-only contacts require separate final interface handling. Suggested join categories are proposals, not inferred local geological facts.
- Position: block-centre source coordinates `(block_index + 0.5) * 96 - 0.5`. Use the live NativeTransform and PolnariaAzeq class definitions unchanged via AST extraction, with NumPy and canon constants injected. This avoids importing unavailable scipy; it does not substitute a new registration.
- Planetary geometry: R=10,509 km, latitude frame +/-84.375 degrees from the current constants document and shared metric code. km/degree=2*pi*R/360. Native cell area from the determinant and latitude; approximate block area = centre cell area * 96^2.
- Rotated-sheet diagonal: if J maps native steps into world-pixel coordinates and B=diag(NS_km,EW_km)J, the local length for native direction v is `||B v||`. The engine substitutes `sqrt(||B e_y||^2 + ||B e_x||^2)` for either diagonal, omitting the cross term. Compare this assumption against both actual local diagonal families. These are local metric approximations; final validation should use great-circle edges.
- Cold classification: compare actual centre latitude against the producer's row-centre shortcut at the existing 55-degree cutoff. This cutoff is inherited from the generator/correction data, not an audit proposal. For D13 report cold block counts and actual lake-pixel occupancy weighted by block-centre area. Do not override author-designated glaciation.
- Author-correction overlap: compare preserved instance footprints to final classes. Newer directives may supersede older ones; class differences are not automatically failures. The report explains the AU case explicitly.

No tolerance or frequency for exceptional geography is calibrated here. No per-class quotas, material constants, or interpolation widths are invented. Four-block and 250-block cutoffs are inspected producer choices, not recommendations.

## Counterexamples

`probe_district_execution_20260920_v1.py` extracts the unmodified bodies of steepest_receivers, incise_implicit, diffuse_volume and derive_diff_substeps, removing only JIT decorators. It records the engine source hash and runtime. Its synthetic heights are illustrative test inputs, not candidate settings.

1. Use the largest local diagonal discrepancy on current Sironia district blocks. Choose one cardinal and one diagonal drop such that their rankings differ under actual versus assumed lengths. Assert different receivers. The report records the complete surface and coordinate.
2. Verify monotone scalar incision on a three-cell chain, then pass a spatial K array to reproduce the unsupported scalar interface.
3. Diffuse a tiny valley with a protected upstream cell and high lateral banks. The chosen downstream difference is small so the test exposes an inversion mechanism without a parameter sweep. Preserve before and after arrays in JSON.

These tests do not certify compiled numba behavior, end-to-end erode(), or production frequency. The bundled environment has NumPy/Pillow but not numba/scipy; nothing was installed. The execution host must add these fixtures to its compiled test suite.

## Artifacts and preservation

- `audit_results.json`: all per-sheet metrics and correction overlaps.
- `*_audit_fields.npz`: small block fields used by audit/plots; `_meta` states limits and provenance.
- `boundary_worklist.json/csv`: 552 inspectable pair tasks.
- `source_snapshot/`, `input_provenance.json`: full SHA-256 for small scripts/docs/district inputs, native field paths with archive size and member CRC/size. Native ZIP CRCs identify members but are not cryptographic generation certification. Large rasters were not copied.
- `execution_probes_v1/`: preserved numerical examples and producer.
- `review_maps_v2/`: final readable audit plates, rendered from persisted fields. Original plots retained; v2 fixes legend clipping on shorter sheets without rerunning the mask audit.

Commands use the installed bundled interpreter:

```powershell
& 'C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' 'ChatGPT/physical_model/scripts/audit_district_transitions_20260920_v1.py' --out 'ChatGPT/physical_model/outputs/district_transition_audit_20260920_NEW'
& 'C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' 'ChatGPT/physical_model/scripts/probe_district_execution_20260920_v1.py' --audit 'ChatGPT/physical_model/outputs/district_transition_audit_20260920_NEW'
& 'C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' 'ChatGPT/physical_model/scripts/render_district_review_20260920_v1.py' --audit 'ChatGPT/physical_model/outputs/district_transition_audit_20260920_NEW'
```

Every producer refuses an existing output directory. Production generation and root authority files remain read-only in this audit.
