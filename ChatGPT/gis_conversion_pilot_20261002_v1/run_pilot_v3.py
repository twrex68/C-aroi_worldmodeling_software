"""Exact provisional raster pilot. Every output run is new; no terrain is modified."""
from __future__ import annotations
import argparse
from collections import OrderedDict
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import sys
import time
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
import numpy as np
import pyproj
import rasterio
from rasterio.enums import Resampling
from rasterio.shutil import copy as raster_copy
from affine import Affine

from crs_adapter_v2 import (geographic_crs, pixel_latlon, read_json, reference_modules,
                         source_geometry, window_affine, write_crs)
from environment_probe import probe
from prepare_inputs import HERE, PROJECT, sha256, write_json


def centre_window(shape, row, col, size=256):
    h, w = shape
    hwin, wwin = min(h, size), min(w, size)
    y = max(0, min(h - hwin, int(round(row)) - hwin // 2))
    x = max(0, min(w - wwin, int(round(col)) - wwin // 2))
    return [y, x, hwin, wwin]


def samples(shape, seed, count):
    h, w = shape
    rng = np.random.default_rng(seed)
    edge = np.array([[0, 0], [0, w-1], [h-1, 0], [h-1, w-1],
                     [0, (w-1)/2], [h-1, (w-1)/2], [(h-1)/2, 0], [(h-1)/2, w-1]])
    random = np.column_stack((rng.uniform(0, h-1, count-8), rng.uniform(0, w-1, count-8)))
    both = np.concatenate((edge, random))
    return both[:, 0], both[:, 1]


def validate_geometry(source, geom, grid, metric, native, count):
    ys, xs = samples(source["heights"]["shape"], 20261002, count)
    lat, lon = pixel_latlon(geom, ys, xs)
    affine = geom["affine"]
    ex, ey = affine * (xs + .5, ys + .5)
    ix, iy = ~affine * (ex, ey)
    inverse_error = float(np.hypot(ix - .5 - xs, iy - .5 - ys).max())
    if geom["kind"] == "affine":
        rlat, rlon = geom["reference"].latlon(ys, xs)
        physical = (np.abs(rlat) <= 90)
        error = metric.gc_km(rlat[physical], rlon[physical], lat[physical], lon[physical]) * 1000
        # Check both axes, including padding where geographic latitude is outside the sphere.
        algebraic = np.maximum(np.abs(rlat-lat), np.abs(metric.wrap_dlon(rlon-lon)))
        extra = {"reference": "NativeTransform.latlon", "max_coordinate_delta_deg": float(algebraic.max()),
                 "out_of_sphere_frame_padding_samples": int((~physical).sum())}
    else:
        fit = geom["fit"]
        reference = native.PolnariaAzeq(fit)
        rlat = reference.lat(ys, xs)
        rxs, rys = metric.azeq_south_px(lat, lon, fit["center_xy"], fit["px_per_deg_colat"],
                                      fit["lon_rotation_deg"], fit["lon_flipped"])
        inverse_error = max(inverse_error, float(np.hypot(rxs-xs, rys-ys).max()))
        # Longitude is independently checked through the project's inverse, not fitted again.
        delta = np.hypot(rxs-xs, rys-ys) * reference.radial_km * 1000
        error = np.maximum(delta, np.abs(rlat-lat) * grid["km_per_deg"] * 1000)
        extra = {"reference": "PolnariaAzeq.lat and cearoi_metric_v1.azeq_south_px",
                 "rotation_deg": fit["lon_rotation_deg"], "reflected": fit["lon_flipped"]}
    return {"samples": count, "max_error_m": float(error.max()), "inverse_max_error_px": inverse_error,
            "gdal_geotransform": list(affine.to_gdal()), **extra}


def write_raster(path, array, transform, crs, mask, metadata, products, *, bigtiff=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(path)
    float_data = array.dtype.kind == "f"
    kwargs = dict(driver="GTiff", width=array.shape[1], height=array.shape[0], count=1,
                  dtype=array.dtype, transform=transform, crs=crs.to_wkt(),
                  tiled=True, blockxsize=256, blockysize=256, compress="LZW",
                  predictor=3 if float_data else 2, BIGTIFF="YES" if bigtiff else "IF_SAFER")
    if float_data:
        kwargs["nodata"] = float("nan")
    with rasterio.Env(GDAL_TIFF_INTERNAL_MASK=True, GDAL_NUM_THREADS="1"):
        with rasterio.open(path, "w", **kwargs) as dst:
            dst.write(array, 1)
            dst.write_mask(mask.astype(np.uint8) * 255)
            dst.set_band_description(1, metadata["field"])
            dst.set_band_unit(1, metadata.get("units", "1"))
            dst.update_tags(AREA_OR_POINT="Area", CEAROI_STATUS="pilot_only_not_production",
                            CEAROI_SOURCE=json.dumps(metadata, ensure_ascii=True),
                            VERTICAL_DATUM="Cearoi mean sea level; no Earth geoid transformation")
            dst.update_tags(1, units=metadata.get("units", "1"), meaning=metadata.get("meaning", ""))
            levels = [n for n in (2, 4, 8) if min(array.shape) // n >= 16]
            if levels:
                dst.build_overviews(levels, Resampling.nearest)
                dst.update_tags(ns="rio_overview", resampling="nearest")
    products.append({"path": str(path), "sha256": sha256(path), "bytes": path.stat().st_size,
                     "shape": list(array.shape), "dtype": str(array.dtype),
                     "transform": list(transform.to_gdal()), "crs_wkt": crs.to_wkt(),
                     "valid_pixels": int(mask.sum()), "source": metadata})


class MasterReader:
    """At most two decoded source tiles resident; indexes and hashes bind reads."""
    def __init__(self, master, index):
        self.master, self.index = master, index
        self.cache = OrderedDict()
        self.used = {}

    def tile(self, tile):
        name = tile["file"]
        if name in self.cache:
            self.cache.move_to_end(name)
            return self.cache[name]
        path = self.master / name
        actual = sha256(path)
        if actual != tile["file_sha256"]:
            raise ValueError(f"Master tile hash mismatch: {name}")
        # Evict before loading to keep the memory ceiling independent of the tile count.
        if len(self.cache) >= 2:
            self.cache.popitem(last=False)
        with np.load(path, allow_pickle=False) as src:
            arrays = {key: src[key] for key in self.index["fields"]}
        self.cache[name] = arrays
        self.used[name] = {"path": str(path), "sha256": actual, "bytes": path.stat().st_size}
        return arrays

    def window(self, window):
        y, x, h, w = window
        out, coverage = {}, np.zeros((h, w), np.uint8)
        for tile in self.index["tiles"]:
            y0, y1 = max(y, tile["y0"]), min(y+h, tile["y1"])
            x0, x1 = max(x, tile["x0"]), min(x+w, tile["x1"])
            if y1 <= y0 or x1 <= x0:
                continue
            arrays = self.tile(tile)
            ds = np.s_[y0-y:y1-y, x0-x:x1-x]
            ss = np.s_[y0-tile["y0"]:y1-tile["y0"], x0-tile["x0"]:x1-tile["x0"]]
            coverage[ds] += 1
            for key, a in arrays.items():
                if key not in out:
                    out[key] = np.empty((h, w), dtype=a.dtype)
                out[key][ds] = a[ss]
        if not np.all(coverage == 1):
            raise ValueError("Master window has gaps or overlapping tile cells")
        return out


def make_vrt(path, left, right, crs, transform, height, half_width):
    root = ET.Element("VRTDataset", rasterXSize=str(2*half_width), rasterYSize=str(height))
    ET.SubElement(root, "SRS").text = crs.to_wkt()
    ET.SubElement(root, "GeoTransform").text = ", ".join(map(repr, transform.to_gdal()))
    band = ET.SubElement(root, "VRTRasterBand", dataType="Float32", band="1")
    ET.SubElement(band, "NoDataValue").text = "nan"
    for offset, file in [(0, left), (half_width, right)]:
        src = ET.SubElement(band, "ComplexSource")
        ET.SubElement(src, "SourceFilename", relativeToVRT="1").text = file.name
        ET.SubElement(src, "SourceBand").text = "1"
        ET.SubElement(src, "SrcRect", xOff="0", yOff="0", xSize=str(half_width), ySize=str(height))
        ET.SubElement(src, "DstRect", xOff=str(offset), yOff="0", xSize=str(half_width), ySize=str(height))
        ET.SubElement(src, "NODATA").text = "nan"
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    lock_path = args.lock.resolve()
    lock = read_json(lock_path)
    records = lock_path.parent / "records"
    contract = read_json(records / "PILOT_CONTRACT.json")
    # All frozen snapshots must match. Live authority logs may advance during the
    # independent terrain build; retain that drift separately from numeric inputs.
    live_authority_updates = []
    for item in lock["files"]:
        if sha256(item["path"]) != item["sha256"]:
            if item["role"] == "authority" and item.get("snapshot"):
                live_authority_updates.append({"path":item["path"], "frozen_sha256":item["sha256"],
                                               "live_sha256":sha256(item["path"])})
            else:
                raise ValueError(f"Frozen input changed: {item['path']}")
        if item.get("snapshot") and sha256(lock_path.parent / item["snapshot"]) != item["sha256"]:
            raise ValueError(f"Frozen snapshot changed: {item['snapshot']}")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    grid = read_json(records / "grid_and_datum.json")
    manifest = read_json(records / "stitch_input_manifest.json")
    metric, native = reference_modules(PROJECT)
    if metric.RADIUS_KM != grid["radius_km"]:
        raise ValueError("Reference and frozen grid sphere disagree")
    geographic = geographic_crs(grid)
    write_crs(out / "crs", "cearoi_geographic", geographic)
    write_json(out / "ENVIRONMENT.json", {**probe(), "gdal": rasterio.__gdal_version__,
                                          "proj": pyproj.proj_version_str})
    products, geometries, geometry_checks, native_centres = [], {}, {}, {}
    sources = {s["slug"]: s for s in manifest["sources"]}
    for slug, source in sources.items():
        bound = {**source, "transform": {**source["transform"], "path": str(records / "transforms" / (slug + ".json"))}}
        geom = source_geometry(bound, grid, native)
        geometries[slug] = geom
        check = validate_geometry(source, geom, grid, metric, native, contract["samples_per_source"])
        geometry_checks[slug] = check
        if check["max_error_m"] > contract["coordinate_tolerance_m"] or check["inverse_max_error_px"] > contract["inverse_tolerance_px"]:
            raise ValueError(f"Coordinate gate failed: {slug}: {check}")
        if geom["kind"] == "polar":
            write_crs(out / "crs", "cearoi_south_polar", geom["crs"])
        z = np.load(source["heights"]["path"], mmap_mode="r", allow_pickle=False)
        coarse = np.asarray(z[::32, ::32])
        pick = np.unravel_index(np.argmax(np.where(np.isfinite(coarse), coarse, -np.inf)), coarse.shape)
        row, col = int(pick[0])*32, int(pick[1])*32
        native_centres[slug] = (row, col)
        windows = {"terrain": centre_window(z.shape, row, col)}
        if slug == "polnaria":
            cx, cy = geom["fit"]["center_xy"]
            windows["south_pole"] = centre_window(z.shape, cy, cx)
        if slug == "kal_torith":
            yy, xx = np.meshgrid(np.arange(0,z.shape[0],32), np.arange(0,z.shape[1],32), indexing="ij")
            lat, _ = pixel_latlon(geom, yy, xx)
            candidate = np.isfinite(coarse) & (coarse != 0) & (lat > 84.375) & (lat <= 90)
            if not candidate.any():
                raise ValueError("Expected native Kal Torith off-grid tip fixture not found")
            ij = np.unravel_index(np.argmax(np.where(candidate, lat, -np.inf)), lat.shape)
            windows["north_tip"] = centre_window(z.shape, yy[ij], xx[ij])
        if slug == "sironia":
            yy, xx = np.meshgrid(np.arange(0,z.shape[0],32), np.arange(0,z.shape[1],32), indexing="ij")
            _, lon = pixel_latlon(geom, yy, xx)
            ij = np.unravel_index(np.argmin(np.abs(metric.wrap_dlon(lon))), lon.shape)
            windows["longitude_wrap"] = centre_window(z.shape, yy[ij], xx[ij])
        if slug == "farhold_group":
            windows["titha_summit"] = centre_window(z.shape, 2525, 1385)
        if slug == "lp":
            cx, cy = ~geom["affine"] * (81.501, 45.749)
            windows["sil_eterna_negative_land"] = centre_window(z.shape, cy-.5, cx-.5)
        with np.load(source["partition"]["path"], allow_pickle=False) as partition:
            classes = partition["cls"]
        if classes.shape != z.shape:
            raise ValueError(f"Partition dimensions differ from elevation: {slug}")
        for label, window in windows.items():
            y, x, h, w = window
            values = np.array(z[y:y+h,x:x+w], copy=True)
            cls = np.array(classes[y:y+h,x:x+w], copy=True)
            transform = window_affine(geom["affine"], y, x)
            base = out / "native" / f"{slug}_{label}"
            metadata = {"kind": "native", "slug": slug, "window_yxhw": window,
                        "elevation_path": source["heights"]["path"], "partition_path": source["partition"]["path"],
                        "field": "native_surface", "units": "m",
                        "meaning": "Original dry ground and freshwater surface; cls 0/1 marine placeholders masked, no lake bed claim"}
            write_raster(base.with_name(base.name + "_surface.tif"), values, transform, geom["crs"],
                         np.isfinite(values) & (cls >= 2), metadata, products)
            write_raster(base.with_name(base.name + "_class.tif"), cls, transform, geom["crs"],
                         np.ones(cls.shape, bool), {**metadata, "field": "cls", "units": "code", "meaning": "Unmodified partition class codes"}, products)
        del classes, z, coarse
        print(f"NATIVE_OK {slug}: {check['max_error_m']:.8g} m; {len(windows)} windows", flush=True)

    index = read_json(records / "index.json")
    reader = MasterReader(Path(lock["master"]), index)
    master_grid = grid["grids"]["master"]
    transform = Affine.from_gdal(*master_grid["corner_geotransform"])
    shape = [master_grid["H"],master_grid["W"]]
    world_windows = {"ocean_unknown_owner": [100,100,256,256]}
    for slug in ("maris", "lp", "farhold_group"):
        lat, lon = pixel_latlon(geometries[slug], *native_centres[slug])
        cx, cy = ~transform * (float(lon)%360, float(lat))
        world_windows[slug] = centre_window(shape,cy-.5,cx-.5)
    sy, sx, sh, sw = world_windows["maris"]
    boundary = min(shape[1]-256, (sx//2048+1)*2048)
    world_windows["tile_join"] = [sy,boundary-128,256,256]
    schema = read_json(records / "field_schema.json")["master_and_map32k"]
    for label, window in world_windows.items():
        arrays = reader.window(window)
        y,x,h,w = window
        trans = window_affine(transform,y,x)
        for key, a in arrays.items():
            mask = np.isfinite(a) if a.dtype.kind == "f" else np.ones(a.shape,bool)
            units = "m" if key in ("z_dry","zmax","zmin","water_level") else "1"
            metadata = {"kind":"master", "field":key, "units":units, "window_yxhw":window,
                        "meaning":schema[key], "master":lock["master"]}
            write_raster(out / "master" / f"{label}_{key}.tif",a,trans,geographic,mask,metadata,products)
        if label == "tile_join":
            for half, offset in [("west",0),("east",128)]:
                a=arrays["z_dry"][:,offset:offset+128]
                meta={"kind":"master", "field":"z_dry", "units":"m", "master":lock["master"],
                      "window_yxhw":[y,x+offset,h,128], "meaning":schema["z_dry"]}
                write_raster(out / "vrt" / f"join_{half}.tif",a,window_affine(trans,0,offset),
                             geographic,np.isfinite(a),meta,products)
            make_vrt(out/"vrt/join.vrt",out/"vrt/join_west.tif",out/"vrt/join_east.tif",geographic,trans,h,128)
        print(f"MASTER_OK {label}: {len(arrays)} fields", flush=True)
        del arrays
    reader.cache.clear()

    # Separate, clearly synthetic bed test: negative depths, a real zero, and NaNs.
    fixture = np.linspace(-9000,3000,64*64,dtype=np.float32).reshape(64,64)
    fixture[0,0]=np.nan
    fixture[0,1]=0
    fixture[0,2]=-100
    fixture[0,3]=-170
    fixture_dir=out/"synthetic_only"
    fixture_dir.mkdir()
    np.save(fixture_dir/"expected_bed.npy",fixture,allow_pickle=False)
    write_raster(fixture_dir/"SYNTHETIC_bed.tif",fixture,window_affine(transform,1000,1000),geographic,
                 np.isfinite(fixture),{"kind":"synthetic","field":"bed_test","units":"m",
                 "expected_npy":str(fixture_dir/"expected_bed.npy"),"meaning":"Synthetic fixture; NOT Cearoi bathymetry"},products,bigtiff=True)
    ids=np.tile(np.array([0,1,2,3,254,255,7,8],np.uint8),(64,8))
    np.save(fixture_dir/"expected_ids.npy",ids,allow_pickle=False)
    write_raster(fixture_dir/"SYNTHETIC_ids.tif",ids,window_affine(transform,1000,1000),geographic,
                 np.ones(ids.shape,bool),{"kind":"synthetic","field":"owner_test","units":"code",
                 "expected_npy":str(fixture_dir/"expected_ids.npy"),"meaning":"All codes valid, including zero and 255"},products)
    cog_source=next(p for p in products if p["source"].get("slug")=="maris" and p["source"]["field"]=="native_surface")
    cog_path=out/"native/maris_terrain_surface_cog.tif"
    raster_copy(cog_source["path"],cog_path,driver="COG",COMPRESS="LZW",PREDICTOR="FLOATING_POINT",
                BLOCKSIZE=256,RESAMPLING="NEAREST",NUM_THREADS=1)
    products.append({**cog_source,"path":str(cog_path),"sha256":sha256(cog_path),"bytes":cog_path.stat().st_size,
                     "layout":"COG"})
    write_json(out/"PRODUCT_MANIFEST.json", {"schema":"cearoi_gis_pilot_products_v1", "products":products,
               "world_windows":world_windows,"geometry_checks":geometry_checks,
               "source_lock":str(lock_path), "source_lock_sha256":sha256(lock_path),
               "master_tiles_used":list(reader.used.values()),"status":"unverified_pilot_outputs",
               "live_authority_updates":live_authority_updates,
               "source_gates":lock["source_gates"],"finished_bathymetry":False,
               "desktop_tests":{"QGIS":"not_run","ArcGIS_Pro":"not_run"}})
    write_json(out/"PROVENANCE.json", {"created_utc":datetime.now(timezone.utc).isoformat(),
               "source_lock":str(lock_path),"source_lock_sha256":sha256(lock_path),
               "python":sys.version,"platform":platform.platform(),"gdal":rasterio.__gdal_version__,
               "proj":pyproj.proj_version_str,"elapsed_seconds":round(time.monotonic()-start,3),
               "numeric_sources_unchanged":all(sha256(i["path"])==i["sha256"] for i in lock["files"] if i["role"]!="authority"),
               "authority_snapshots_unchanged":all(sha256(lock_path.parent/i["snapshot"])==i["sha256"] for i in lock["files"] if i["role"]=="authority"),
               "code":[{"path":str(p),"sha256":sha256(p)} for p in HERE.glob("*.py")],
               "contract_sha256":sha256(records/"PILOT_CONTRACT.json")})
    print(f"EXPORTED {len(products)} rasters; independent validation still required",flush=True)


if __name__=="__main__":
    main()
