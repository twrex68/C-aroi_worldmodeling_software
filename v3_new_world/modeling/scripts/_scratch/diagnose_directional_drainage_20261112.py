"""Read-only attribution of visible grid alignment from retained stages.
REUSE CHECK: independent eight-neighbor oracle in verify_connectivity_20261112.
No generation, rerouting for publication, new acceptance threshold or image.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
def saved(folder):
    entry=read(folder/'journal/commit-000001.json');p=folder/'journal'/entry['blob']['path']
    assert sha(p)==entry['blob']['sha256']
    with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files},entry['blob']['sha256']
old,oldhash=saved(B/'dcp12/candidate_r3/out');new,newhash=saved(B/'dcr12/candidate_r6/out')
np.testing.assert_array_equal(old['baseline_m'],new['baseline_m'])
np.testing.assert_array_equal(old['measurement_mask'],new['measurement_mask'])
mask=new['measurement_mask'];outlets=new['outlets'];fixed=new['authored_fixed']|new['context_fixed']
def routing(z):
    ny,nx=z.shape;yy,xx=np.indices(z.shape);best=np.zeros(z.shape);rec=np.full(z.shape,-1,np.int64)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if not (dy or dx):continue
            sy=slice(max(0,-dy),min(ny,ny-dy));sx=slice(max(0,-dx),min(nx,nx-dx))
            ty=slice(max(0,dy),min(ny,ny+dy));tx=slice(max(0,dx),min(nx,nx+dx))
            drop=(z[sy,sx].astype(float)-z[ty,tx])/(50*np.hypot(dy,dx));take=drop>best[sy,sx]
            rec[sy,sx]=np.where(take,yy[ty,tx]*nx+xx[ty,tx],rec[sy,sx]);best[sy,sx]=np.maximum(best[sy,sx],drop)
    rec[outlets]=-1
    return rec.ravel()
base_r=routing(new['baseline_m']);reports={}
for name,z in [('baseline',new['baseline_m'])]+[(p+'_'+k,a[k+'_m']) for p,a in [('old',old),('new',new)] for k in ('initial','carved','height')]:
    rec=routing(z);ids=np.arange(z.size);linked=rec>=0
    dy=np.zeros(z.size,int);dx=dy.copy();dy[linked]=rec[linked]//z.shape[1]-ids[linked]//z.shape[1];dx[linked]=rec[linked]%z.shape[1]-ids[linked]%z.shape[1]
    acc=np.ones(z.size);run_m=np.zeros(z.size)
    for cell in np.argsort(-z.ravel()):
        if rec[cell]>=0:acc[rec[cell]]+=acc[cell]
    for cell in np.argsort(z.ravel()):
        if rec[cell]>=0:
            dest=rec[cell];same=(dx[cell]==dx[dest] and dy[cell]==dy[dest])
            run_m[cell]=50*np.hypot(dx[cell],dy[cell])+(run_m[dest] if same else 0.)
    selections={'interior_edges':mask.ravel()&linked,'interior_channels':mask.ravel()&linked&(acc*.0025>=.1)}
    phases={}
    for part,sel in selections.items():
        phases[part]=dict(count=int(sel.sum()),east_west_fraction=float(np.mean(dy[sel]==0)),
            cardinal_fraction=float(np.mean((dy[sel]==0)|(dx[sel]==0))),
            exact_baseline_direction_fraction=float(np.mean(rec[sel]==base_r[sel])),
            straight_remaining_length_m_p50_p90_max=[float(v) for v in np.quantile(run_m[sel],[.5,.9,1])])
    reports[name]=dict(raw_pits=int(np.sum((rec<0)&~outlets.ravel())),parts=phases)
report=dict(schema='retained-stage-directional-diagnostic-v1',old_blob_sha256=oldhash,new_blob_sha256=newhash,
    stages=reports,terrain_attempts=0,layouts=0,channel_threshold_km2=.1,threshold_role='Same display threshold as approved review; not a realism acceptance cutoff',
    limitations=['Single manufactured fixed basin and seed; not a general attribution study.',
    'Raw routing in pitted stages stops at those pits; contributing areas are not comparable complete hydrology.',
    'Exact baseline direction agreement and straight runs describe grid alignment, not a universal Earth terrain metric.'],
    scientific_acceptance=False)
(O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
