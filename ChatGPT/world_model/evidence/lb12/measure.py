"""Time one parallel replay of nine m12 basins plus all six co28 strips in 24/74. All children stay in one job."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter as clock
import traceback

parser = argparse.ArgumentParser()
for name in ('root','work','out'):
    parser.add_argument('--'+name, required=True, type=Path)
parser.add_argument('--slot', type=int)
args = parser.parse_args()
args.out.mkdir(exist_ok=True)
def failure(kind, value, trace):
    (args.out/f'failure-{args.slot}.txt').write_text(''.join(
        traceback.format_exception(kind,value,trace)),encoding='utf8')
sys.excepthook = failure
model_dir = args.root/'ChatGPT/world_model'
previous = model_dir/'evidence/m12'
# Disjoint sets balance the number of cells in the padded frames.
groups = ((0,2), (5,1), (3,8), (4,6,7))

coast_ready = model_dir/'evidence/co28/check_r2/out/READY.json'
strips = sorted((r for r in json.loads(coast_ready.read_text())['tiles']
                 if r['block'] == '24/74'),key=lambda r:r['id'])
assert len(strips) == 6 and sum(r['land_cells'] for r in strips) == 130680

if args.slot is None:
    start = clock()
    sources = {
        coast_ready:'78f8c5f9900975810c42ab4a2cb688327a2ccbc5ef9d9a720fe282ed51b92a7d',
        model_dir/'lp_reviewed_coast.py':'ef0bf72e9a0dfa10e39b51f2ce6e0b270f9db11cdc77f073c9690ce6892b03af',
        model_dir/'evidence/co28/check.py':'6f625c79938065b010b954d86c04ce7ea2815220fe7f9b2837be46cd38bfb84a',
        model_dir/'network_first.py':'3f3ae3addb78f9f452a711ae17f10f4ae87e2094a70a18f9a975970780283785',
        model_dir/'lp_plain_catchment.py':'a68c8b8aa34aa9386f00471f91132af3421b80dd98c6a43abfcc99d4f4d964c8',
        args.root/'v3_new_world/modeling/scripts/cearoi_erosion_v4.py':'88ca67f597a9c5cb4a03d09a1c07fc089fe4dc661dfb9fcd46e4cdf4ddc58343',
        model_dir/'evidence/is28/check_r6/out/READY.json':'77da67f93da4a9332838913c9de6e07b1394abce175ff8b971303f853b230fd9'}
    for path, digest in sources.items():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, path
    assert sorted(i for indices in groups for i in indices) == list(range(9))
    manifest = json.loads(Path(__file__).with_name('cache.json').read_text())
    pool = []
    for slot in range(len(groups)):
        target = Path(os.environ['NUMBA_CACHE_DIR'])/str(slot)
        for item in manifest:
            rel = Path(item['file'])
            assert not rel.is_absolute() and '..' not in rel.parts and rel.suffix in ('.nbi','.nbc')
            payload = (previous/'batch_r1/w/n'/rel).read_bytes()
            assert hashlib.sha256(payload).hexdigest() == item['sha256']
            dest = target/rel
            dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open('xb') as fh:
                fh.write(payload)
        pool.append(subprocess.Popen([sys.executable,'-B',*sys.argv,'--slot',str(slot)],
            env=dict(os.environ, NUMBA_CACHE_DIR=str(target))))
    codes = [child.wait() for child in pool]
    if any(codes):
        raise RuntimeError(codes)
    runs = [json.loads((args.out/f'part-{i}.json').read_text()) for i in range(len(groups))]
    baseline = json.loads((previous/'batch_r1/out/times.json').read_text())
    tiles = sorted(tile for run in runs for tile in run['tiles'])
    cells = sum(run['cells'] for run in runs)
    assert tiles == sorted(baseline['tiles']) and cells == baseline['cells'] == 175140
    land = set()
    for run in runs:
        for name, coords in run['ownership'].items():
            assert coords and not land.intersection(coords), name
            land.update(coords)
    extra = [r for run in runs for r in run['strips']]
    assert sorted(r['id'] for r in extra) == [r['id'] for r in strips]
    assert sum(r['exits'] for r in extra) == 726
    cells += sum(r['cells'] for r in extra)
    assert cells == 305820 and sum(len(run['ownership']) for run in runs) == 15
    (args.out/'times.json').write_text(json.dumps(dict(cells=cells,tiles=tiles,
        native_dry_locations=len(land),strip_exits=726,
        parent_seconds=clock()-start,parts=runs),indent=2))
    sys.exit(0)

import numpy as np
from world_model import lp_plain_catchment as pc
start = clock()
model = pc.PlainCatchments(Path(os.environ['CEAROI_ROOT']))
ready = pc.MODEL / 'evidence/is28/check_r6/out/READY.json'
rows = json.loads(ready.read_text())['accepted']
by_hash = {r['blob']['sha256']: r for r in rows}
job = args.out.parent.name.split('_')[0]
selected = [rows[i] for i in groups[args.slot]]
times = dict(controls=0., graph=0., solve=0., checks=0., export=0.)
cells = 0
ownership = {}

def record_land(name, packet, expected):
    dry = np.isfinite(packet['land_height_m'])
    assert dry.sum() == expected
    y,x = np.broadcast_arrays(packet['native_y'],packet['native_x'])
    assert y.shape == dry.shape
    ownership[name] = np.unique(y[dry].astype(np.int64)*8192+x[dry]).tolist()

def instrument(owner, name, phase):
    original = getattr(owner, name)
    def measured(*a, **kw):
        before = clock()
        result = original(*a, **kw)
        times[phase] += clock()-before
        return result
    setattr(owner, name, measured)

instrument(model, 'sample', 'graph')
junction = pc.adjoining_ground
paired_sha = '44b6e5a98aa4333a04dad7dc0aa266a81e395172ed36df9a0623ccfe23ae9877'
instrument(pc, 'check_routes', 'checks')
instrument(pc, 'generated_metric_summary', 'checks')
times['controls'] = clock()-start
for row in selected:
    t = clock()
    journal = args.root / row['journal']
    commit = journal / 'commit-000001.json'
    pc.checked_sha(commit, row['commit']['sha256'])
    state = json.loads(commit.read_text())['state']
    # The two pre-junction packets used the earlier exterior collar policy.
    # Only adjoining_ground differs between the two archived sources.
    pc.adjoining_ground = junction
    if state['module_sha256'] == paired_sha:
        import importlib.util
        source = pc.MODEL/'evidence/is28/paired_producer.py'
        pc.checked_sha(source, paired_sha)
        spec = importlib.util.spec_from_file_location('world_model.paired', source)
        paired = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(paired)
        pc.adjoining_ground = paired.adjoining_ground
    instrument(pc, 'adjoining_ground', 'controls')
    neighbors = [by_hash[k] for k in state.get('adjoining_blob_sha256', [])]
    original = journal / row['blob']['path']
    pc.checked_sha(original, row['blob']['sha256'])
    times['controls'] += clock()-t
    previous = sum(times.values())
    t = clock()
    result, info = model.make(tuple(row['outlet_yx']), 6,
        texture_shares=(state['selected']['texture_share'],), adjoining=neighbors)
    times['solve'] += clock()-t-(sum(times.values())-previous)
    assert info['accepted'] and info['fine_cells'] == row['dry_samples'], info
    t = clock()
    target = args.out / (row['tile']+'.npz')
    np.savez_compressed(target, **result)
    times['export'] += clock()-t
    t = clock()
    with np.load(original) as old, np.load(target) as new:
        record_land(row['tile'],new,info['fine_cells'])
        assert set(old.files) == set(new.files)
        for name in old.files:
            assert np.array_equal(old[name], new[name], equal_nan=True), (row['tile'], name)
    times['checks'] += clock()-t
    cells += info['fine_cells']
from world_model.lp_reviewed_coast import ReviewedCoasts
from world_model.evidence.co28.check import sea_destinations
import cearoi_metric_v1 as planet

t = clock()
coast = ReviewedCoasts(Path(os.environ['CEAROI_ROOT']))
extra = []
for row in strips[args.slot::4]:
    key = row['id']
    folder = args.out/key
    tile = coast.tiles[key]
    pc.declared.require_inside('lp',tile['native_bbox'],root=coast.root)
    assert tile['native_bbox'] == row['native_bbox']
    source = args.root/row['blob']
    pc.checked_sha(source,row['blob_sha256'])
    pc.checked_sha(args.root/row['journal']/'commit-000001.json',row['commit_sha256'])
    state = coast.execute(key,folder)
    assert coast.execute(key,folder,resume=True) == state
    doc = json.loads((folder/'journal/commit-000001.json').read_text())
    blob = folder/'journal'/doc['blob']['path']
    pc.checked_sha(blob,doc['blob']['sha256'])
    with np.load(source) as old, np.load(blob) as new:
        assert set(old.files) == set(new.files)
        for name in old.files:
            assert np.array_equal(old[name],new[name],equal_nan=True),(key,name)
        record_land(key,new,row['land_cells'])
        z,sea,receiver,lat = [new[k] for k in ('land_height_m','water_surface_m','receiver','latitude')]
    dry,wet = np.isfinite(z),np.isfinite(sea)
    assert (dry^wet).all() and (sea[wet]==0).all() and (z[dry]>0).all()
    assert (receiver[wet]<0).all()
    full = np.where(dry,z,sea)
    dest = receiver.ravel().copy()
    land = np.flatnonzero(dry)
    assert ((dest[land]>=0)&(dest[land]<full.size)).all()
    assert (full.ravel()[dest[land]]<full.ravel()[land]).all()
    dest[wet.ravel()] = np.flatnonzero(wet)
    for _ in range(full.size.bit_length()):
        dest = dest[dest]
    assert wet.ravel()[dest].all()
    frame = state['frame']
    pitch = frame['dlon_deg']*np.cos(np.radians(lat))*1000*planet.KM_PER_DEG
    exits = sea_destinations(full,wet,pitch)
    assert exits == row['raw_sea_outlets']
    core = dry.copy()
    core[:21] = core[-21:] = False
    core[:,:21] = core[:,-21:] = False
    measured = pc.generated_metric_summary(full,core,frame)['metrics']
    assert not row['outside'] and all(measured[k] == v for k,v in row['measures'].items())
    extra.append(dict(id=key,cells=int(dry.sum()),exits=exits,blob=doc['blob']['sha256']))
times['coast_total'] = clock()-t
(args.out/f'part-{args.slot}.json').write_text(json.dumps(dict(seconds=times,cells=cells,
    ownership=ownership,strips=extra,tiles=[r['tile'] for r in selected]),indent=2))
