# Cëaroi exact GIS conversion pilot

## ArcGIS status — 3 October 2026

**ArcGIS reader and rendering checks pass, with documented usage constraints.**
`ARCGIS_PILOT_STATUS_V1.json` is the current combined status. The reader checks
cover all 99 rasters; `ARCGIS_READER_ACCEPTANCE_V1.json` binds the preserved first
run and diagnostic run by hash. It covers 1,002 control points, the custom-sphere
distance, original and relocated VRTs, values/masks, coordinate definitions, data
types, and unchanged TIFF hashes. The subsequent visual review covers 14 map
exports. Neither result approves the provisional source terrain.

ArcGIS Pro 3.7.1901 Basic (`ArcView`) ran both checks inside the application.
Standalone ArcPy still fails to initialize its licence. The first report's 88/99
aggregate remains unchanged in `arcgis_pro_20261003_v1/`; it is superseded by the
combined interpretation, not silently rewritten. Two findings explain its failures:

- The harness queried the sphere radius on a projected CRS directly. Use
  `SpatialReference.GCS.semiMajorAxis` instead; all corrected radius checks pass.
- ArcGIS reads a rotated native TIFF through a north-up bounding grid. Array
  indexes and `GetCellValue` refer to that grid, not directly to native TIFF cells.
  An independent inverse-affine nearest-neighbour calculation reproduces **all 76
  diagnostic arrays exactly**, including masks, and all 392 diagnostic coordinate
  queries. Twelve queries sample an adjacent source pixel or NoData at an edge.
  All 392 native pixel-centre probes match exactly at both tested request sizes.

The evidence is `arcgis_diagnostics_20261003_v1/DIAGNOSTIC_REPORT.json` and
`GRID_INTERPRETATION_V1.json`. Independent WKT parsing also confirms the correct
radius and equivalent CRS definitions ignoring axis order for all 99 rasters
(`arcgis_pro_20261003_v1/REPORT_ANALYSIS_V2.json`). Explicit x/y probes verify
placement. No source or exported terrain was repaired or resampled.

For exact native point queries, derive x/y from the TIFF affine pixel centre, then
request a single cell centred there. Use the native cell sizes from the prepared
input record, and retain nearest-neighbour resampling:

```python
with arcpy.EnvManager(resamplingMethod="NEAREST"):
    value = raster.read(origin_coordinate=(x - sx / 2, y + sy / 2),
                        ncols=1, nrows=1, cell_size=(sx, sy)).item()
```

For full native arrays, GDAL/Rasterio's direct TIFF read remains the exact source
grid reader. Do not treat an ArcGIS north-up sampled array as that same native grid.
See Esri's [Raster class](https://doc.esri.com/en/arcgis-pro/latest/arcpy/classes/raster-object.html)
and [SpatialReference properties](https://doc.esri.com/en/arcgis-pro/latest/arcpy/classes/spatialreference.html).

**Rendering review completed:** `arcgis_build_review_v1.py` created the separate
`arcgis_visual_review_20261003_v1/Cearoi_Pilot_Review.aprx` and 14 map exports.
Eleven unique images were visually inspected; the remaining three are identical
duplicates. Maris TIFF/COG render identically, as do the master join and original /
relocated VRTs. Source-affine position checks corroborate orientation, including
Polnaria and the retained north-tip land. The constant valid-zero marine class
renders across the longitude seam, and its all-masked surface remains blank.
Negative land, synthetic BigTIFF and identifiers render as expected. All 99 TIFF
copies remain unchanged. Evidence is `arcgis_visual_review_20261003_v1/BUILD_REPORT.json`,
`RENDER_MEASUREMENTS_V1.json`, and `VISUAL_REVIEW_V1.json`; the build report retains
its historical pending-inspection field, superseded by the separate review.

**Longitude query constraint:** ArcGIS `GetCellValue` does not automatically wrap
equivalent longitudes into a raster's native unwrapped domain. The diagnostic
returned NoData for normalized aliases on the Sironia class and terrain windows.
Adjust a query longitude into the stored domain before reading. The all-masked
seam surface cannot demonstrate alias equivalence, since both answers are NoData.
Rendered continuity in the original domain is verified; interactive panning,
reopening, zooming and layer toggling have not been observed.

**Next:** QGIS reader and rendering acceptance remains pending. Keep production
conversion gated on accepted post-medium/fjord/bathymetry inputs. The existing
numerical reports and transfer ZIP remain intact; later ArcGIS evidence is saved
beside them rather than retroactively replacing packaged records.

This isolated tooling pilot consumes explicitly selected, frozen sources. It neither
modifies terrain nor promotes a generation. The existing b1 stitch is a provisional
test baseline with a known Maris water-identity failure and no finished marine bed.

## Scope

- Coordinate checks across all twelve source frames, including the Polnaria fit.
- Native elevation/partition windows, including rotated sheets, longitude wrap,
  polar terrain, negative land elevation and Titha's summit.
- Selected master-grid windows: separate continuous and categorical fields.
- Lossless tiled GeoTIFFs, coordinate definitions, source hashes and read-back checks.
- Separate synthetic tests for negative seabed, zero elevation, NoData and owner 255.
- QGIS/ArcGIS desktop checks are reported separately from programmatic checks.

No coastline smoothing, new bathymetry, full-world conversion or terrain repair is
part of this pilot. Native ocean zero placeholders are identified by the partition,
not by the sign or value of elevation. Inland water values represent surfaces.

## Environment

The author approved local installation and PATH additions on 2 October 2026.
The pre-install check found Python 3.12.14 and NumPy 2.3.5, but no accessible GIS
libraries. The project-local `.venv` now contains Rasterio 1.5.2 (GDAL 3.12.2),
pyproj 3.8.0 (PROJ 9.8.1), and SciPy 1.18.1. It reuses the existing NumPy through
system-site-packages. No package was installed into the terrain pipeline's Python.
`pip check` passed. The first network attempt was sandbox-blocked; the approved
retry downloaded binary wheels from PyPI. `INSTALL_REPORT.json`,
`ENVIRONMENT_AFTER.json`, and `requirements.local.lock.txt` retain the evidence.

Dot-source `Use-GisPilot.ps1` to put this environment's `python` and `rio` commands
on the current PowerShell session's PATH. Both were checked. The permanent user
and machine PATH entries were left unchanged. PROJ network access is disabled in
the activation helper; this custom sphere needs no external datum grids.

QGIS and ArcGIS Pro were not found on PATH, in the inspected conventional app
directories, or in the standard HKCU/HKLM uninstall registry entries. This is
limited discovery, not proof that no private installation exists. Neither desktop
application was launched or tested.

All runs go in new output directories and refuse to overwrite existing artifacts.
The frozen contract is `PILOT_CONTRACT.json`; failures do not relax its tolerances.

## Prepared state

`prepared_inputs_v1/SOURCE_LOCK.json` binds twelve native source frames and 57 input
files (about 2.58 GB at their original locations). Every source hash matched its
stitch manifest entry. Small metadata snapshots are under `prepared_inputs_v1/records`;
large source arrays have not been copied. `ENVIRONMENT_BEFORE.json` records missing
GIS libraries and the limited desktop-software discovery results.

## Executed result

**The programmatic pilot passed: 99 rasters, exact decoded values and masks.**
The converter is `run_pilot_v3.py`, using `crs_adapter_v2.py`; the independent verifier
is `verify_pilot_v3.py`. Current results are in `outputs_v2/VALIDATION.json`; the
source/export contact sheet is `outputs_v2/REVIEW_v2.png`. The review was visually
inspected. `outputs_v1` remains as the earlier numerical success and portability
diagnostic record; use version 2 for application testing.

- 34 native-window rasters: 17 surface/partition pairs across all twelve frames.
- 60 master-window rasters: all twelve fields at five locations, including a tile join.
- Two source tiles for a relative-path VRT; one COG; two separate synthetic fixtures.
- All 864 frame-coordinate probes passed the frozen 1 m / 1e-6 pixel tolerances.
- 25 coordinate probes per exported raster also passed; worst measured positional
  error across the checks was below 0.05 mm. This measures conversion error only,
  not the geographic accuracy of the authored source material.
- The lossless COG copy, forced BigTIFF, VRT join and relocation, valid zero values,
  negative land values, owner 255, units, and custom-sphere measurement all passed.
- Referenced numeric inputs, geometry, master tiles and frozen metadata retained
  their hashes. Terrain was not modified.

The selected Sironia longitude-seam window contains only masked marine placeholder
cells. It proves the seam's coordinates and masks, not visible land across the seam.
The south-polar and northern-tip windows contain real terrain. Synthetic bed values
exercise the file format only; they are explicitly separated from real source data.

The first execution stopped before writing rasters because two live authority
documents advanced during the independent terrain work. `ATTEMPT_01.json` records
that stop. Version 2 keeps their original, hash-checked snapshots authoritative for
this provisional pilot and records live-document drift in `PRODUCT_MANIFEST.json`;
all numeric-source hash checks remain strict. No numerical tolerance was relaxed.

The first output set passed the numerical checks. A supplemental packaging check
then found a formal polar-CRS mismatch: pyproj's `AzimuthalEquidistantConversion`
helper creates **Modified** AEQD (method 9832), while the Esri representation parsed
as standard AEQD (method 1125). Their coordinates on this sphere agreed, but the
definitions were formally different. Adapter v2 explicitly names method 1125;
the complete second run passed exact source checks, WKT2/Esri/PROJJSON equivalence,
and the CRS read back from every GeoTIFF. EPSG here identifies the mathematical
method, not an Earth coordinate system.

The supplemental probe also exposed a check limitation: Rasterio's `is_tiled` flag
reports false for these one-tile-wide windows. Actual TIFF tile tags confirm tiled
storage. Verifier v3 checks those tags directly. It also checks adaptive overview
counts (the 64-pixel synthetic fixtures have two levels), compression, and stored
CRS semantics. The original probe is retained in `outputs_v1/PACKAGING_CHECKS.json`.

The prior preparation record is retained as `README_pre_execution.md`.

## Repeat execution

The installed environment is ready. Use a new output directory for another run,
and a new source lock if any numeric input changes. A venv must be rebuilt rather
than copied if the tooling is moved to another machine. Reuse `requirements.in`
and retain the new install report; NumPy is explicitly pinned there too.

From this folder, with the isolated Python executable:

```text
. .\Use-GisPilot.ps1
python -B run_pilot_v3.py --lock prepared_inputs_v1/SOURCE_LOCK.json --out outputs_v3
python -B verify_pilot_v3.py outputs_v3
```

The pilot is designed for bounded windows, one source at a time, and at most two
decoded master tiles resident. Expect a few minutes for conversion and checks,
subject to the installed GDAL compression implementation and local disk speed.
This is not a full-world export or a compute rollout. A failed run is retained;
the next attempt uses a new output directory.

## Interpretation of results

The converter checks 72 locations on each source frame, writes 256-pixel native
windows and master windows, and exercises a master tile join. It preserves source
float32 values and integer codes, uses lossless LZW and nearest display overviews,
and separately tests COG, BigTIFF and a same-grid VRT. The verifier reopens source
arrays independently, reads all exported cells, checks masks, CRS, units and
coordinates, and tests relocating the VRT with relative paths.

`VALIDATION.json` separates programmatic results, upstream terrain acceptance and
desktop checks. `CONTROL_POINTS.csv` contains positions and source values for
application testing. A green conversion result cannot turn the b1 source's red
water-identity gate green, or certify bathymetry that is absent.

For application acceptance, open the pilot rasters with the supplied custom CRS in
QGIS and ArcGIS Pro, configure the Cëaroi sphere for measurements, check the control
points and masks, inspect the rotated and polar windows and the VRT join, and verify
an equatorial degree measures 183.4702327 km. Record application versions and actual
results before marking either application as tested. Do not substitute WGS84.

## Remaining acceptance work

1. Run and record the application checks in both QGIS and ArcGIS Pro, using
   `CONTROL_POINTS.csv`, the supplied `.wkt`/`.prj` CRS definitions, and the review
   windows. Check identify values, masks, polar placement, rotation, longitude wrap,
   sphere measurement, COG/BigTIFF reading and VRT portability in each application.
   If an application cannot open the VRT directly, record that limitation and use
   the verified GeoTIFF tiles; do not mark VRT compatibility as passed.
2. After medium updates, fjords and bathymetry are accepted, freeze the chosen final
   native sources and stitch. Re-run these checks against that lock before scaling
   the exporter. The b1 water-identity failure still belongs to the source terrain.
3. Scale conversion to the twelve complete native frames and accepted tiled master
   fields with bounded memory, restart manifests and disk-space checks. Preserve
   native north/south caps separately from the world grid's ±84.375° boundaries.
4. Pilot GeoPackage terrain/coast vectors after the raster contract is accepted.
   Climate and thematic layers stay outside this first terrain/bathymetry release.

## Geometry derivation and authority

Affine sheets: evaluate the existing `NativeTransform.world_yx` at the source
centres (0,0), (0,1), (1,0). Express its unwrapped world positions in the frozen
geographic grid. Subtract half of each affine basis vector from the centre origin
to obtain the GDAL pixel-corner transform; do not refit registration.

Polnaria: let dx=x-cx, dy=y-cy, alpha be the recorded longitude rotation, s=-1
for longitude reflection and +1 otherwise, and k=R*pi/(180*px_per_deg_colat).
The south-polar azimuthal-equidistant coordinates in metres are:

```text
X = k*s*(dy*cos(alpha) - dx*sin(alpha))
Y = k*(dx*cos(alpha) + dy*sin(alpha))
```

These affine coordinates pair with a south-polar AEQD CRS at longitude origin zero
on the same named Cëaroi sphere. Check PROJ's inverse against `PolnariaAzeq.lat` and
`cearoi_metric_v1.azeq_south_px`; the existing fit is authoritative. Neither a new
polar fit nor a second polar height reduction occurs.

References: the frozen input records; the project's `cearoi_native_geom_v1.py`,
`cearoi_metric_v1.py` and S12 sheet-geometry adapters;
[GDAL geotransforms](https://gdal.org/en/stable/tutorials/geotransforms_tut.html),
[PROJ AEQD](https://proj.org/en/stable/operations/projections/aeqd.html),
[GDAL COG](https://gdal.org/en/stable/drivers/raster/cog.html), and
[GDAL VRT](https://gdal.org/en/stable/programs/gdalbuildvrt.html).
The CRS correction is grounded in the
[pyproj conversion documentation](https://pyproj4.github.io/pyproj/stable/api/crs/coordinate_operation.html#pyproj.crs.coordinate_operation.AzimuthalEquidistantConversion),
[IOGP/EPSG conversion formulas, method 1125](https://www.iogp.org/bookstore/wp-content/uploads/sites/2/woocommerce_uploads/2017/01/373-07-02.pdf),
and the installed library's source. The limited `is_tiled` property is recorded in
[Rasterio's changelog](https://github.com/rasterio/rasterio/blob/main/CHANGES.txt).
