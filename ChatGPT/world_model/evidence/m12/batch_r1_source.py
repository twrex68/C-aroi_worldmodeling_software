"""Diagnostic only. Recompute the frozen is28 choices and compare saved arrays."""
import argparse
import json
import os
from pathlib import Path
from time import perf_counter as clock

import sys
import traceback

directory = Path(sys.argv[sys.argv.index('--out')+1])
directory.mkdir(parents=True, exist_ok=True)

def failure(kind, value, trace):
    (directory/'FAILURE.txt').write_text(''.join(traceback.format_exception(kind, value, trace)), encoding='utf-8')

sys.excepthook = failure

import numpy as np
from world_model import lp_plain_catchment as pc

parser = argparse.ArgumentParser()
for name in ('root', 'work', 'out'):
    parser.add_argument('--' + name, required=True, type=Path)
args = parser.parse_args()
start = clock()
model = pc.PlainCatchments(Path(os.environ['CEAROI_ROOT']))
ready = pc.MODEL / 'evidence/is28/check_r6/out/READY.json'
rows = json.loads(ready.read_text())['accepted']
by_hash = {r['blob']['sha256']: r for r in rows}
job = args.out.parent.name.split('_')[0]
selected = rows if job == 'batch' else [rows[ord(job)-97]]
times = dict(controls=0., graph=0., solve=0., checks=0., export=0.)
cells = 0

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
        assert set(old.files) == set(new.files)
        for name in old.files:
            assert np.array_equal(old[name], new[name], equal_nan=True), (row['tile'], name)
    times['checks'] += clock()-t
    cells += info['fine_cells']
(args.out/'times.json').write_text(json.dumps(dict(seconds=times, cells=cells,
    tiles=[r['tile'] for r in selected]), indent=2))
