# Diagnostic figures

- [01 Fjord stages](01_fjord_stages.png): the same ET southeast location from baseline through m2 stages, plus the cached Norway comparator.
- [02 Outlet stages](02_outlet_stages.png): a major unresolved-basin neighborhood, including the interior passes and final surface.
- [03 Canyon and ranges](03_canyon_and_ranges.png): before/after canyon context and a range/interior-valley neighborhood, with Colorado plateau and central Andes references. These regional reference windows are not a direct pixel-match target or a complete Grand Canyon validation.
- [04 Reference diversity](04_reference_diversity.png): Alps, Himalayan front, Ethiopian rift, Iceland, Hawaii and Tibetan interior at one physical footprint.
- [05 Locator](05_sheet_locator.png): the numbered ET panel centers on the native sheet.

Each analytical panel is 480 × 480 km in a local spherical azimuthal-equidistant view, with 2 km output cells and nine bilinear subpixel samples per cell. Earth uses radius 6,371.0088 km; Cëaroi uses 10,512.07 km. This keeps the physical feature scale comparable rather than equating latitude degrees on two different-size planets. The ET source transform is explicitly checked to have zero rotation/no reflection; the code is deliberately not a general replacement geometry library.

The output has 240 × 240 data cells, displayed at 480 × 480 pixels with nearest-neighbor pixel doubling. No extra landform detail is created by that enlargement. The approximate cell averaging is appropriate for visual diagnostics, not a conservative hydrological remap or a precision source-resolution estimate. All panels use the same fixed 0–6,500 m tint and northwest illumination at 40° altitude with 1× vertical hillshade scale. At this scale narrow or weak terrain details can be subdued; native/local profiles remain necessary for acceptance.

Grey means outside cached coverage. Blue means sampled elevation ≤0, not a separate water-body classification. Lake surfaces above sea level are not automatically colored blue. Coordinates use signed latitude and the project's 0–360° east-longitude convention for ET; Earth reference longitudes use their cached signed values. Negative N/E values indicate south/west.

The Norway panel compares organization, branching and spacing. Its lower Earth heights are not proposed replacements for R94/R125. The m2 district is before the future R117 sea-opening phase; its repeated upland valley structure is the current issue. No generation beyond m2 is represented.

The figures were generated from saved numerical arrays by [render_diagnostics.py](../code/render_diagnostics.py) and visually inspected. The long-path photo inventory limitation does not affect them.
