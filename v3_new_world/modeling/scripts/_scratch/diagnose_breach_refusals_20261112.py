"""Replay the same first breach pass with counters only, no new candidate."""
import argparse,hashlib,inspect,json
from pathlib import Path
import numpy as np
from numba import njit
import l3_drainage_integrity_v14 as I
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
C=B/'dcr12/candidate_r1/out';j=read(C/'journal/commit-000001.json');blob=C/'journal'/j['blob']['path']
assert hashlib.sha256(blob.read_bytes()).hexdigest()==j['blob']['sha256']
with np.load(blob,allow_pickle=False) as f:z=f['carved_m'].astype(float);keep=f['authored_fixed']|f['context_fixed'];outlet=f['outlets']
cfg=j['state']['profile']['connectivity'];src=inspect.getsource(I.hybrid_flood.py_func).replace('@njit(cache=False)\n','')
src=src.replace('N = H * W','N = H * W\n    causes = np.zeros(4, np.int64)',1)
src=src.replace('n_abandon += 1','n_abandon += 1\n                    if cur >= 0 and (locked[cur] or outlet[cur]):\n                        causes[0 if z[cur] > z[nb] else 1] += 1\n                    elif cut_len > max_breach_m:\n                        causes[2] += 1\n                    else:\n                        causes[3] += 1')
src=src.replace('return n_trace, n_fill, n_cut, n_abandon, n_long','return n_trace, n_fill, n_cut, n_abandon, n_long, causes')
env=I.__dict__.copy();exec(compile(src,'<diagnostic-counter-only>','exec'),env);probe=njit(cache=False)(env['hybrid_flood'])
origin=z.copy();floor=origin-cfg['max_cut_m'];floor[keep]=origin[keep]
stats=probe(z.ravel(),origin.ravel(),outlet.ravel().astype(np.uint8),keep.ravel().astype(np.uint8),floor.ravel(),*z.shape,
    np.array([1.,0,0,1,.05,.05,0,0,0,0,0]),cfg['minimum_grade'],cfg['max_cut_m'],0.,cfg['max_breach_m'],np.empty(z.size,np.int32),np.empty(z.size,float),None,True)
expected=j['state']['generation']['connectivity_repair']['passes'][0]
assert list(stats[:5])==[expected[k] for k in ('traces','raised_entries','cut_visits','abandoned_traces','overlong_traces')]
report=dict(stats=list(map(int,stats[:5])),refusal_counts=dict(zip(('locked_endpoint_above_entry','locked_grade_headroom','breach_length','cut_floor_or_other'),map(int,stats[5]))),
    terrain_attempts=0,method='Counter-only replay of the same saved candidate first pass; no parameter change or output terrain')
(O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
