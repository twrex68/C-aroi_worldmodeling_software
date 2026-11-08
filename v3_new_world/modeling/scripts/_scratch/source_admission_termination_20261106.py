"""Regression check for invalid source-stencil termination and source support.
Existing source masks are authoritative; all unknown water cells remain
unknown, not interpolated source terrain. No field is generated for adoption.
"""
from pathlib import Path
import os,json,hashlib,contextlib,time,ast
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_admission_termination_20261106';work=ev/'_w_sat_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from scipy import ndimage
 import l3_plains_stage_v107 as old
 import l3_plains_stage_v108 as new
 h=w=12;yy,xx=np.indices((h,w));z=(30-yy+.01*xx).astype(float);labels=np.zeros((h,w),np.int32);labels[5,5]=1;labels[6,5]=1;recv=np.full((h,w),-1,np.int64);recv[5,5]=6*w+5;recv[6,5]=7*w+5
 features=[dict(label=1,cells=2,area_km2=.00125,outlet_yx=[6,5],receiver_yx=[7,5])]
 bad=np.zeros((h,w),bool);bad[4,5]=True
 # First selected branch contains an intact node whose derivative stencil
 # intersects water. It must reject immediately, not retry the same stem.
 banks=[dict(id='fixture_'+str(k),height_m=z,eligible=np.ones((h,w),bool),nonterrain_surface_mask=bad,labels=labels,receivers=recv,features=features,step_m=25.) for k in range(6)]
 started=time.monotonic()
 try:new.compose_earth_branch_units(banks,'water_stencil_termination')
 except ValueError as e:assert str(e).startswith('No complete nonoverlapping branch graft');refusal=str(e)
 else:raise AssertionError('Invalid derivative support admitted')
 assert time.monotonic()-started<2
 a=Path(old.__file__).read_text(encoding='utf-8');b=Path(new.__file__).read_text(encoding='utf-8');assert a.replace('if not terrain[all_points[:,0],all_points[:,1]].all():continue','if not terrain[all_points[:,0],all_points[:,1]].all():break')==b
 src=ev/'source_context_repair_20261106';inputs=read(src/'INPUTS.json');comp=read(src/'COMPOSITION.json');banks=[]
 for e in inputs['references']:
  with np.load(e['grid']) as f:zz=f['height_m']
  with np.load(e['binding']) as f:eligible=f['eligible']
  with np.load(e['routing']) as f:receivers=f['receivers'];ll=f['labels'];routing=f['routing_height_m']
  banks.append(dict(id=e['id'],height_m=zz,eligible=eligible,receivers=receivers,labels=ll,routing_height_m=routing,step_m=25.))
 with np.load(src/'branch_graph.npz') as f:graph={k:f[k] for k in f.files}
 aa,ar=old.prepare_earth_branch_field(banks,graph,comp,context_collar_cells=48,replacement_context=True);bb,br=new.prepare_earth_branch_field(banks,graph,comp,context_collar_cells=48,replacement_context=True);assert ar==br and all(np.array_equal(aa[k],bb[k],equal_nan=True) for k in aa)
 rows=[];routes=read(ev/'source_route_inventory_20261106/READBACK.json')
 with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as wm:
  for r in routes['references']:
   ident=r['id'];key=ident+'_mapped_water'
   if key not in wm.files:continue
   report=read(r['report']);context=report['whole_contexts'][0];y0,y1,x0,x1=context['bbox_yxyx'];water=wm[key][y0:y1,x0:x1];land=~water
   obs_e=land[:,:-1]&land[:,1:];obs_s=land[:-1,:]&land[1:,:];incident=np.zeros(land.shape,np.int8);incident[:,:-1]+=obs_e;incident[:,1:]+=obs_e;incident[:-1]+=obs_s;incident[1:]+=obs_s
   ll,n=ndimage.label(land,ndimage.generate_binary_structure(2,1));areas=np.bincount(ll.ravel());areas[0]=0
   rows.append(dict(id=ident,prior_context_bbox=context['bbox_yxyx'],context_cells=int(land.size),water_cells=int(water.sum()),dry_observed_cells=int(land.sum()),four_connected_dry_components=int(n),largest_dry_component_cells=int(areas.max()),known_dry_gradient_edges=int(obs_e.sum()+obs_s.sum()),cells_with_no_observed_gradient_edge=int(np.sum(incident==0)),observed_gradient_only_solver_underdetermined=bool(np.any(incident==0)),no_water_elevations_consumed=True))
 result=dict(status='ADMISSION_REJECTION_TERMINATES; MISSING_SOURCE_OBSERVATIONS_DIAGNOSED',rejection=refusal,default_arrays_receipts_exact=True,only_rejection_control_flow_changed=True,producer_sha256=sha(new.__file__),contexts=rows,physical_steps=0,terrain_attempts=0,layouts=0,limitations=['Removing invalid source observations must not erase physical terrain domain.','Zero observed edges leave unknown heights; setting their slopes to zero would be invented flatness.','Original conditioned routes across reservoirs are not surveyed valley beds and cannot be promoted to required new channels.','No missing-terrain reconstruction, new source selection or candidate terrain produced.'])
 with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(result),flush=True)
