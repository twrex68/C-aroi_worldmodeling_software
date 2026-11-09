"""Read-only audit of existing arrays; never calls a terrain producer or solver."""
from pathlib import Path
import os, sys, json, time, hashlib, zipfile
import numpy as np

root = Path(__file__).resolve().parents[2]
ev = root / 'ChatGPT/world_model/evidence/LP_R04_20261025'
out = Path(__file__).parent
sys.path.insert(0, str(root / 'v3_new_world/modeling/scripts'))
import l3_source_support_v19 as source
import cearoi_s12_sheet_geom_v3 as geometry

started = time.perf_counter()
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8-sig'))
cfg = read(ev / 'all_rows_profile_20261101/profile.json')
with np.load(cfg['source']) as d:
    base, valid, protected = d['baseline_m'].astype(float), d['valid'], d['source_protected']
with np.load(cfg['guard']) as d:
    free, old_term, old_receiver = d['allowed'], d['terminals'], d['receivers']
with np.load(Path(cfg['output']) / 'terrain_75m.npz') as d:
    z = d['height_m']
q = read(cfg['qualification'])
h, w = z.shape
g = geometry.sheet_geom('lp', frame=q['frame'])
metric = g.geom_grid(np.arange(h, dtype=float), np.arange(w, dtype=float))
before = source.raw_drainage_transfer(base, valid, metric)
after = source.raw_drainage_transfer(z, valid, metric)
changed = valid & (before['terminals'] != after['terminals'])
result = dict(shape=list(z.shape), dtype=str(z.dtype), cells=z.size,
    editable_cells=int(free.sum()), valid_cells=int(valid.sum()),
    grid_qualification=q['cardinal_step_km_min_max'],
    baseline_receivers_reproduced=bool(np.array_equal(before['receivers'], old_receiver)),
    baseline_terminals_reproduced=bool(np.array_equal(before['terminals'], old_term)),
    changed_terminal_count=int(changed.sum()),
    changed_held_terminals=int((changed & ~free).sum()),
    changed_editable_terminals=int((changed & free).sum()),
    changed_indices=np.flatnonzero(changed).tolist(),
    held_exact=bool(np.array_equal(z[~free], base[~free], equal_nan=True)),
    protected_exact=bool(np.array_equal(z[protected], base[protected], equal_nan=True)),
    changed_editable_heights=int(np.count_nonzero(z[free] != base[free])),
    editable_delta_min_max=[float(np.min(z[free]-base[free])), float(np.max(z[free]-base[free]))],
    finite_valid=bool(np.isfinite(z[valid]).all()))
with np.load(cfg['assembly']) as d:
    gx, gy, context = d['east_difference_m'], d['south_difference_m'], d['context_owner']
curl = gx[:-1] + gy[:,1:] - gx[1:] - gy[:,:-1]
quad = free[:-1,:-1] & free[:-1,1:] & free[1:,:-1] & free[1:,1:]
same = (context[:-1,:-1] == context[:-1,1:]) & (context[:-1,:-1] == context[1:,:-1]) & (context[:-1,:-1] == context[1:,1:])
result['curl'] = {name:dict(count=int(mask.sum()), rms_m=float(np.sqrt(np.mean(curl[mask]**2)))) for name,mask in [('same',quad & same),('cross',quad & ~same)]}
with np.load(cfg['witness']) as d:
    edges, drops = d['edges'], d['drops']
slack = z.ravel()[edges[:,0]] - z.ravel()[edges[:,1]] - drops
result['constraint_count'] = int(len(slack))
result['near_binding_count'] = int((slack < 1e-5).sum())
result['minimum_slack_m'] = float(slack.min())
result['seconds_arrays'] = time.perf_counter()-started
del base,z,metric,before,after,gx,gy,curl,context,quad,same,edges,drops,slack

discovery=ev/'earth_plains_discovery_20261031'
manifest=read(discovery/'manifest.json')
checks=[]
with zipfile.ZipFile(discovery/'earth_reference_raw.zip') as bundle:
    for row in manifest['examples']:
        names=[n for n in bundle.namelist() if row['id'] in n]
        if len(names)!=1:
            names=[n for n in bundle.namelist() if Path(row['url']).name in n]
        if len(names)!=1:
            checks.append(dict(id=row['id'],error='member mapping unresolved',names=names));continue
        with bundle.open(names[0]) as f:
            actual=hashlib.file_digest(f,'sha256').hexdigest()
        checks.append(dict(id=row['id'],url=row['url'],member=names[0],sha256=actual,
            matches=actual==row['sha256'],south=row['south'],west=row['west'],
            shape=row['shape'],candidate_subclasses=row['candidate_subclasses']))
result['discovery_members']=checks
result['seconds_total']=time.perf_counter()-started
(out/'saved_array_verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))
