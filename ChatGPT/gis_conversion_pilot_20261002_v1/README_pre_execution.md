# Cëaroi exact GIS conversion pilot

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

`environment_probe.py` is read-only. `requirements.in` names the proposed isolated
GIS dependencies. Installation requires the author's approval under R119-2. Record
the resolved package versions and installer report after approval. Never change the
terrain pipeline's Python environment to run this pilot.

All runs go in new output directories and refuse to overwrite existing artifacts.
The frozen contract is `PILOT_CONTRACT.json`; failures do not relax its tolerances.

## Prepared state

`prepared_inputs_v1/SOURCE_LOCK.json` binds twelve native source frames and 57 input
files (about 2.58 GB at their original locations). Every source hash matched its
stitch manifest entry. Small metadata snapshots are under `prepared_inputs_v1/records`;
large source arrays have not been copied. `ENVIRONMENT_BEFORE.json` records missing
GIS libraries and the limited desktop-software discovery results.

The converter and independent verifier have been syntax checked, but **have not
been executed with GIS libraries**. No GeoTIFF conversion or desktop validation is
claimed at this preparation stage. Installation approval is pending.

## Execution after dependency approval

Create a project-local environment, install the named requirements with binary
wheels from PyPI, and retain pip's resolved installation report plus a version lock.
The base runtime is the existing Codex Python 3.12; do not modify its packages.
Use a new environment directory and new run directory if replacing an earlier run.

From this folder, with the isolated Python executable:

```text
python -B run_pilot.py --lock prepared_inputs_v1/SOURCE_LOCK.json --out outputs_v1
python -B verify_pilot.py outputs_v1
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
