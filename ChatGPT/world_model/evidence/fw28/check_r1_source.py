"""Read and independently validate every inland strip sample installed on F, including all seams."""
import argparse
from collections import Counter
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import traceback

import numpy as np

from world_model.lp_north_waterway import load_north
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from build import HERE, POLICY, save, publish_files


def reader(name, path):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def runs(mask):
    mid = mask.shape[1]//2
    left = np.logical_and.accumulate(mask[:,mid::-1], axis=1).sum(axis=1)
    right = np.logical_and.accumulate(mask[:,mid:], axis=1).sum(axis=1)
    return np.maximum(left+right-2, 0)*50


def run(args):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0,0,7572,8192], root=data)
    policy = load_json(POLICY)
    root = Path(policy['destination'])
    south_reader = reader('historical_south_reader', HERE.parent/'wy27/verify_waterway.py')
    north_reader = reader('historical_north_reader', HERE.parent/'nf27/check.py')
    south = south_reader.controls(args.root, data)
    north = north_reader.signed_inputs(data)
    source_depth = north[2]
    value = np.nan_to_num(source_depth, nan=0.).astype(float)
    support = np.isfinite(source_depth).astype(float)
    fitter = load_north(data)[0].common_stage
    owned = [load_json(HERE/f'{group}_r1/out/PUBLISHED.json') for group in ('south','north')]
    assert all(group['status']=='PASS' for group in owned)
    items = [r for group in owned for r in group['chunks']]
    snapshots = {}
    counts = Counter()
    strips = {}
    total_bytes = 0
    turns = []
    stable_files = {}
    for receipt in items:
        manifest = root/receipt['manifest']
        assert file_identity(manifest)['sha256'] == receipt['sha256']
        doc = load_json(manifest)
        for name, identity in doc['files'].items():
            assert file_identity(root/name) == identity
            assert name not in stable_files
            stable_files[name] = identity
            total_bytes += identity['bytes']
        if 'reach' not in doc['summary']:
            snapshots['turns'] = receipt
            for i in range(5):
                name = f'water/inland/turns/{i}.npz'
                previous = HERE.parent/'nf27/joins_r1/out'/f'j{i}'/'journal'
                archive = previous/load_json(previous/'commit-000001.json')['blob']['path']
                with np.load(archive) as original, np.load(root/name) as tile:
                    assert set(original.files)==set(tile.files)
                    for k in original.files:
                        np.testing.assert_array_equal(tile[k], original[k])
                    meta = load_json(root/f'restart/inland/turns/{i}.json')
                    east, north_m = np.meshgrid(tile['east_m'],tile['north_m'])
                    disk = np.hypot(east,north_m) <= 125.
                    assert tile['wet'][disk].all()
                    assert (tile['stage_m'][disk]-tile['bed_m'][disk] >= 5.).all()
                    assert np.max(np.abs(tile['stage_m'][disk]-meta['level_m'])) < 1.e-8
                    counts['turn_samples'] += int(tile['wet'].size)
                    counts['turn_wet'] += int(tile['wet'].sum())
                    turns.append(dict(name=meta['node'], level_m=meta['level_m'], sampled_wet=int(tile['wet'].sum())))
            continue
        summary = doc['summary']
        label = summary['reach']
        start, stop = summary['stations']
        prefix = f'water/inland/{label}/'
        file = next(name for name in doc['files'] if name.startswith(prefix) and name.endswith('.npz'))
        if not start:
            grid = load_json(root/f'restart/inland/{label}/grid.json')
            assert grid['spacing_m']==50 and grid['planet_radius_m']==10512070.
            strips[label] = dict(stations=0, wet=0, samples=0, length_m=grid['length_m'],
                lake_owned=0, lower_bound_edge_rows=0, unsounded_source_water=0,
                min_width_m=1.e10, min_centre_depth_m=1.e10, max_upstream_rise_m=0., first_stage_m=None,
                final_stage_m=None, previous_y=None, previous_x=None, total_stations=grid['stations'], chunks=[])
        series = strips[label]
        assert start == series['stations']
        with np.load(root/file, allow_pickle=False) as tile:
            f = {k:tile[k] for k in tile.files}
        y, x, stage, bed, wet = (f[k] for k in ('native_y','native_x','stage_m','bed_m','wet'))
        mids = slice(wet.shape[1]//2-1, wet.shape[1]//2+2)
        np.testing.assert_array_equal(f['station_index'], np.arange(start,stop))
        np.testing.assert_array_equal(f['chainage_m'], np.minimum(np.arange(start,stop)*50.,series['length_m']))
        assert (np.diff(f['offset_m'])==50.).all() and np.isfinite(y).all() and np.isfinite(x).all()
        assert ((y >= -.5)&(y < 7571.5)&(x >= -.5)&(x < 8191.5)).all()
        assert np.array_equal(wet, np.isfinite(stage)) and np.array_equal(wet, np.isfinite(bed))
        depth = stage-bed
        assert np.all(depth[wet]>=0.) and np.all(depth[:,mids]>=5.)
        if label=='south':
            proof = south_reader.measure(f, {'station_cells':[start,stop]}, *south)
            assert proof['rows']==stop-start and proof['width_at_depth']['5.0']['rows_meeting_two_hull_screen']==stop-start
        else:
            expected_wet, expected_depth, expected_stage, lake_ids = north_reader.source_fields(
                north, y, x, fitter.evaluate(y,x), value, support)
            np.testing.assert_array_equal(wet, expected_wet)
            np.testing.assert_array_equal(f['named_lake_id'], lake_ids)
            np.testing.assert_allclose(depth, expected_depth, atol=1.e-8,rtol=0)
            np.testing.assert_allclose(stage, expected_stage, atol=1.e-8,rtol=0)
            series['unsounded_source_water'] += int(np.count_nonzero(f['source_water'] & ~wet))
            if label.startswith('north'):
                with np.load(HERE.parent/f'nf27/build_r2/out/leg{label[-1]}.npz') as earlier:
                    for field in ('native_y','native_x','stage_m','bed_m'):
                        np.testing.assert_allclose(f[field][:,mids], earlier[field][start:stop], atol=1.e-8,rtol=0)
        clearance = runs(wet & (depth>=5.))
        assert (clearance>=79.51624683145567).all()
        ny, nx, levels = y[:,mids], x[:,mids], stage[:,mids]
        if series['previous_y'] is not None:
            ny = np.vstack((series['previous_y'],ny))
            nx = np.vstack((series['previous_x'],nx))
            levels = np.vstack((series['last_tracks'],levels))
        else:
            series['first_stage_m'] = float(levels[0,1])
        # Recompute signed orientation at all four corners, including between two published files.
        dy, dx = np.diff(ny,axis=0), np.diff(nx,axis=0)
        cy, cx = np.diff(ny,axis=1), np.diff(nx,axis=1)
        for s in (slice(None,-1),slice(1,None)):
            for t in (slice(None,-1),slice(1,None)):
                assert np.all(dy[:,s]*cx[t]-dx[:,s]*cy[t] > 0)
        series['previous_y'], series['previous_x'], series['last_tracks'] = ny[-1].copy(), nx[-1].copy(), levels[-1].copy()
        series['final_stage_m'] = float(levels[-1,1])
        series['max_upstream_rise_m'] = max(series['max_upstream_rise_m'], float(np.diff(levels,axis=0).max()))
        series['min_width_m'] = min(series['min_width_m'], float(clearance.min()))
        series['min_centre_depth_m'] = min(series['min_centre_depth_m'],float(depth[:,mids].min()))
        series['samples'] += wet.size
        series['wet'] += int(wet.sum())
        series['lake_owned'] += int((f['named_lake_id']>0).sum())
        series['lower_bound_edge_rows'] += int((wet[:,0]|wet[:,-1]).sum())
        series['stations'] = stop
        series['chunks'].append(dict(file=file, stations=[start,stop], release=receipt['manifest'],
                                     release_sha256=receipt['sha256']))
    assert len(strips)==9 and len(turns)==5
    for row in strips.values():
        for key in ('previous_y','previous_x','last_tracks'):
            row.pop(key)
        assert row['stations']==row.pop('total_stations') and row['max_upstream_rise_m']<1.e-7
    assert strips['south']['wet']==2615382 and strips['south']['stations']==34356
    assert sum(r['stations'] for name,r in strips.items() if name.startswith('north'))==41607
    assert sum(r['stations'] for name,r in strips.items() if name.startswith('shore'))==115
    result = dict(schema='lp-inland-water-network-v1', status='PASS', reach_count=6, shore_approaches=3,
        compiler_sha256=file_identity(HERE/'build.py')['sha256'], verifier_sha256=file_identity(__file__)['sha256'],
        retained_files=len(stable_files), stored_input_bytes=total_bytes, releases=len(items), reaches=strips,
        turns=turns, turn_release=snapshots['turns'], turn_samples=counts['turn_samples'], turn_wet=counts['turn_wet'],
        route_limits='Northern reaches supply a georeferenced 8 km sampling strip, including wet edges where the water extends farther. Through Carrand the current connection is the native lake route. Seasonal currents, vessel draft, achievable powered speed and complete across-lake 50 m bathymetry remain unverified.')
    with tempfile.TemporaryDirectory(dir=args.work) as td:
        target = Path(td)/'index.json'
        save(target, result)
        final = publish_files('inland-water-network-v1', {'restart/inland/index.json':target},
            dict(kind='verified inland wet-bed and stage inventory', releases=len(items), reaches=6,
                 shores=3, turns=5),policy,args.work)
        assert file_identity(root/'restart/inland/index.json')==file_identity(target)
    save(args.out/'CHECK.json', dict(**result, final_release=final))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):
        p.add_argument('--'+k, type=Path, required=True)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
