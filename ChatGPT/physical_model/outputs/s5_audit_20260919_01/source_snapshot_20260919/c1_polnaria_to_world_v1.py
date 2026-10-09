"""Reproject Polnaria onto the world grid and apply the R6 overlay rule; report collisions.

R6 author rulings, 2026-09-18:
  * The world map does not capture the full poles. Polnaria's detail map is to be accounted for
    in the data generated for future runs -- so the native polar field is preserved whole and
    this step only decides what can be carried onto the 481x1024 grid.
  * Where Polnaria's map has WATER and the world map has LAND, the WORLD MAP WINS.
  * Note any potential collisions.
  * North pole: any unpictured terrain is ocean, for now.

The reverse case -- Polnaria LAND where the world map has WATER -- was not ruled on. R5-4's
standing rule is that a detail sheet wins on the shape of contested coast, so it is resolved to
land and reported separately. Combined with the ruling above that makes the overlap zone a
UNION of the two land masks. If that is not intended the counts below are where to look.

Projection: south-polar azimuthal equidistant, centre = south pole, rim = 25 deg colatitude.
    colat = 90 + lat        r = colat/RIM * R
    y = cy + r sin(lon)     x = cx + r cos(lon)
which inverts the forward mapping used by l3_polnaria_extract_v1.
"""
import argparse, json
from pathlib import Path
import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
WORLD = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
GRID_LAT, GRID_LON = 84.375, 360.0
KM_PER_DEG = 183.42


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--elev-dir", required=True, type=Path)
    ap.add_argument("--masks", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--fit", type=Path, help="polnaria_fit.json; overrides the inherited projection")
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)

    world = np.load(WORLD, allow_pickle=False)
    NY, NX = world.shape
    ex = json.loads(str(np.load(a.masks, allow_pickle=False)["_meta"]))
    cx, cy = ex["disc_center_xy"]; R, RIM = ex["disc_radius_px"], ex["rim_colat_deg"]
    ppd, rot, flip = R / RIM, 0.0, False
    projection = {"source": "inherited polnaria_polar.json"}
    if a.fit:
        f = json.loads(a.fit.read_text(encoding="utf-8"))["fitted"]
        cx, cy = f["center_xy"]; ppd = f["px_per_deg_colat"]
        rot, flip = f["lon_rotation_deg"], f["lon_flipped"]
        projection = {"source": str(a.fit), **f}

    z = np.load(a.masks, allow_pickle=False)
    pland = z["land"]
    pelev = np.load(a.elev_dir / "polnaria_elev_native.npy")

    lat = GRID_LAT - (np.arange(NY) + 0.5) * (2 * GRID_LAT / NY)
    lon = (np.arange(NX) + 0.5) * (GRID_LON / NX)
    LA, LO = np.meshgrid(lat, lon, indexing="ij")

    colat = 90.0 + LA
    r = colat * ppd
    inside = (colat >= 0) & (r <= R)                # the sheet only covers out to its disc edge
    th = np.deg2rad((-LO if flip else LO) + rot)
    py = np.rint(cy + r * np.sin(th)).astype(np.int64)
    px = np.rint(cx + r * np.cos(th)).astype(np.int64)
    ok = inside & (py >= 0) & (py < pland.shape[0]) & (px >= 0) & (px < pland.shape[1])
    pyc, pxc = np.clip(py, 0, pland.shape[0] - 1), np.clip(px, 0, pland.shape[1] - 1)

    poln_land = np.zeros_like(world); poln_land[ok] = pland[pyc[ok], pxc[ok]]
    poln_elev = np.zeros(world.shape, np.float32); poln_elev[ok] = pelev[pyc[ok], pxc[ok]]

    zone = ok                                        # the cells where the two maps both speak
    agree_land = zone & poln_land & world
    world_wins = zone & ~poln_land & world           # R6: Polnaria water, world land -> LAND
    detail_only = zone & poln_land & ~world          # not ruled on; R5-4 -> LAND, reported
    agree_sea = zone & ~poln_land & ~world

    final_land = world.copy()
    final_land |= detail_only                        # R5-4 standing rule
    # world_wins cells are already land in `world`, so nothing to add -- but they carry NO
    # Polnaria elevation, which is the substantive collision.
    final_elev = poln_elev.copy()
    need_fill = world_wins

    # R10 (author, 2026-09-18): the world-wins cells are land by R6-3 but carry no elevation,
    # because elevation comes from the detail sheet and the detail sheet calls them water.
    # Fill them with derivation 11's plains formula on distance-to-coast -- the same relation
    # every other lowland in the build uses, so nothing novel is invented for them.
    if need_fill.any():
        from scipy import ndimage
        land_all = final_land
        d_coast = ndimage.distance_transform_edt(land_all)
        # world grid cell size in km, cosine-corrected for latitude
        km_lat = (2 * GRID_LAT / NY) * KM_PER_DEG
        km_lon = (GRID_LON / NX) * KM_PER_DEG * np.cos(np.deg2rad(LA))
        km_cell = np.sqrt(np.maximum(km_lat * km_lon, 1e-6))
        plains = 90.0 + 240.0 * (1.0 - np.exp(-(d_coast * km_cell) / 450.0))
        final_elev = np.where(need_fill, plains.astype(np.float32), final_elev)
        report_fill = {"cells": int(need_fill.sum()),
                       "mean_m": round(float(plains[need_fill].mean()), 1),
                       "max_m": round(float(plains[need_fill].max()), 1),
                       "relation": "derivation 11 plains: 90 + 240(1 - exp(-D2coast/450 km))"}
    else:
        report_fill = {"cells": 0}

    # Polnaria's own coverage of the grid's southern rows
    southern = lat <= -(90.0 - R / ppd)
    rows = int(southern.sum())

    cap = json.loads((a.elev_dir / "elev_report.json").read_text(encoding="utf-8"))["stats"]["off_grid_cap"]

    report = {
        "_meta": "c1_polnaria_to_world_v1; R6 overlay applied; proposal pending review",
        "grid": [NY, NX], "projection": projection,
        "grid_rows_covered_by_polnaria_sheet": rows,
        "grid_lat_range_of_sheet": [round(float(lat[southern].min()), 2),
                                    round(float(lat[southern].max()), 2)],
        "overlay_counts_cells": {
            "both_land": int(agree_land.sum()),
            "world_wins_polnaria_water_world_land": int(world_wins.sum()),
            "detail_only_polnaria_land_world_water": int(detail_only.sum()),
            "both_sea": int(agree_sea.sum()),
        },
        "collisions": {
            "world_land_without_polnaria_elevation": int(need_fill.sum()),
            "fill_applied": report_fill,
            "note": "R6 gives these cells to the world map, so they are land with no elevation "
                    "from any sheet. R10: filled with derivation 11's plains formula.",
            "detail_only_note": "Polnaria land where the world map shows water. R6 did not rule "
                                "on this direction; resolved to land under R5-4 detail-precedence "
                                "and reported here for the author to confirm or overturn.",
        },
        "off_grid_cap_preserved_natively": cap,
        "north_pole": {"rule": "R6: any unpictured terrain at the north pole is ocean, for now",
                       "grid_limit_deg": GRID_LAT,
                       "note": "The grid stops at +84.375. Everything poleward of it is ocean by "
                               "this ruling. No array change; recorded so the area and albedo "
                               "budgets at L4/EBM use it explicitly rather than by omission."},
    }
    np.savez_compressed(a.output / "polnaria_on_world.npz",
                        poln_land=poln_land, poln_elev=poln_elev, zone=zone,
                        world_wins=world_wins, detail_only=detail_only,
                        final_land=final_land, final_elev=final_elev,
                        _meta=np.array(json.dumps(report)))
    (a.output / "overlay_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["overlay_counts_cells"], indent=2))
    print(json.dumps(report["collisions"], indent=2))
    print(f"rows covered {rows}  lat {report['grid_lat_range_of_sheet']}")
    print(f"wrote {a.output}")


if __name__ == "__main__":
    main()
