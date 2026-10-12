"""Bind the 26 actual old-seal cells to exact current geometry and source bits."""
import ast
import sys
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
import inspect_carrand_source_support_v1 as crops
import carrand_receiving_raster_v1 as raster
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain

PROFILE = PKG / 'profiles/carrand_receiving_seals_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    for ref in cfg['inputs'].values():
        assert file_identity(ROOT / ref['path'])['sha256'] == ref['sha256'], ref['path']
    survey = read(cfg['inputs']['survey']); saved = arrays(survey['payload'])
    selected = [(i, r) for i, r in enumerate(survey['links']) if r['release_cells']]
    assert len(selected) == 6
    boxes = [r['bbox'] for _, r in selected]
    classes = crops.member_crops(ROOT / cfg['inputs']['partition']['path'], 'cls', boxes)
    bits = crops.member_crops(ROOT / cfg['inputs']['aux']['path'], 'protect', boxes)
    lake = crops.member_crops(ROOT / cfg['inputs']['partition']['path'], 'lake_id', boxes)
    indices = saved['release_global_native_index']; y, x = indices // 8192, indices % 8192
    model = SaralSystemTerrain(ROOT / cfg['inputs']['terrain']['path'])
    query = model.sample_native(y, x)
    checks = dict(exactly_26_unique_cells=len(indices) == 26 and np.all(np.diff(indices) > 0),
                  no_current_water_or_island=np.all(query['kind'] == 0),
                  no_accepted_bank_or_valley_control=not np.any((query['bank_contributors'] > 0) | query['valley_grade_applied']),
                  all_original_bits_exactly_one=True, all_original_classes_twelve=True,
                  no_original_lake_cells=True, exact_footprint_union=True,
                  original_seal_outside_footprint_not_selected=True)
    cells = set(); feature_rows = []
    for (i, row), cls, raw, ll in zip(selected, classes, bits, lake):
        key = f'link_{i:03d}_'; mask = saved[key + 'release']; footprint = saved[key + 'child_profile_fraction'] < 1
        expected = footprint & (raw == 1) & (cls == 12) & (ll == 0)
        checks['exact_footprint_union'] &= np.array_equal(mask, expected)
        checks['all_original_bits_exactly_one'] &= np.all(raw[mask] == 1)
        checks['all_original_classes_twelve'] &= np.all(cls[mask] == 12)
        checks['no_original_lake_cells'] &= not np.any(ll[mask])
        checks['original_seal_outside_footprint_not_selected'] &= not np.any(mask & ~footprint)
        yy, xx = np.nonzero(mask); glob = (yy + row['bbox'][0]) * 8192 + xx + row['bbox'][2]
        cells.update(glob.tolist())
        feature_rows.append(dict(id=row['id'], parent=row['parent'], release_global_native_index=glob.tolist()))
    checks['exact_footprint_union'] &= cells == set(indices.tolist())
    # Export the exact six whole-feature controls for the opt-in consumer proof.
    # These are a scoped pack, not the later all-3941-feature production pack.
    sys.path.insert(0, str(ROOT / 'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    geom = SGEO.sheet_geom('lp', 7572, 8192)
    links = read(cfg['inputs']['links']); data = arrays(links['payload'])
    byid = {r['id']: (i, r) for i, r in enumerate(links['features'])}
    dense, features = {}, []
    for row in feature_rows:
        i, src = byid[row['id']]; f = raster.feature(data, i, geom)
        a, b = data['station_offset'][i:i + 2]
        fid = row['id']
        for k, v in [('centre_y', f['y']), ('centre_x', f['x']), ('centre_frac', f['frac'])]:
            dense[fid + '__' + k] = v
        features.append(dict(id=fid, kind=src['kind'], datum='receiving', receiving_level_m=src['receiver_level_m'],
                             floor_depth_m_below_local_upland=src['mouth_depth_m'], length_km_measured=src['physical_length_km'],
                             stations=[dict(frac=float(a), width_km=float(b), depth_m=float(c)) for a, b, c in
                                       zip(data['station_frac'][a:b], data['station_width_km'][a:b], data['station_depth_m'][a:b])]))
    npz = report.parent / 'CARRAND_SIX_RECEIVING_CONTROLS_v1.npz'
    with npz.open('xb') as f:
        np.savez_compressed(f, **dense)
    control = npz.with_suffix('.json')
    write_new_json(control, dict(schema_version=2, features=features,
                                 scope='Exact six generated receiving features touching obsolete seal cells; whole polylines retained. This scoped consumer pack is not the all-feature production control.'))
    rec = dict(schema='carrand-receiving-seal-contract-v1', passed=all(checks.values()),
               checks={k: bool(v) for k, v in checks.items()}, inputs=cfg['inputs'], native_shape=[7572, 8192],
               release_global_native_index=indices.tolist(), features=feature_rows,
               control_npz=dict(path=npz.relative_to(ROOT).as_posix(), **file_identity(npz)),
               control_json=dict(path=control.relative_to(ROOT).as_posix(), **file_identity(control)),
               rule='Only source class 12 / lake ID zero / raw protection byte exactly 1; current accepted water, islands and bank/valley controls excluded. Carry a separate receiving-only admission field. Original protection remains active for native terrain operators.',
               scope='26 registered cells, six exact control features. No general protection waiver, no installed pipeline or final terrain/hydraulic proof.')
    write_new_json(report.parent / 'CARRAND_RECEIVING_SEALS_v1.json', rec)
    write_new_json(report, rec)


if __name__ == '__main__':
    local = Path(__file__).parent; seen = set(); queue = [Path(__file__)]
    while queue:
        source = queue.pop()
        for node in ast.walk(ast.parse(source.read_text(encoding='utf-8'))):
            names = [node.module] if isinstance(node, ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node, ast.Import) else []
            for name in names:
                child = local / (name.split('.')[0] + '.py')
                if child.exists() and child not in seen:
                    seen.add(child); queue.append(child)
    raise SystemExit(run(__file__, PROFILE, worker, extra_sources=tuple(sorted(seen))))
