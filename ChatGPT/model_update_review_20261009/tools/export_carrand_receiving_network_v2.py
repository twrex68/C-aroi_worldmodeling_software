"""Export the complete repaired receiving network for the glacial consumer.

Retain full feature geometry and stations. Densification is the same registered
operator as the six-feature proof. Compact JSON avoids duplicated pretty-print
payloads; the bounded job still refuses an oversized product before publishing.
"""
import ast
import io
import json
from pathlib import Path
import sys
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, file_identity, load_json, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
import carrand_receiving_raster_v1 as raster

PROFILE = None  # Set from the exact registered part report name in the entry point.


def worker(report):
    cfg = load_json(PROFILE)
    for ref in cfg['inputs'].values():
        assert file_identity(ROOT / ref['path'])['sha256'] == ref['sha256'], ref['path']
    links = read(cfg['inputs']['links']); data = arrays(links['payload'])
    old = read(cfg['inputs']['six_contract']); old_json = read(old['control_json'])
    old_arrays = arrays(old['control_npz'])
    old_rows = {r['id']: r for r in old_json['features']}
    sys.path.insert(0, str(ROOT / 'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    geom = SGEO.sheet_geom('lp', 7572, 8192)
    controls, dense, rows = [], {}, []
    ids = [f['id'] for f in links['features']]
    checks = dict(all_3941_unique=len(ids) == len(set(ids)) == 3941,
                  all_parent_identities_present=all(f['parent'] is None or f['parent'] in ids for f in links['features']),
                  all_dense_registered=True, all_original_vertices_preserved=True,
                  all_station_fractions_present=True, six_features_exact=True)
    max_error = 0.
    for i in range(cfg['first_index'], cfg['last_index']):
        source = links['features'][i]
        sampled = raster.feature(data, i, geom)
        a, b = data['station_offset'][i:i+2]
        lo, hi = data['geometry_offset'][i:i+2]
        line = data['geometry_native_yx'][lo:hi]
        fid = source['id']
        yy, xx, cf = sampled['y'], sampled['x'], sampled['frac']
        checks['all_dense_registered'] &= bool(np.isfinite(yy).all() and np.isfinite(xx).all() and
            (yy >= 0).all() and (yy < 7572).all() and (xx >= 0).all() and (xx < 8192).all() and
            cf[0] == 0 and cf[-1] == 1 and (np.diff(cf) > 0).all())
        indices = np.searchsorted(cf, sampled['vertex_frac'])
        replay = np.stack((yy[indices], xx[indices]), axis=1)
        max_error = max(max_error, float(np.max(np.abs(replay-line))))
        checks['all_original_vertices_preserved'] &= np.array_equal(replay, line)
        sf = data['station_frac'][a:b]
        checks['all_station_fractions_present'] &= bool(np.array_equal(cf[np.searchsorted(cf, sf)], sf))
        feat = dict(id=fid, kind=source['kind'], datum='receiving', receiving_level_m=source['receiver_level_m'],
            floor_depth_m_below_local_upland=source['mouth_depth_m'], length_km_measured=source['physical_length_km'],
            stations=[dict(frac=float(f), width_km=float(w), depth_m=float(d)) for f,w,d in
                      zip(sf, data['station_width_km'][a:b], data['station_depth_m'][a:b])])
        controls.append(feat)
        for key, value in [('centre_y', yy), ('centre_x', xx), ('centre_frac', cf)]:
            dense[fid+'__'+key] = value
            if fid in old_rows:
                checks['six_features_exact'] &= np.array_equal(value, old_arrays[fid+'__'+key])
        if fid in old_rows:
            checks['six_features_exact'] &= feat == old_rows[fid]
        rows.append(dict(id=fid, parent=source['parent'], root=source['root'], dense_points=len(cf),
            stations=int(b-a), vertices=int(hi-lo), geometry_link_added=source['geometry_link_added']))
    assert all(checks.values()), checks
    control = dict(schema_version=2, width_convention='full_width', features=controls,
        source_links=cfg['inputs']['links'], feature_index_range=[cfg['first_index'], cfg['last_index']], scope='Bounded part of the complete 3941-feature repaired receiving network. Original geometry, receiving references and physical stations retained. Source export, not carved terrain or physical-flow validation.')
    packed = io.BytesIO(); np.savez_compressed(packed, **dense)
    control_bytes = (json.dumps(control, ensure_ascii=False, allow_nan=False, separators=(',', ':'))+'\n').encode('utf-8')
    pack_size = packed.tell(); json_size = len(control_bytes)
    # Leave at least 1 MiB for start/provenance/records under the unchanged cap.
    assert pack_size+json_size < 7*1048576, (pack_size, json_size)
    payload = report.parent/'CARRAND_RECEIVING_NETWORK_PART_v2.npz'
    with payload.open('xb') as f:
        f.write(packed.getbuffer())
    json_path = payload.with_suffix('.json')
    with json_path.open('xb') as f:
        f.write(control_bytes)
    result = dict(passed=True, checks={k:bool(v) for k,v in checks.items()}, inputs=cfg['inputs'],
        payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
        control=dict(path=json_path.relative_to(ROOT).as_posix(), **file_identity(json_path)),
        feature_index_range=[cfg['first_index'], cfg['last_index']], measurements=dict(features=len(rows), primaries=sum(r['parent'] is None for r in rows),
            dense_points=sum(r['dense_points'] for r in rows), stations=sum(r['stations'] for r in rows),
            original_vertices=sum(r['vertices'] for r in rows), vertex_error_max_native_cells=max_error,
            npz_bytes=pack_size, json_bytes=json_size),
        scope='One bounded part of the complete consumer control pack; full current terrain, component/summit and hydraulic checks remain.')
    # Per-feature coverage manifest is kept once, independently of the payload.
    manifest = report.parent/'CARRAND_RECEIVING_NETWORK_PART_MANIFEST_v2.json'
    write_new_json(manifest, dict(result, features=rows))
    write_new_json(report, dict(result, manifest=dict(path=manifest.relative_to(ROOT).as_posix(), **file_identity(manifest))))


if __name__ == '__main__':
    import re
    report_arg = Path(sys.argv[sys.argv.index('--report') + 1])
    generation = report_arg.parent.stem if '--worker' in sys.argv else report_arg.stem
    if not re.fullmatch(r'carrand_receiving_network_part_[1-4]_v2', generation):
        raise SystemExit('Exact registered part generation name required')
    PROFILE = PKG / 'profiles' / (generation + '.json')
    local = Path(__file__).parent; seen = set(); queue = [Path(__file__)]
    while queue:
        source = queue.pop()
        for node in ast.walk(ast.parse(source.read_text(encoding='utf-8'))):
            names = [node.module] if isinstance(node, ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node, ast.Import) else []
            for name in names:
                child = local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:
                    seen.add(child); queue.append(child)
    raise SystemExit(run(__file__, PROFILE, worker, extra_sources=tuple(sorted(seen))))
