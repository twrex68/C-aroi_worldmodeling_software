"""Quantify, do not waive, positive-branch boundary dependence.
REUSE CHECK: E7 Dinf weights and exact retained surface, existing G3 metric.
No new boundary rule or smaller pilot adopted; original mask remains intact.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_external_fraction_20261102';work=ev/'_w_hef_20261102';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import cearoi_erosion_v7 as E
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
@njit(cache=False)
def probabilities(order,r1,r2,w1,w2,analysis,edge):
 logp=np.full(len(r1),-np.inf);entry=analysis.copy()
 for p in order:
  if analysis[p]:logp[p]=0.;continue
  a,b=r1[p],r2[p];x=logp[a]+np.log(w1[p]) if a>=0 and w1[p]>0 else -np.inf;y=logp[b]+np.log(w2[p]) if b>=0 and w2[p]>0 else -np.inf
  if np.isfinite(x) or np.isfinite(y):
   m=max(x,y);logp[p]=m+np.log(np.exp(x-m)+np.exp(y-m))
 return logp
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 src=ev/'holistic_sparse_capture_20261102_r2';sr=read(src/'READBACK.json');assert hashlib.sha256((src/'diagnostic_surface.npz').read_bytes()).hexdigest()==sr['payload_sha256']
 with np.load(src/'diagnostic_surface.npz') as d:z=d['height_m']
 ar=read(ev/'holistic_alignment_20261102/READBACK.json')
 with np.load(Path(ar['source_directory'])/'seed.npz') as d:analysis=d['analysis']
 h,w=z.shape;anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape);g=G.sheet_geom('lp',frame=ar['frame']);m=g.geom_grid(np.arange(h),np.arange(w));seed=np.zeros(z.size,bool);seed[anchor]=True
 args=[np.ascontiguousarray(m[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')];rec=njit(cache=False)(E.dinf_receivers.py_func)(z.ravel(),seed,*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX)
 edge=np.zeros(z.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True;edge.ravel()[anchor]=False;lp=probabilities(np.argsort(z.ravel()).astype(np.int32),*rec[:4],analysis.ravel(),edge.ravel());active=edge.ravel()&np.isfinite(lp);ids=np.flatnonzero(active)
 rows=[]
 for p in ids[np.argsort(lp[ids])[-10:][::-1]]:
  y,x=divmod(int(p),w);rows.append(dict(yx=[y,x],log10_fraction_reaching_analysis=float(lp[p]/np.log(10)),fraction=float(np.exp(lp[p]))))
 report=dict(status='EXTERNAL_BRANCH_FRACTION_MEASURED_NO_GATE_WAIVER',surface_sha256=sr['payload_sha256'],outer_contacts=len(ids),maximum_fraction=float(np.exp(lp[ids].max())) if len(ids) else 0.,log10_fraction_percentiles=(np.percentile(lp[ids]/np.log(10),[0,50,90,100]).tolist() if len(ids) else []),largest_contacts=rows,layouts=0,terrain_attempts=0,limitations=['Unknown external discharge is not supplied by these probabilities.','Positive-branch context gate remains unchanged; no rounding-to-zero or silent scope change.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(report),flush=True)
