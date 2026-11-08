"""Read-only partition of transition source/placement/constraint loss.
REUSE CHECK: F77 saved QP state, inspector27 matched support/bands, F76
source-guided forest; no new terrain, layout, solver or acceptance threshold.
"""
import os,json,contextlib
from pathlib import Path
import numpy as np
from scipy import ndimage
import cearoi_f5_metrics_v4 as M
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'transition_detail_diagnosis_20261102';work=ev/'_w_transition_detail_diagnosis_20261102';out.mkdir();work.mkdir()
gen=root/'v3_new_world/modeling/intermediates/rf1/lp_rolling_gis_25m_20261102_transition1'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 cfg=read(ev/'transition_profile_20261102/profile.json')
 with np.load(cfg['source']) as d:base=d['baseline_m'];core=d['core_owner'];valid=d['valid']
 with np.load(cfg['guard']) as d:free=d['allowed'];oldrecv=d['receivers'];terms=d['terminals']
 with np.load(cfg['assembly']) as d:owner=d['context_owner'];texture=d['source_texture_m']
 with np.load(ev/'transition_projection_20261102/projection.npz') as d:pre=d['proposal']
 with np.load(gen/'terrain_25m.npz') as d:post=d['height_m']
 with np.load(cfg['witness']) as d:edges=d['edges'];drops=d['drops'];recv=d['receivers']
 with np.load(gen/'solver_state_0001.npz') as d:mult=d['multipliers']
 active=(free.ravel()[edges[:,0]]|free.ravel()[edges[:,1]])
 force=np.zeros(base.size);force[edges[active,0]]=mult
 slack=post.ravel()[edges[:,0]]-post.ravel()[edges[:,1]]-drops
 binding=np.zeros(base.size,bool);binding[edges[slack<1e-7,0]]=True
 uphill=np.zeros(base.size);uphill[edges[:,0]]=np.maximum(0,pre.ravel()[edges[:,1]]-pre.ravel()[edges[:,0]])
 force=force.reshape(base.shape);binding=binding.reshape(base.shape);uphill=uphill.reshape(base.shape)
 rows=[];selected=read(cfg['placement_readback'])['review_placements']
 for p in selected:
  ident=p['reference_id'];uid=p['unit_id'];y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];same=owner[sl]==uid
  bands=[]
  for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
   radius=int(hi/.025+.5);safe=same&(ndimage.minimum_filter(same.astype('uint8'),size=2*radius+1,mode='constant',cval=0)>0)
   if not safe.any():continue
   key=f'{lo}-{hi}km';vals={name:M.band_rms(z[sl],.025,[(lo,hi)],safe)[key] for name,z in [('source',texture),('placed',pre),('fitted',post)]}
   bands.append(dict(band_km=[lo,hi],cells=int(safe.sum()),std_m=vals,placed_ratio=vals['placed']/vals['source'],fitted_ratio=vals['fitted']/vals['source'],fit_ratio=vals['fitted']/vals['placed']))
  m=same&free[sl];delta=(post-pre)[sl]
  rows.append(dict(id=ident,unit=uid,mutable_cells=int(m.sum()),bands=bands,binding_cells=int(np.sum(m&binding[sl])),force_sum=float(force[sl][m].sum()),uphill_edges=int(np.sum(m&(uphill[sl]>0))),uphill_max_m=float(uphill[sl][m].max()) if m.any() else 0,fit_delta_rms_m=float(np.sqrt(np.mean(delta[m]**2))) if m.any() else 0))
 # Quantify synthetic single-port restriction: baseline itself uses many exits.
 labels,n=ndimage.label(free,np.ones((3,3),bool));components=[]
 for lab in range(1,n+1):
  ids=np.flatnonzero((labels==lab).ravel());r=oldrecv.ravel()[ids];ports=(r>=0)&~free.ravel()[np.maximum(r,0)]
  current=recv.ravel()[ids];newports=(current>=0)&~free.ravel()[np.maximum(current,0)]
  components.append(dict(component=lab,cells=len(ids),baseline_exit_edges=int(ports.sum()),constrained_exit_edges=int(newports.sum()),binding_cells=int(binding.ravel()[ids].sum()),uphill_edges=int(np.sum(uphill.ravel()[ids]>0)),uphill_max_m=float(uphill.ravel()[ids].max())))
 result=dict(status='READ_ONLY_LOSS_PARTITION',comparisons=rows,components=components,layouts=0,terrain_attempts=0)
 with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(result),flush=True)
