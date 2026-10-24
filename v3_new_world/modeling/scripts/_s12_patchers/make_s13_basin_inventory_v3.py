"""Repair physical lake-bed reporting in the existing S13 basin inventory line.

REUSE CHECK: c1_s13_basin_inventory_v2.py is the nearest same-line asset;
the October 19 reuse inventory and handoff identify its surface-as-bed defect.
No separate basin checker or lake-bed producer is introduced.
"""
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "c1_s13_basin_inventory_v2.py"
TARGET = ROOT / "c1_s13_basin_inventory_v3.py"
EXPECTED = "84d9d5ac262e3ff3f1f08cc29427f6c5cb59b23d0c8a256a62be2161d697ec05"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: v2 anchor count {body.count(old)}: {old[:72]!r}")
    return body.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v2 source differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body, "c1_s13_basin_inventory_v2.py (CANDIDATE,", "c1_s13_basin_inventory_v3.py (CANDIDATE, physical-bed reporting; v2 parent. REUSE CHECK: v2, current handoff and 19 October inventory; same checker line.\n\nc1_s13_basin_inventory_v2.py (CANDIDATE,")
    body = replace_once(body, 'VERSION = "c1_s13_basin_inventory_v2"', 'VERSION = "c1_s13_basin_inventory_v3"')
    body = replace_once(body,
        'continent_ids=None, min_depth_m=0.5, min_area_km2=10.0, enclosure_min_km2=None, rim_km=RIM_RING_KM,',
        'continent_ids=None, lake_bed=None, water_surface=None, min_depth_m=0.5, min_area_km2=10.0, enclosure_min_km2=None, rim_km=RIM_RING_KM,')
    body = replace_once(body,
        '    H, W = z.shape\n    enclosure_min_km2 =',
        '''    H, W = z.shape
    if (lake_bed is None) != (water_surface is None):
        raise ValueError("Physical lake bed and water surface must be supplied together")
    if lake_bed is not None and (lake_bed.shape != z.shape or water_surface.shape != z.shape):
        raise ValueError("Physical lake fields must match the terrain grid")
    if lake_bed is not None and (np.isfinite(lake_bed[lake_id <= 0]).any() or
                                 np.isfinite(water_surface[lake_id <= 0]).any()):
        raise ValueError("Physical lake fields extend outside identified lakes")
    enclosure_min_km2 =''')
    body = replace_once(body,
        '''        bed_min = float(z[m].min()); bed_mean = float(z[m].mean())
        surface_level = float(np.median(z[m]))
        flat_ok = bool(np.isclose(bed_min, bed_mean, atol=1e-6) and np.isclose(bed_mean, surface_level, atol=1e-3))''',
        '''        physical = lake_bed is not None and np.isfinite(lake_bed[m]).any()
        if physical and (not np.isfinite(lake_bed[m]).all() or not np.isfinite(water_surface[m]).all()):
            raise ValueError(f"Incomplete physical bed/water surface for lake {lid}")
        if lake_bed is not None and np.isinf(lake_bed[m]).any():
            raise ValueError(f"Infinite physical bed value for lake {lid}")
        if lake_bed is not None and not physical and np.isfinite(water_surface[m]).any():
            raise ValueError(f"Water surface without a physical bed for lake {lid}")
        surface_values = water_surface[m] if physical else z[m]
        if not np.isfinite(surface_values).all():
            raise ValueError(f"Nonfinite lake surface for lake {lid}")
        if physical and not np.allclose(surface_values, z[m], rtol=0, atol=1e-3):
            raise ValueError(f"Physical water surface differs from supplied terrain for lake {lid}")
        surface_level = float(np.median(surface_values))
        flat_ok = bool(np.max(np.abs(surface_values - surface_level)) <= 1e-3)
        if physical and not flat_ok:
            raise ValueError(f"Physical lake surface is not level for lake {lid}")
        if physical:
            depths = surface_values - lake_bed[m]
            if np.any(depths <= 0):
                raise ValueError(f"Nonpositive physical lake depth for lake {lid}")
            if not np.isfinite(area[m]).all() or np.any(area[m] <= 0):
                raise ValueError(f"Invalid cell area for lake {lid}")
            bed_min = round(float(lake_bed[m].min()), 2)
            bed_mean = round(float(np.average(lake_bed[m], weights=area[m])), 2)
            mean_depth = round(float(np.average(depths, weights=area[m])), 2)
            max_depth = round(float(depths.max()), 2)
            storage = round(float(np.sum(depths * area[m]) * 1e-3), 3)
        else:
            bed_min = bed_mean = mean_depth = max_depth = storage = ""''')
    body = replace_once(body,
        '''        row = dict(lake_id=lid, n_cells=n_cells, area_km2=round(area_km2, 2), bed_min_m=round(bed_min, 2),
                   bed_mean_m=round(bed_mean, 2), surface_level_m=round(surface_level, 2), flat_ok=flat_ok)''',
        '''        row = dict(lake_id=lid, n_cells=n_cells, area_km2=round(area_km2, 2), bed_min_m=bed_min,
                   bed_mean_m=bed_mean, surface_level_m=round(surface_level, 2), flat_ok=flat_ok,
                   physical_bed=bool(physical), depth_mean_m=mean_depth, depth_max_m=max_depth,
                   geometric_storage_km3=storage)''')
    body = replace_once(body,
        '''    summ["lakes"] = dict(n_lakes=len(lake_ids), outlet_found=int(sum(1 for r in lake_rows if r.get("outlet_found"))),
                          outlet_blocked=int(sum(1 for r in lake_rows if r.get("outlet_found") is False)))''',
        '''    summ["lakes"] = dict(n_lakes=len(lake_ids), outlet_found=int(sum(1 for r in lake_rows if r.get("outlet_found"))),
                          outlet_blocked=int(sum(1 for r in lake_rows if r.get("outlet_found") is False)),
                          physical_bed_lakes=int(sum(r["physical_bed"] for r in lake_rows)),
                          physical_bed_cells=int(sum(r["n_cells"] for r in lake_rows if r["physical_bed"])))''')
    body = replace_once(body,
        '    ap.add_argument("--continent-ids", default=None, help="per-cell continent id npy (optional; majority vote)")',
        '''    ap.add_argument("--continent-ids", default=None, help="per-cell continent id npy (optional; majority vote)")
    ap.add_argument("--lake-bed", default=None, help="physical solid bed npy; NaN outside supplied complete lake IDs")
    ap.add_argument("--water-surface", default=None, help="paired physical water-surface npy; NaN outside supplied lake IDs")''')
    body = replace_once(body,
        '''    rows, lake_rows, summ, lab, depth = compute(
        z, cls, lake_id, land_final, area, basins=basins, interior_mask=interior_mask, district_mask=district_mask,
        continent_ids=continent_ids, min_depth_m=a.min_depth_m, min_area_km2=a.min_area_km2,''',
        '''    lake_bed = np.load(a.lake_bed) if a.lake_bed else None
    water_surface = np.load(a.water_surface) if a.water_surface else None
    rows, lake_rows, summ, lab, depth = compute(
        z, cls, lake_id, land_final, area, basins=basins, interior_mask=interior_mask, district_mask=district_mask,
        continent_ids=continent_ids, lake_bed=lake_bed, water_surface=water_surface,
        min_depth_m=a.min_depth_m, min_area_km2=a.min_area_km2,''')
    body = replace_once(body,
        '''    summ["basins"] = a.basins
    summ["masks"] =''',
        '''    summ["basins"] = a.basins
    summ["physical_lake_fields"] = dict(bed=a.lake_bed, bed_sha256=sha_file(a.lake_bed) if a.lake_bed else None,
                                          surface=a.water_surface, surface_sha256=sha_file(a.water_surface) if a.water_surface else None)
    summ["masks"] =''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: v3 exists with different content")
    else:
        TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("v3 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
