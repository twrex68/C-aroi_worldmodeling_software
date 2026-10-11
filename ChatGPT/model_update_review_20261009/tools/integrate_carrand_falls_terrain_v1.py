"""Integrate approved break islands as immutable nested land/bed/water tiles.

Native island cells remain authoritative. The sparse 100 m coverage table
conserves their area and height moment, not their navigational connectivity.
Cliffs remain analytic faces bound to the exact approved coastline control.
"""
from pathlib import Path
import numpy as np
import inventory_carrand_v4 as inv
from build_carrand_break_islands_v3 import make_projection
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json

PROFILE = PKG / 'profiles/carrand_falls_terrain_integration_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    paths = {k: ROOT / v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input: ' + k)
    approval = load_json(paths['approval'])
    if not approval['approved'] or approval['island_design'] != cfg['inputs']['islands']:
        raise ValueError('Exact island approval required')
    design = load_json(paths['islands'])
    payload = ROOT / design['payload']['path']
    if file_identity(payload)['sha256'] != design['payload']['sha256']:
        raise ValueError('Changed island payload')
    with np.load(payload, allow_pickle=False) as src:
        data = {k: src[k] for k in src.files}
    with np.load(paths['patch'], allow_pickle=False) as src:
        original_wet = src['wet_after']
    world, frame = inv.geometry(load_json(paths['geometry']))
    native, _ = make_projection(load_json(paths['map_record'])['projection'], frame.transform)
    radius = world.planet.radius_m / 1000
    origin = np.array(cfg['aggregation_grid_origin_en_km'])
    coarse = cfg['aggregation_grid_step_km']
    sh = cfg['aggregation_grid_shape']
    arrays, rows, checks, aggregates = {}, [], {}, []
    for number, row in enumerate(design['islands'], 1):
        ident = row['id']; mask = data[ident + '_land']
        step = row['grid_step_km']; low = np.array(row['native_grid_origin_east_north_km'])
        E, N = np.meshgrid(low[0] + (np.arange(mask.shape[1]) + .5)*step,
                           low[1] + (np.arange(mask.shape[0]) + .5)*step)
        y, x = native(E, N)
        yy, xx = np.rint(y).astype(int)-1180, np.rint(x).astype(int)-3400
        valid = (yy >= 0) & (xx >= 0) & (yy < original_wet.shape[0]) & (xx < original_wet.shape[1])
        if not valid.all(): raise ValueError('Source footprint exceeded')
        supported = original_wet[yy, xx]
        wet = supported & ~mask
        # 0 = outside this water/island layer; mainland is owned elsewhere.
        kind = np.where(mask, 2, np.where(wet, 1, 0)).astype(np.uint8)
        z = data[ident + '_terrain_m']
        old_water = data[ident + '_water_before_island_m'].astype(np.float64)
        old_bed = data[ident + '_bed_before_island_m'].astype(np.float64)
        solid = np.where(mask, z, np.where(wet, old_bed, np.nan))
        water = np.where(wet, old_water, np.nan)
        depth = np.where(wet, old_water-old_bed, np.nan)
        arrays[ident + '_kind'] = kind
        arrays[ident + '_solid_m'] = solid
        arrays[ident + '_water_m'] = water
        # Depth is derived on read to avoid another persisted redundant field.
        weights = step**2*np.sinc(np.hypot(E, N)/(np.pi*radius))
        area = weights[mask].sum()
        mean = np.average(solid[mask]-row['upstream_water_datum_m'], weights=weights[mask])
        checks[ident + '_land_cells_exact'] = np.array_equal(kind == 2, mask)
        checks[ident + '_land_height_exact'] = np.array_equal(solid[mask], z[mask])
        checks[ident + '_water_excluded_from_land'] = np.isnan(water[mask]).all()
        checks[ident + '_wet_bed_and_surface_exact'] = np.array_equal(solid[wet], old_bed[wet]) and np.array_equal(water[wet], old_water[wet])
        checks[ident + '_positive_water_depth'] = np.all(depth[wet] > 0)
        checks[ident + '_mean_retained'] = abs(mean-row['target_mean_above_upstream_m']) < 1e-8
        checks[ident + '_island_only_replaces_original_water'] = supported[mask].all()
        # Split native cells into aligned 25 m child rectangles. Normalize
        # spherical child weights to each parent's saved area: no lost mass
        # and no change to the approved piecewise-constant height field.
        sub = cfg['minimum_subcell_step_km']; count = int(round(step/sub))
        if abs(count*sub-step) > 1e-12 or not np.allclose((low-origin)/sub, np.rint((low-origin)/sub), atol=1e-8, rtol=0):
            raise ValueError('Non-nested grid needs polygon intersection')
        east, north, a, height = E[mask], N[mask], weights[mask], solid[mask]
        offsets = [(i-(count-1)/2)*sub for i in range(count)]
        child_weights = [sub**2*np.sinc(np.hypot(east+dx,north+dy)/(np.pi*radius)) for dy in offsets for dx in offsets]
        norm = np.sum(child_weights, axis=0)
        keys, areas, moments = [], [], []
        for (dy, dx), w in zip([(dy,dx) for dy in offsets for dx in offsets], child_weights):
            cx = np.floor((east+dx-origin[0])/coarse).astype(np.int32)
            cy = np.floor((north+dy-origin[1])/coarse).astype(np.int32)
            if not ((cx >= 0) & (cy >= 0) & (cx < sh[1]) & (cy < sh[0])).all():
                raise ValueError('Aggregation domain clipped island')
            part = a*w/norm
            keys.append(cy*sh[1]+cx); areas.append(part); moments.append(part*height)
        key = np.concatenate(keys); unique, reverse = np.unique(key, return_inverse=True)
        wa = np.bincount(reverse, weights=np.concatenate(areas))
        wh = np.bincount(reverse, weights=np.concatenate(moments))
        aggregates.append((unique, np.full(len(unique), number, np.uint8), wa, wh))
        checks[ident + '_coarse_area_conserved'] = abs(wa.sum()/area-1) < 1e-12
        checks[ident + '_coarse_height_mean_conserved'] = abs(wh.sum()/wa.sum()-row['upstream_water_datum_m']-mean) < 1e-8
        rows.append(dict(id=ident,grid_origin_en_km=low.tolist(),grid_step_km=step,grid_shape=list(mask.shape),land_cells=int(mask.sum()),wet_cells=int(wet.sum()),area_km2=float(area),mean_above_upstream_m=float(mean),upstream_water_datum_m=row['upstream_water_datum_m'],coarse_cells=len(unique)))
    for i, key in enumerate(['coarse_cell_index','coarse_island_code','coarse_land_area_km2','coarse_land_height_m_km2']):
        arrays[key] = np.concatenate([a[i] for a in aggregates])
    checks['ten_distinct_island_ids'] = set(arrays['coarse_island_code']) == set(range(1,11))
    checks['source_inputs_unchanged'] = all(file_identity(p)['sha256'] == cfg['inputs'][k]['sha256'] for k,p in paths.items())
    output = report.with_name('CARRAND_FALLS_TERRAIN_v1.npz')
    with output.open('xb') as f: np.savez_compressed(f, **arrays)
    result = dict(schema='carrand-falls-nested-terrain-v1',inputs=cfg['inputs'],payload=dict(path=output.relative_to(ROOT).as_posix(),**file_identity(output)),tiles=rows,base_falls=cfg['inputs']['design'],island_faces=cfg['inputs']['islands'],kind_codes={'0':'outside layer, no terrain claim','1':'open water with separate bed and surface','2':'approved island land; no water surface'},composition_order='Within an island tile use kind 1/2. Outside tile support use approved base Falls fields. Mainland, estuary outside approved bed coverage and the rest of the system require their own layers.',source_water_interpretation='Saved local design water/bed samples from the reviewed island control. They are not recomputed hydraulic levels.',aggregation=dict(origin_en_km=origin.tolist(),step_km=coarse,shape=sh,method='Aligned rectangle subdivision to 25 m; conserve native spherical midpoint area and terrain first moment independently for every island.',semantics='Fractional coverage only; retain native masks and analytic cliffs for topology and water routing. Never threshold this coverage into the authoritative shoreline.'),geometry_approved=True,full_terrain_adopted=False,hydrology_computed=False)
    control = report.with_name('CARRAND_FALLS_TERRAIN_v1.json'); write_new_json(control, result)
    write_new_json(report, dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},control=dict(path=control.relative_to(ROOT).as_posix(),**file_identity(control)),tiles=rows))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker, extra_sources=(Path(inv.__file__), ROOT/'ChatGPT/model_update_review_20261009/tools/build_carrand_break_islands_v3.py')))
