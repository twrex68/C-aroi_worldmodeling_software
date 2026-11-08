"""Reuse F76's inherited gradient integrator on the approved transition only.
REUSE CHECK: distinct_projection metrics/readback; S21 whole-frame transfer.
This scalar precedes drainage fitting, not a terrain candidate or acceptance.
"""
import os,json,hashlib,contextlib
from pathlib import Path
import numpy as np
from scipy import ndimage
import l3_plains_stage_v76 as F
import cearoi_f5_metrics_v4 as M
import l3_source_support_v21 as S
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'transition_readback_20261102';work=ev/'_w_transition_readback_20261102';out.mkdir();work.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ctx=ev/'transition_context_20261102';cr=read(ctx/'READBACK.json');assert sha(ctx/'source_context.npz')==cr['payload_sha256']
  sup=ev/'transition_support_20261102';q=read(sup/'READBACK.json');assert sha(sup/'support.npz')==q['payload_sha256']
  with np.load(sup/'support.npz') as d:base=d['baseline_m'];valid=d['valid'];floor=d['minimum_m'];free=d['editable'];new=d['neighbor'];oldowner=d['old_context_owner'];core=d['core_owner']
  with np.load(ctx/'source_context.npz') as d:gx=d['east_difference_m'];gy=d['south_difference_m'];owner=d['context_owner'];texture=d['source_texture_m']
  # Recover the completed saved scalar; never repeat the solve after reporting failure.
  payload=ev/'transition_projection_20261102/projection.npz'
  with np.load(payload) as d:proposal=d['proposal']
  assert np.isfinite(proposal[valid]).all() and np.array_equal(proposal[~free],base[~free])
  assert np.array_equal(proposal[core>0],base[core>0])
  residual=np.zeros(base.shape);rhs=np.zeros(base.shape)
  ex=np.diff(proposal,axis=1)-gx;ey=np.diff(proposal,axis=0)-gy
  residual[:,:-1]-=ex;residual[:,1:]+=ex;residual[:-1]-=ey;residual[1:]+=ey
  tx=gx-np.diff(base,axis=1);ty=gy-np.diff(base,axis=0)
  rhs[:,:-1]-=tx;rhs[:,1:]+=tx;rhs[:-1]-=ty;rhs[1:]+=ty
  measured=float(np.linalg.norm(residual[free]));limit=max(1e-9,1e-10*float(np.linalg.norm(rhs[free])))
  assert measured<=limit,(measured,limit)
  fit=dict(status='INDEPENDENT_SAVED_SCALAR_NORMAL_EQUATION_CHECK',residual_l2=measured,residual_limit=limit,iterations=None,solve_repeated=False,failed_report='transition_projection_20261102_owner.result.json')
  samples={};comparisons=[];chosen=[]
  for ident in cr['per_reference_placements']:
   candidates=[p for p in cr['placements'] if p['reference_id']==ident]
   def score(p):
    y0,y1,x0,x1=p['bbox_yxyx'];m=owner[y0:y1,x0:x1]==p['unit_id'];n=int(np.sum(m&new[y0:y1,x0:x1]));o=int(np.sum(m&(oldowner[y0:y1,x0:x1]>0)))
    return (bool(n and o),n,o)
   p=max(candidates,key=score);chosen.append(p);y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];same=owner[sl]==p['unit_id'];seed=texture[sl];terrain=proposal[sl];rows=[]
   for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
    radius=int(hi/.025+.5);safe=same&(ndimage.minimum_filter(same.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)
    if not safe.any():rows.append(dict(band_km=[lo,hi],supported_cells=0,status='UNSUPPORTED'));continue
    key=f'{lo}-{hi}km';a=M.band_rms(seed,.025,[(lo,hi)],safe)[key];b=M.band_rms(terrain,.025,[(lo,hi)],safe)[key]
    rows.append(dict(band_km=[lo,hi],supported_cells=int(safe.sum()),source_std_m=a,terrain_std_ratio=b/a))
   samples[ident+'_source']=seed;samples[ident+'_terrain']=terrain;samples[ident+'_baseline']=base[sl];samples[ident+'_owner']=same;samples[ident+'_core']=same
   comparisons.append(dict(id=ident,unit_id=p['unit_id'],new_cells=int(np.sum(same&new[sl])),bands=rows))
  with (out/'comparison_samples.npz').open('xb') as f:np.savez_compressed(f,**samples);f.flush();os.fsync(f.fileno())
  g=G.sheet_geom('lp',frame=q['frame']);h,w=base.shape;metric=g.geom_grid(np.arange(h),np.arange(w));raw=S.raw_drainage_transfer(proposal,valid,metric)
  with np.load(sup/'guard.npz') as d:term=d['terminals']
  groups={}
  def stats(v):return dict(cells=int(v.size),rms_m=float(np.sqrt(np.mean(v*v))) if v.size else None,abs_p50_p95_p99_max_m=np.percentile(abs(v),[50,95,99,100]).tolist() if v.size else [])
  for axis,name in ((1,'east'),(0,'south')):
   left,right=(np.s_[:,:-1],np.s_[:,1:]) if axis==1 else (np.s_[:-1],np.s_[1:])
   edge=(new[left]&(oldowner[right]>0))|((oldowner[left]>0)&new[right]);groups[name]=dict(before=stats(np.diff(base,axis=axis)[edge]),after=stats(np.diff(proposal,axis=axis)[edge]))
  report=dict(status='TRANSITION_SCALAR_NOT_DRAINAGE_FITTED',fit=fit,payload_path=str(payload),payload_sha256=sha(payload),comparison_sha256=sha(out/'comparison_samples.npz'),context_sha256=cr['payload_sha256'],support_sha256=q['payload_sha256'],review_placements=chosen,comparisons=comparisons,shared_edge=groups,fixed_exact=True,accepted_cores_exact=True,below_floor_cells=int(np.sum(free&(proposal<floor))),raw_terminal_changes=int(np.sum(valid&(raw['terminals']!=term))),maximum_change_m=float(np.max(abs(proposal-base))),terrain_attempts=0,layouts=0,review_title='25-m transition placement | BEFORE drainage fit | accepted cores fixed',limitations=['Selected new/shared source contexts may lack support for broader bands; no fabricated broad-band result.','No final drainage, shared-divide, repetition or visual acceptance.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps({k:v for k,v in report.items() if k!='review_placements'}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
