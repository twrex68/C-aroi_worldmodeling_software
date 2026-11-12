"""Necessary observation support and optimistic physical-area envelopes.
REUSE CHECK: a1_binding_verify_20261112's envelope/shear bound and v129's
actual quarter-turn cell/gradient sampler. This adds a necessary outer cross
to the inherited 5x5 centre guard, without changing any admitted source mask.
It is a feasibility diagnostic, not a placement or a universal packing bound.
"""
from pathlib import Path
import argparse,hashlib,json,sys,traceback
import numpy as np
from scipy.ndimage import binary_erosion,binary_dilation
import cearoi_s12_sheet_geom_v3 as G
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
mp=B/'a1_selection_register_20261112/out/MANIFEST.json';cp=B/'sc12/out/REPORT.json';apath=B/'a1_selection_confirmation_20261112/out/APPROVAL.json';m,c,a=map(read,(mp,cp,apath))
assert m['approval_sha256']==c['approval_sha256']==sha(apath) and c['registration_sha256']==sha(mp)
srpath=B/'unit1_50m_support_20261111/out/READBACK.json';sr=read(srpath);g=G.sheet_geom('lp',frame=sr['frame']);h,w=sr['frame']['H'],sr['frame']['W'];lat,_=g.latlon(np.arange(h),np.zeros(h));dy,dx=g.nt.step_km(lat);dx=np.broadcast_to(dx,lat.shape)*1000;dy=float(np.max(np.asarray(dy)))*1000
delta=float(np.abs(np.diff(dx)).max())*(w+1);minstep=min(float(dx.min()),dy);maxstep=max(float(dx.max()),dy)
assert minstep>49 and maxstep<=50 and delta<1
# In nearest-centre source coordinates, phase is within [-.5,.5]. Each
# neighbour's source-axis displacement is >=minstep/25, footprint halfwidth
# >=minstep/50, with at most delta/25 shear. Even at the adverse phase its
# interpolation rectangle includes source index +/-3 along that axis and
# +/-1 on the other. The existing square guard additionally requires +/-2.
outer_reach=-.5+1.5*minstep/25-delta/25
inner_half=-.5+.5*minstep/25-delta/25
assert outer_reach>2 and inner_half>0
stencil=np.zeros((7,7),bool);stencil[1:6,1:6]=True;stencil[[0,6],2:5]=True;stencil[2:5,[0,6]]=True
rows=[]
def capacity(support,admitted):
    env=binary_dilation(support,np.ones((3,3),bool))&admitted
    padded=np.pad(env.astype(np.int8),1);edges=int(np.abs(np.diff(padded,axis=0)).sum()+np.abs(np.diff(padded,axis=1)).sum())
    upper=(int(env.sum())*625+edges*(25*delta+2*delta**2))/1e6
    phase=[int(support[y::2,x::2].sum())*.0025 for y in (0,1) for x in (0,1)]
    return dict(centre_km2=int(support.sum())/1600,envelope_km2=int(env.sum())/1600,boundary_edges=edges,optimistic_single_use_upper_km2=upper,nominal_phase_km2=phase),env
for reg,group in zip(m['groups'],c['groups'],strict=True):
    assert sha(R/reg['payload'])==reg['sha256'] and sha(R/group['payload'])==group['sha256']
    with np.load(R/reg['payload']) as f:eligible=f['eligible']
    with np.load(R/group['payload']) as f:context=f['observed_union']
    necessary=binary_erosion(eligible,stencil);in_context=necessary&context
    full,env=capacity(necessary,eligible);limited,context_env=capacity(in_context,eligible)
    p=O/f'group_{reg["group_index"]:02d}.npz';np.savez_compressed(p,necessary=necessary,envelope=env,context_necessary=in_context,context_envelope=context_env)
    row=dict(group=reg['group_index'],source_id=reg['source_id'],admitted_km2=reg['admitted_km2'],full_accepted_mask=full,existing_context_pool=limited,payload=str(p.relative_to(R)),sha256=sha(p));rows.append(row);print(json.dumps(row),flush=True)
result=dict(status='NECESSARY_SUPPORT_DIAGNOSTIC_NOT_ARRANGEMENT',approval_sha256=sha(apath),registration_sha256=sha(mp),census_sha256=sha(cp),control_sha256=sha(srpath),groups=rows,minimum_step_m=minstep,maximum_step_m=maxstep,row_shear_bound_m=delta,outer_stencil_reach_source_pixels=outer_reach,inner_half_support_source_pixels=inner_half,necessary_stencil=stencil.astype(int).tolist(),full_mask_upper_km2=sum(r['full_accepted_mask']['optimistic_single_use_upper_km2'] for r in rows),context_pool_upper_km2=sum(r['existing_context_pool']['optimistic_single_use_upper_km2'] for r in rows),nominal_best_full_mask_phase_km2=sum(max(r['full_accepted_mask']['nominal_phase_km2']) for r in rows),planning_area_km2=7774,layouts=0,terrain_attempts=0,limitations=['Bound applies to existing quarter-turn, unit-scale observed sampling and its 5x5 guard; no deformation gain is credited.','The outer cross is necessary, not sufficient exact sampling support; placement still needs the real integrator.','Overlapping registered frames are generously summed, so this cannot understate capacity through their overlap.','Nominal phases are diagnostics, not exhaustive translation/packing bounds.','No actual target coverage, geometric adaptation, morphology or arrangement approval is established.'])
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
