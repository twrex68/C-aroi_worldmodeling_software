"""Read-only receiving support and fixed-endpoint feasibility, no terrain solve.
REUSE CHECK: S23 raw routes, E7 positive Dinf branches, integrity11 obligation
propagation, F94 forest bounds and source-section geometry; source/profile
audit lacked Dinf coverage and fixed accepted-pilot constraints. No new router.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'receiving_support_preflight_20261103';work=ev/'_w_rsp_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
from scipy import ndimage
import l3_source_support_v23 as S
import l3_drainage_integrity_v11 as I
import l3_plains_stage_v94 as F
import cearoi_erosion_v7 as E
import cearoi_route_v3 as R
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['production_receiving_plan']['status']=='AUTHOR_APPROVED';pr=ledger['profile_repair_review'];src=root/pr['surface'];assert sha(src)==pr['surface_sha256']
  with np.load(src) as d:z=d['height_m'];pilot=d['analysis'];protected=d['protected']
  with np.load(ev/'holistic_seed_20261102/source_context.npz') as d:owner=d['context_owner'];texture=d['source_texture_m']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');ctx=read(ev/'holistic_seed_20261102/CONTEXT.json');h,w=z.shape;g=G.sheet_geom('lp',frame=ar['frame']);metric=g.geom_grid(np.arange(h),np.arange(w));anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape)
  valid=np.ones(z.shape,bool);raw=S.raw_drainage_transfer(z,valid,metric);rr=raw['receivers'].ravel();p=np.arange(z.size);q=np.maximum(rr,0);dy=q//w-p//w;dx=q%w-p%w
  step=1000*np.hypot(dy*metric['gyy'].ravel()+dx*metric['gyx'].ravel(),dy*metric['gxy'].ravel()+dx*metric['gxx'].ravel());step[rr<0]=1
  seeds=np.zeros(z.size,bool);seeds[anchor]=True;args=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')];rec=njit(cache=False)(E.dinf_receivers.py_func)(z.ravel(),seeds,*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX)
  labels,bad,conflict=I._required_profile_terminals(np.argsort(z.ravel()).astype(np.int32),*rec[:4],rr,pilot.ravel(),np.full(z.size,anchor,np.int32));active=(labels>=0).reshape(z.shape);assert not bad.any() and conflict<0
  changed_context=active&~pilot;stencil=ndimage.binary_dilation(active,structure=np.ones((3,3)));units=np.unique(owner[changed_context]).astype(int);rows=[r for r in ctx['placements'] if r['unit_id'] in units]
  drop=z.ravel()-z.ravel()[q];flat=changed_context.ravel()&(rr>=0)&(drop>0)&(drop/step<=2e-6)
  guide=read(ev/'holistic_profile_scale_check_20261102/READBACK.json');grades={r['id']:r['mean_grade_m_per_km']/1000 for r in guide['references']};lookup=np.zeros(int(owner.max())+1)
  for r in ctx['placements']:lookup[r['unit_id']]=grades[r['reference_id']]
  req=np.zeros(z.size);req[flat]=lookup[owner.ravel()[flat]]*step[flat]
  # Only a diagnostic of saved-reference guidance feasibility. No mean-grade
  # target is adopted as morphology or applied to any saved surface.
  held=pilot|protected;held.ravel()[anchor]=True;free=~held
  order,ok=njit(cache=False)(R.kahn_order.py_func)(rr,valid.ravel());assert ok
  cap,room,worst,depth=F._earth_forest_bounds(z.ravel(),free.ravel(),rr,order,0.,req)
  known=read(ev/'receiving_production_audit_20261103/READBACK.json');sites=[('reach_start',known['stage_routing']['repaired']['start_yx']),('reach_middle',[2758,2295]),('reach_end',known['stage_routing']['repaired']['end_yx']),('largest_context_cut',known['context_max_cut']['yx'])];sections=[];arrays={}
  for name,(y,x) in sites:
   node=y*w+x;end=node;length=0.
   while length<500 and rr[end]>=0:length+=step[end];end=int(rr[end])
   ey,ex=divmod(end,w);mat=1000*np.array([[metric['gyy'][y,x],metric['gyx'][y,x]],[metric['gxy'][y,x],metric['gxx'][y,x]]]);t=mat@np.array([ey-y,ex-x]);norm=float(np.linalg.norm(t))
   if norm==0:sections.append(dict(id=name,yx=[y,x],censored=True,reason='No downstream tangent'));continue
   normal=np.array([-t[1],t[0]])/norm;offset=np.arange(-1000.,1000.1,25.);coords=np.array([y,x])[:,None]+np.linalg.solve(mat,normal)[:,None]*offset
   inside=(coords[0]>=0)&(coords[0]<h-1)&(coords[1]>=0)&(coords[1]<w-1);vals=ndimage.map_coordinates(z,coords,order=1,prefilter=False,mode='constant',cval=np.nan);tex=ndimage.map_coordinates(texture,coords,order=1,prefilter=False,mode='constant',cval=np.nan)
   arrays[name]=np.column_stack((offset,vals,tex,inside));sections.append(dict(id=name,yx=[y,x],height_m=float(z[y,x]),full_saved_section=bool(inside.all()),inside_samples=int(inside.sum()),start_latlon=list(map(float,g.latlon(y,x))),left_end_m=float(vals[0]) if inside[0] else None,right_end_m=float(vals[-1]) if inside[-1] else None,section_width_m=2000.,meaning='Coverage diagnostic; extraction width is not an imposed bank width.'))
  coarse=read(ev/'holistic_receiving_qualification_20261102/READBACK.json')['interpolation_stencil_controls']
  edge=np.zeros(z.shape,bool);edge[[0,-1],:]=True;edge[:,[0,-1]]=True;contacts=np.argwhere(active&edge)
  result=dict(status='RECEIVING_SUPPORT_PREFLIGHT_NO_TERRAIN',surface_sha256=sha(src),active_all_branch_cells=int(active.sum()),receiving_only_cells=int(changed_context.sum()),read_stencil_cells=int(stencil.sum()),boundary_contacts_yx=contacts.tolist(),source_unit_ids=units.tolist(),source_context_rows=rows,known_control_census=coarse,protected_context_cells=int(np.sum(protected&~pilot)),fixed_pilot_cells=int(pilot.sum()),flat_context_edges=int(flat.sum()),mean_source_grade_feasibility=dict(headroom_m=float(room),limiting_fixed_yx=list(map(int,divmod(int(worst),w))),maximum_free_depth=int(depth),passes=bool(room>0),interpretation='Diagnostic only, not adopted source-shaped channel profile'),sections=sections,layouts=0,terrain_attempts=0,limitations=['Source ownership and section coverage are not morphology acceptance.','Native control census retained; source hash/current-control identity must be checked before edits.','All branches must be covered; bank/interfluve support must follow landforms, not a numerical halo.','No height or editable mask was adopted.'])
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
  with (out/'sections.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
  print(json.dumps({k:v for k,v in result.items() if k not in ('source_context_rows','known_control_census')}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
