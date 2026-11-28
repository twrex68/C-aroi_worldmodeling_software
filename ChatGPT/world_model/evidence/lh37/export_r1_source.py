"""Export 43/32 terrain and its ocean receiving stage to aligned geographic GeoTIFF tiles."""

import os
import tempfile
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import Affine

from cearoi_metric_v1 import RADIUS_KM
from world_model.evidence.nr34.export import NAMES, SR, vrt
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent


def main(args):
    root = Path(os.environ["CEAROI_ROOT"])
    declared.require_inside("lp", [3875, 2450, 5010, 3380], root=root)
    policy = load_json(POLICY)
    store = Path(policy["destination"])
    proof = load_json(HERE / "finish_r3/out/TERRAIN.json")
    path = store / proof["restart"]
    assert file_identity(path) == proof["restart_identity"]
    with np.load(path) as f:
        coords, z, wet, signed = (f[v] for v in ("coords", "height", "wet", "signed"))
        h, w = map(int, f["subdivision"])
        lat, lon, south, east = map(float, f["transform"])
    lo, hi = coords.min(axis=0), coords.max(axis=0) + 1
    declared.require_inside("lp", [*lo.tolist(), *hi.tolist()], root=root)
    div = np.array([h, w])
    shape = (hi - lo) * div
    dx, dy = east / w, south / h
    affine = Affine(dx, 0., lon + (lo[1] - .5) * east, 0., dy, lat + (lo[0] - .5) * south)
    latitude_upper = lat + (coords[:, 0, None] - .5) * south + np.arange(h)[None, :] * dy
    latitude_lower = latitude_upper + dy
    geographic_area = RADIUS_KM**2 * np.radians(dx) * (
        np.sin(np.radians(latitude_upper)) - np.sin(np.radians(latitude_lower)))
    dry_rows = w - wet.sum(axis=2)
    dry_by_native = dry_rows.sum(axis=1)
    areas_by_native = (dry_rows * geographic_area).sum(axis=1)
    per_block = {}
    for by, bx in np.unique(coords[dry_by_native > 0] // 96, axis=0):
        eligible = np.all(coords // 96 == (by, bx), axis=1)
        per_block[f"{by}/{bx}"] = dict(samples=int(dry_by_native[eligible].sum()),
                                       area_km2=float(areas_by_native[eligible].sum()))
    prefix = f"terrain/{proof['prefix']}"
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp = Path(folder)
        tiles, files = [], {}
        for group in np.unique(coords // 16, axis=0):
            indices = np.flatnonzero(np.all(coords // 16 == group, axis=1))
            top = coords[indices].min(axis=0)
            bottom = coords[indices].max(axis=0) + 1
            tile_shape = (bottom - top) * div
            offset = (top - lo) * div
            data = np.full((2, *tile_shape), np.nan)
            for k in indices:
                y, x = (coords[k] - top) * div
                dest = np.s_[y:y+h, x:x+w]
                data[0][dest] = np.where(wet[k], np.nan, z[k])
                data[1][dest] = np.where(wet[k], 0., np.nan)
            filename = f"terrain-{group[0]}-{group[1]}.tif"
            tile = tmp / filename
            with rasterio.open(tile, "w", driver="GTiff", count=2, height=tile_shape[0], width=tile_shape[1],
                               dtype="float64", nodata=np.nan, crs=SR,
                               transform=affine * Affine.translation(*offset[::-1]),
                               compress="deflate", predictor=3, tiled=True, blockxsize=128, blockysize=128) as ds:
                ds.write(data)
                ds.update_tags(vertical_datum="Cearoi mean sea level", native_block="43/32",
                               ocean_scope="Fixed mapped marine stages. Offshore bed withheld.")
                for i, description in enumerate(NAMES, 1):
                    ds.set_band_description(i, description)
                    ds.set_band_unit(i, "m")
            files[f"{prefix}/{filename}"] = (tile, file_identity(tile))
            tiles.append(dict(name=filename, offset=offset.tolist(), shape=tile_shape.tolist(),
                              native_top=top.tolist(), native_bottom=bottom.tolist()))
        mosaic = tmp / "43-32-lone-mountain-hills-and-outlet-50m.vrt"
        vrt(mosaic, affine, shape, tiles)
        mosaic_name = f"{prefix}/{mosaic.name}"
        files[mosaic_name] = (mosaic, file_identity(mosaic))
        report = dict(terrain=mosaic_name, restart=proof["restart"], geography=proof["geo"],
                      curved_supports=proof["curved_supports"], foreland_branch=proof["foreland_branch"],
                      dry_samples=int(dry_by_native.sum()),
                      dry_area_km2=float(areas_by_native.sum()), physical_blocks=per_block,
                      signed_dry_samples=int(dry_by_native[signed].sum()), signed_area_km2=float(areas_by_native[signed].sum()),
                      marine_stage_samples=int(wet.sum()), tile_count=len(tiles), coastline=proof["coastline"],
                      summit=proof["summit"], registry=declared.record()["registry_sha256"])
        index = tmp / "tile-geometry.json"
        write(index, dict(**report, native_box=[*lo.tolist(), *hi.tolist()], tiles=tiles))
        index_name = f"restart/{proof['prefix']}/tile-geometry.json"
        files[index_name] = (index, file_identity(index))
        receipt = publish(store, f"lone-hills-43-32-gis-{proof['key']}", files, report, policy, tmp)
        for name, (_, identity) in files.items():
            assert file_identity(store / name) == identity
    write(args.out / "PUBLISHED.json", dict(status="PASS", release=receipt, tile_geometry=index_name, **report))


if __name__ == "__main__":
    dispatch(main)
