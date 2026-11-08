"""Integrate refreshed qualified gradients on accepted support; diagnose.
REUSE CHECK: F79 inherited gradient join, existing metrics4 and prior same
six comparison windows. No drainage fitting, new source or terrain attempt.
"""
import os,json,hashlib,contextlib
from pathlib import Path
import numpy as np
from scipy import ndimage
import l3_plains_stage_v79 as F
import cearoi_f5_metrics_v4 as M
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'transition_policy_projection_20261102';work=ev/'_w_transition_policy_projection_20261102';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 ctx=ev/'transition_policy_context_20261102';cr=read(ctx/'READBACK.json');assert cr['null_full_arrays_bit_exact'] and cr['unsupported_cells']==0
 assert sha(ctx/'source_context.npz')==cr['payload_sha256']
 sup=ev/'transition_policy_support_20261102';q=read(sup/'READBACK.json');assert sha(sup/'support.npz')==q['support_sha256']
 with np.load(sup/'support.npz') as d:base=d['baseline_m'];valid=d['valid'];floor=d['minimum_m'];free=d['editable'];new=d['neighbor'];core=d['core_owner']
 with np.load(sup/'guard.npz') as d:terms=d['terminals']
 with np.load(ctx/'source_context.npz') as d:gx=d['east_difference_m'];gy=d['south_difference_m'];owner=d['context_owner'];texture=d['source_texture_m']
 proposal,fit=F.join_earth_gradients(base,valid,~free,gx,gy,np.ones_like(gx),np.ones_like(gy),maxiter=6000)
 assert np.array_equal(proposal[~free],base[~free]) and np.array_equal(proposal[core>0],base[core>0])
 payload=out/'projection.npz'
 with payload.open('xb') as f:np.savez_compressed(f,proposal=proposal);f.flush();os.fsync(f.fileno())
 with np.load(payload) as d:assert np.array_equal(d['proposal'],proposal)
 chosen=read(ev/'transition_readback_20261102/READBACK.json')['review_placements'];samples={};rows=[]
 for p in chosen:
  ident=p['reference_id'];uid=p['unit_id'];y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];same=owner[sl]==uid;bands=[]
  for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
   radius=int(hi/.025+.5);safe=same&(ndimage.minimum_filter(same.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)
   if not safe.any():bands.append(dict(band_km=[lo,hi],supported_cells=0,status='UNSUPPORTED'));continue
   key=f'{lo}-{hi}km';a=M.band_rms(texture[sl],.025,[(lo,hi)],safe)[key];b=M.band_rms(proposal[sl],.025,[(lo,hi)],safe)[key]
   bands.append(dict(band_km=[lo,hi],supported_cells=int(safe.sum()),source_std_m=a,terrain_std_ratio=b/a))
  for name,z in [('source',texture[sl]),('terrain',proposal[sl]),('baseline',base[sl]),('owner',same),('core',same)]:samples[ident+'_'+name]=z
  rows.append(dict(id=ident,unit_id=uid,new_cells=int(np.sum(same&new[sl])),bands=bands))
 with (out/'comparison_samples.npz').open('xb') as f:np.savez_compressed(f,**samples);f.flush();os.fsync(f.fileno())
 labels,n=ndimage.label(free,np.ones((3,3),bool));bounds=[]
 for k in range(1,n+1):
  m=labels==k;t=np.unique(terms[m]);assert len(t)==1
  edge=ndimage.binary_dilation(m,np.ones((3,3),bool))&~free&valid&(terms==t[0]);low=float(base[edge].min());ids=np.flatnonzero(m);node=int(ids[np.argmin(proposal.ravel()[ids])]);minimum=float(proposal.ravel()[node])
  bounds.append(dict(component=k,cells=int(m.sum()),terminal=int(t[0]),placed_min_m=minimum,low_yx=list(map(int,divmod(node,base.shape[1]))),lowest_fixed_exit_m=low,lowest_cell_required_raise_under_current_support_m=max(0.,low-minimum),note='Bound on current placed low only; does not prove loss of relative morphology or require flattening.'))
 report=dict(status='REFRESHED_GRADIENT_SCALAR_NOT_DRAINAGE_FITTED',fit=fit,payload_sha256=sha(payload),comparison_sha256=sha(out/'comparison_samples.npz'),context_sha256=cr['payload_sha256'],support_sha256=q['support_sha256'],review_placements=chosen,comparisons=rows,receiving_bounds=bounds,fixed_exact=True,accepted_cores_exact=True,below_floor_cells=int(np.sum(free&(proposal<floor))),maximum_change_m=float(np.max(abs(proposal-base))),terrain_attempts=0,layouts=0,review_title='25-m refreshed-source placement | BEFORE drainage fit | accepted cores fixed',transition_after_label='Refreshed placement BEFORE drainage fit',transition_notice='Receiving-height conflicts remain diagnosed; no fitted/drainage result is shown.',limitations=['New source gradient target is verified, not morphological acceptance.','Same comparison windows reused; inspect whole target and boundaries as well.','Natural join/receiving continuity and final no-copy remain separate gates.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(dict(comparisons=rows,receiving_bounds=bounds,fit=fit)),flush=True)
