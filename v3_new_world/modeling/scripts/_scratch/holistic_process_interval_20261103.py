"""Read-only one-step boundary interval audit; no erosion candidate generated.
REUSE CHECK: E7's actual conditional implicit incision (same summation order),
E4 diffusion support, and prior physical-context audit. No replacement engine.
For known upstream cells, enumerate every feasible active-receiver subset and
propagate endpoint bounds in engine floating arithmetic. Unknown external
contributions get the entire planetary vertical range, not an assumed flow.
Sediment admission additionally needs equal incision over the halo's entire
upstream closure and all its immediate receiver heights. Otherwise fail closed.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_process_interval_20261103';work=ev/'_w_hpint_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import cearoi_erosion_v7 as E
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
@njit(cache=False)
def closure(order,r1,r2,w1,w2,mask,down):
 a=mask.copy()
 if down:
  for c in order[::-1]:
   if a[c]:
    if r1[c]>=0 and w1[c]>0:a[r1[c]]=True
    if r2[c]>=0 and w2[c]>0:a[r2[c]]=True
 else:
  for c in order:
   if (r1[c]>=0 and w1[c]>0 and a[r1[c]]) or (r2[c]>=0 and w2[c]>0 and a[r2[c]]):a[c]=True
 return a
@njit(cache=False)
def intervals(order,z,r1,r2,w1,w2,d1,d2,acc,unknown,protect):
 lo=z.copy();hi=z.copy();ambiguous=0
 for c in order:
  if unknown[c]:lo[c]=-10512070.;hi[c]=z[c];continue
  if protect[c]:continue
  mn=np.inf;mx=-np.inf;zc=z[c]
  for bits in range(4):
   nlo=zc;nhi=zc;den=1.;valid=True
   for j in range(2):
    r=r1[c] if j==0 else r2[c];wt=w1[c] if j==0 else w2[c];d=d1[c] if j==0 else d2[c]
    active=(bits&(1<<j))!=0
    if r<0 or wt<=0:
     if active:valid=False
     continue
    if active:
     if lo[r]>=zc:valid=False;continue
     a=5e-7*.75*acc[c]**.5*20000.*wt/d
     nlo+=a*lo[r];nhi+=a*min(hi[r],np.nextafter(zc,-np.inf));den+=a
    elif hi[r]<zc:valid=False
   if valid:
    mn=min(mn,nlo/den);mx=max(mx,nhi/den)
  lo[c]=mn;hi[c]=mx
  if not np.isfinite(mn) or not np.isfinite(mx):raise ValueError('Empty feasible branch interval')
  if mn!=mx:ambiguous+=1
 return lo,hi,ambiguous
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');src=ev/ 'holistic_fine_grade_fit_20261103_r7/diagnostic_surface.npz'
  assert sha(src)==ledger['fine_connected_profile_review']['surface_sha256']
  with np.load(src) as d:z=d['height_m']
  with np.load(ev/'holistic_process_context_20261103/support.npz') as d:analysis=d['analysis'];halo=d['diffusion_halo']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');h,w=z.shape;g=G.sheet_geom('lp',frame=ar['frame']).geom_grid(np.arange(h),np.arange(w))
  args=[np.ascontiguousarray(g[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')];area=np.asarray(g['area_km2'],np.float64).ravel();anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape)
  edge=np.zeros(z.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True
  seed=np.zeros(z.shape,bool);seed.ravel()[anchor]=True
  myy,mxy,myx,mxx=[float(a.mean()) for a in args];fac=np.array([np.hypot(dy*myy+dx*myx,dy*mxy+dx*mxx)/np.hypot(myy,mxy) for dy,dx in zip(E.D8_DY,E.D8_DX)])
  fill=njit(cache=False)(E.fill_epsilon.py_func);route=njit(cache=False)(E.dinf_receivers.py_func)
  zf=fill(z,seed,1e-4,fac,False);zfedge=fill(z,edge,1e-4,fac,False)
  rec=route(zf,seed.ravel(),*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX)
  re=route(zfedge,edge.ravel(),*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX)
  order=np.argsort(zf,kind='stable').astype(np.int32);up=closure(order,*rec[:4],halo.ravel(),False)
  boundary=edge.ravel().copy();boundary[anchor]=False
  differs=np.zeros(z.size,bool)
  for a,b in zip(rec,re):differs|=a!=b
  unknown=closure(order,*rec[:4],boundary|differs,True)
  acc=np.zeros(z.size);njit(cache=False)(E.accumulate_area_dinf.py_func)(order,*rec[:4],area,acc)
  prot=edge.ravel().copy()
  lo,hi,amb=intervals(order,z.ravel(),*rec,acc,unknown,prot)
  needed=up.copy()
  for rr,ww in ((rec[0],rec[2]),(rec[1],rec[3])):
   q=rr[up&(rr>=0)&(ww>0)];needed[q]=True
  gap=hi-lo;bad=needed&(gap!=0)
  idx=np.flatnonzero(bad);worst=int(idx[np.argmax(gap[idx])]) if len(idx) else None
  report=dict(status='BOUNDARY_INTERVAL_DIAGNOSIS',surface_sha256=sha(src),analysis_cells=int(analysis.sum()),diffusion_halo_cells=int(halo.sum()),sediment_upstream_closure_cells=int(up.sum()),conditioning_max_analysis_m=float((zf.reshape(z.shape)-z)[analysis].max()),conditioning_max_halo_m=float((zf.reshape(z.shape)-z)[halo].max()),conditioning_policy_routing_differences=int(differs.sum()),unknown_in_upstream_closure=int(np.sum(unknown&up)),required_incision_cells=int(needed.sum()),noncollapsed_required_intervals=int(bad.sum()),maximum_required_interval_width_m=float(gap[needed].max()),worst_yx=list(divmod(worst,w)) if worst is not None else None,maximum_analysis_interval_width_m=float(gap[analysis.ravel()].max()),interval_domain=dict(lower_m=-10512070.,upper='current local height; incision cannot raise',source='CEAROI_V3_CONSTANTS radius; deliberately extreme endpoint uncertainty'),qualification_pass=bool(not bad.any() and not (unknown&up).any()),no_erode_call=True,terrain_attempts=0,layouts=0,limitations=['Only frozen first-step routing; must requalify every subsequent changed surface.','Frame boundary protects current heights but is not authored geography.','No claim that outside receiving profiles or regional terrain are acceptable.','Intervals enumerate conditional active sets in the existing incision arithmetic; sediment dependency closure includes receiver slopes and every upstream donor.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2)
  with (out/'support.npz').open('xb') as f:np.savez_compressed(f,halo=halo,sediment_upstream=up.reshape(z.shape),required_incision=needed.reshape(z.shape),unknown=unknown.reshape(z.shape),interval_width_m=gap.reshape(z.shape))
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
