"""Exercise existing world-stitch area reduction and tile I/O at LP delivery spacings.

REUSE CHECK: c1_world_stitch_v2.accum computes the marine/dry/freshwater areas.
cearoi_world_stitch_lib_v1 writes and reopens the native and marine fields. A
manufactured depth profile supplies the input to this join, not a bed producer.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import c1_world_stitch_v2 as stitch
import cearoi_metric_v1 as planet
import cearoi_world_stitch_lib_v1 as tiles


def make_tile(n, blocked, frame, coast_metres, basin_metres):
    y, x = np.indices((n, n))
    wall = n // 4
    gate = n // 2
    island = (3 * n // 5 + 1, gate + 1)
    # Two land arms, a one-cell strait, one freshwater pool and a small island.
    in_wall = (y >= wall) & (y < wall + 5)
    opening = gate + 1 + (2 * (y >= wall + 2) if blocked else 0)
    shore = in_wall & (x != opening)
    land_id = np.where(shore, np.where(x < opening, 11, 12), 0).astype("uint16")
    land_id[island] = 31
    lake = (y == wall + 2) & (x == 8)
    land = land_id != 0
    native_class = np.where(land, np.where(lake, 2, 4), 0).astype("uint8")
    elevation = np.full((n, n), np.nan, dtype="float32")
    elevation[shore] = 9
    elevation[lake] = 1.5
    elevation[island] = 7

    # Derive the nested lattice from bf14 with the ds21 southern-parallel bound.
    dy = min(frame["dlat_deg"], .05 / planet.KM_PER_DEG) * .999999
    dx = .05 * .999999 / planet.ew_km_per_deg(frame["lat_n"] - n * dy)
    lat = frame["lat_n"] - (np.arange(n) + .5) * dy
    areas = np.broadcast_to(planet.cell_area_km2(lat, dy, dx)[:, None], land.shape)
    dy_m = dy * planet.KM_PER_DEG * 1000
    scale = coast_metres // 50
    deep_scale = basin_metres // 50
    m = n // scale
    accum = [np.zeros(m * m) for _ in range(6)]
    zmax, zmin = np.full(m * m, -np.inf), np.full(m * m, np.inf)
    stitch.accum((y // scale).ravel(), (x // scale).ravel(), areas.ravel(),
                 elevation.ravel(), native_class.ravel(), land.ravel(),
                 np.zeros(n * n, bool), m, m, *accum, zmax, zmin, np.zeros((2, 5)))
    total, sea, fresh, dry = (arr.reshape(m, m) for arr in accum[:4])
    break_row = n - 2 * deep_scale
    shelf_rows = np.arange(m)[:, None] * scale
    shelf_valid = (sea > 0) & (shelf_rows < break_row)
    # A single linear reference profile on cell centres gives an exact interface oracle.
    shelf = np.where(shelf_valid, -8 - .002 * (shelf_rows + scale / 2) * dy_m, np.nan)
    basin_rows = np.arange(n // deep_scale)[:, None] * deep_scale
    basin = np.broadcast_to(np.where(basin_rows >= break_row,
                            -8 - .002 * (basin_rows + deep_scale / 2) * dy_m, np.nan),
                            (n // deep_scale, n // deep_scale)).copy()
    fields = dict(land_id=land_id, native_class=native_class, land_height_m=elevation,
                  f_ocean=sea / total, f_lake=fresh / total, f_dry=dry / total,
                  shelf_bed_m=shelf, basin_bed_m=basin)
    meta = dict(analytical=True, lat_n=frame["lat_n"], lon_w=frame["lon_w"],
                dlat_deg=dy, dlon_deg=dx, native_shape=[n, n], shelf_ratio=scale,
                basin_ratio=deep_scale, break_row=break_row, strait_blocked=blocked,
                water_datum_m=0, manufactured_freshwater_stage_m=1.5)
    return fields, meta


def main():
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    ctl = json.loads(Path(__file__).with_name("CONTROL.json").read_text(encoding="utf-8-sig"))
    for path, expected in ctl["source_sha256"].items():
        assert tiles.sha256(args.root / path) == expected, path
    frame_path = args.root / "ChatGPT/world_model/evidence/bf14/baseline_r1/out/CONFIG.json"
    frame = json.loads(frame_path.read_text(encoding="utf-8-sig"))["frame"]
    policy_path = args.root / "ChatGPT/world_model/runbooks/nine_class_20261112/PRODUCTION_POLICY_DRAFT.json"
    policy = json.loads(policy_path.read_text(encoding="utf-8-sig"))
    assert policy["land_spacing_m"] == 50
    marine = policy["marine"]
    args.out.mkdir(exist_ok=True, parents=True)
    records = []
    for n in ctl["native_sizes"]:
        for blocked in (False, True):
            fields, meta = make_tile(n, blocked, frame, marine["coastal_and_shelf_spacing_m"],
                                     marine["deep_basin_spacing_m"])
            tile_id = f"{n}_{'closed' if blocked else 'open'}"
            records.append(tiles.write_tile(args.out, tile_id, fields, meta, sorted(fields)))
    (args.out / "TILES.json").write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    main()
