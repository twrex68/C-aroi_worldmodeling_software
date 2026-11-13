"""Read-only full-frame old/new root cost comparison, with no terrain edits.

REUSE CHECK: measure_real_control_cost owns raw routing; plains v139 supplies
the exact historical root loop, v140 reuses compiled route v3 destinations.
The same receivers, ports and retained heights enter both implementations.
"""
from pathlib import Path
import argparse,hashlib,json,time
import numpy as np
import l3_plains_stage_v140 as P

R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(exist_ok=False)
started=time.perf_counter();profile=B/'rss12/prepare_r1/out/PROFILE.json';p=read(profile)
support=R/p['inputs']['support']['path'];assert sha(support)==p['inputs']['support']['sha256']
controls=profile.with_name('CONTROLS.npz');assert sha(controls)==p['controls_sha256']
with np.load(support,allow_pickle=False) as d:z=d['baseline_m']
with np.load(controls,allow_pickle=False) as d:ports=d['outlets']
_,metric=P.district_latlon_geometry(p['metric_frame'],z.shape)
vectors=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
t=time.perf_counter()
receiver,_=P.E5.steepest_receivers(z.astype(float).ravel(),ports.ravel(),*vectors,*z.shape,False)
raw_seconds=time.perf_counter()-t
t=time.perf_counter()
old=np.full(z.size,-1,np.int64);old[ports.ravel()]=np.flatnonzero(ports)
for cell in np.argsort(z.ravel()):
    if receiver[cell]>=0:old[cell]=old[receiver[cell]]
old_seconds=time.perf_counter()-t
t=time.perf_counter();new=P.district_receiving_roots(receiver,ports.ravel());new_seconds=time.perf_counter()-t
assert np.array_equal(old,new) and np.all(new>=0) and ports.ravel()[new].all()
assert sha(support)==p['inputs']['support']['sha256'] and sha(controls)==p['controls_sha256']
report=dict(passed=True,cells=z.size,profile_sha256=sha(profile),controls_sha256=sha(controls),
    raw_receiver_seconds=raw_seconds,old_sort_python_root_seconds=old_seconds,
    compiled_root_seconds_including_jit=new_seconds,root_speed_ratio=old_seconds/new_seconds,
    all_roots_identical=True,all_cells_reach_witnessed_ports=True,roots_sha256=hashlib.sha256(new.tobytes()).hexdigest(),
    root_result_bytes=new.nbytes,source_unchanged=True,terrain_generated=False,full_carver_bound_established=False,
    worker_seconds=time.perf_counter()-started,
    code={rel:sha(R/rel) for rel in ('v3_new_world/modeling/scripts/_scratch/measure_receiving_roots_20261112.py','v3_new_world/modeling/scripts/l3_plains_stage_v139.py','v3_new_world/modeling/scripts/l3_plains_stage_v140.py','v3_new_world/modeling/scripts/cearoi_route_v3.py')})
(a.out/'COST.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,indent=2))
