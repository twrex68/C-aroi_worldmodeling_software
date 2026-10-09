"""Re-express frozen Cëaroi registration as GDAL affine transforms and named CRS.

NativeTransform remains the authority for the affine registration. Its unwrapped
world coordinates avoid introducing a discontinuity at 0/360 degrees. Polnaria's
image-to-projection rotation is explicit and checked against azeq_south_px.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import sys

import numpy as np
from affine import Affine
from pyproj import CRS, Transformer
from pyproj.crs import ProjectedCRS
from pyproj.crs.coordinate_operation import AzimuthalEquidistantConversion


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def reference_modules(project):
    sys.dont_write_bytecode = True
    scripts = Path(project) / "v3_new_world/modeling/scripts"
    sys.path.insert(0, str(scripts))
    import cearoi_metric_v1 as metric
    import cearoi_native_geom_v1 as native
    return metric, native


def geographic_crs(grid):
    if grid["schema"] != "cearoi_grid_and_datum_v1":
        raise ValueError("Unrecognized grid schema; reconcile before conversion")
    radius = float(grid["radius_km"]) * 1000.0
    if radius <= 0 or not math.isclose(grid["km_per_deg"], radius * math.pi / 180000, rel_tol=1e-13):
        raise ValueError("Inconsistent sphere radius and degree scale")
    return CRS.from_wkt(
        f'GEOGCRS["Cearoi geographic",DATUM["Cearoi spherical datum",'
        f'ELLIPSOID["Cearoi sphere",{radius:.15g},0,LENGTHUNIT["metre",1]]],'
        'PRIMEM["Cearoi prime meridian",0,ANGLEUNIT["degree",0.0174532925199433]],'
        'CS[ellipsoidal,2],AXIS["longitude",east,ORDER[1],ANGLEUNIT["degree",0.0174532925199433]],'
        'AXIS["latitude",north,ORDER[2],ANGLEUNIT["degree",0.0174532925199433]]]')


def south_polar_crs(geographic):
    initial = ProjectedCRS(name="Cearoi south polar azimuthal equidistant",
                        conversion=AzimuthalEquidistantConversion(
                            latitude_natural_origin=-90, longitude_natural_origin=0),
                        geodetic_crs=geographic)
    # pyproj's helper constructs Modified AEQD (9832). Use the standard AEQD
    # method (1125) so WKT2, Esri WKT1 and the GeoTIFF describe the same operation.
    # Coordinates on this sphere are unchanged; source-geometry checks still apply.
    definition = initial.to_json_dict()
    definition["conversion"]["method"] = {"name": "Azimuthal Equidistant",
                                          "id": {"authority": "EPSG", "code": 1125}}
    definition["conversion"]["name"] = "Cearoi south polar azimuthal equidistant"
    result = CRS.from_json_dict(definition)
    if not result.equals(CRS.from_wkt(result.to_wkt(version="WKT1_ESRI")), ignore_axis_order=True):
        raise ValueError("Polar CRS does not survive Esri WKT serialization")
    return result


def affine_from_centres(x0, y0, dx_x, dy_x, dx_y, dy_y):
    """Convert source pixel-centre coefficients into GDAL pixel-corner convention."""
    return Affine(dx_x, dy_x, x0 - 0.5 * (dx_x + dy_x),
                  dx_y, dy_y, y0 - 0.5 * (dx_y + dy_y))


def native_affine(record, native_module, lat_max):
    nt = native_module.NativeTransform(record)
    wy, wx = nt.world_yx(np.array([0., 0., 1.]), np.array([0., 1., 0.]))
    wh, ww = record["world_shape"]
    lon = (wx + 0.5) * 360.0 / ww
    lat = lat_max - (wy + 0.5) * 2.0 * lat_max / wh
    transform = affine_from_centres(lon[0], lat[0], lon[1] - lon[0], lon[2] - lon[0],
                                    lat[1] - lat[0], lat[2] - lat[0])
    return transform, nt


def polar_affine(fit, radius_m):
    cx, cy = fit["center_xy"]
    step = radius_m * math.pi / 180 / float(fit["px_per_deg_colat"])
    angle = math.radians(fit["lon_rotation_deg"])
    sign = -1 if fit["lon_flipped"] else 1
    a, b = -step * sign * math.sin(angle), step * sign * math.cos(angle)
    d, e = step * math.cos(angle), step * math.sin(angle)
    return affine_from_centres(-a * cx - b * cy, -d * cx - e * cy, a, b, d, e)


def source_geometry(source, grid, native_module):
    geographic = geographic_crs(grid)
    record = read_json(source["transform"]["path"])
    if source["slug"] == "polnaria":
        fit = record["fitted"]
        crs = south_polar_crs(geographic)
        affine = polar_affine(fit, grid["radius_km"] * 1000)
        return {"kind": "polar", "crs": crs, "affine": affine, "fit": fit,
                "geographic": geographic,
                "to_geographic": Transformer.from_crs(crs, geographic, always_xy=True)}
    affine, nt = native_affine(record, native_module, grid["grids"]["master"]["corner_geotransform"][3])
    return {"kind": "affine", "crs": geographic, "affine": affine, "reference": nt,
            "geographic": geographic,
            "to_geographic": Transformer.from_crs(geographic, geographic, always_xy=True)}


def window_affine(transform, row, col):
    return transform * Affine.translation(col, row)


def pixel_latlon(geometry, rows, cols):
    x, y = geometry["affine"] * (np.asarray(cols) + 0.5, np.asarray(rows) + 0.5)
    lon, lat = geometry["to_geographic"].transform(x, y)
    return np.asarray(lat), np.asarray(lon)


def write_crs(folder, name, crs):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for suffix, version in [(".wkt", "WKT2_2019"), (".prj", "WKT1_ESRI")]:
        with (folder / (name + suffix)).open("x", encoding="utf-8") as handle:
            handle.write(crs.to_wkt(version=version, pretty=True) + "\n")
    with (folder / (name + ".projjson")).open("x", encoding="utf-8") as handle:
        json.dump(crs.to_json_dict(), handle, indent=2)
