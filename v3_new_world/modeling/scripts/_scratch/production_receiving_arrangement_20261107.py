"""Qualify observed-context branch substitution at actual production control.
REUSE CHECK: source_context_repair exact F106 field replay, F116 source masks,
existing F105 branch replacement/contact matching and source26 actual frame.
F117 separates unavailable observations from authored source footprints.
This prepares a connected proposal, not Earth-gap reconstruction or a scalar
terrain solve. All source observations/failed placements remain untouched.
"""
from pathlib import Path
import json,os,hashlib,contextlib,sys,traceback,time,runpy,ast
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
out=ev/'production_receiving_arrangement_20261107';work=ev/'_w_pra_20261107';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist());f.flush();os.fsync(f.fileno())
def pack(name,data):
 path=out/name
 with path.open('xb') as f:np.savez_compressed(f,**data);f.flush();os.fsync(f.fileno())
 with np.load(path) as f:assert all(np.array_equal(f[k],v,equal_nan=True) for k,v in data.items())
 return sha(path)
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 started=time.perf_counter();runpy.run_path(str(s/'_s12_patchers/make_plains_stage_v122.py'))
 import l3_plains_stage_v121 as old
 import l3_plains_stage_v122 as F
 import cearoi_s12_sheet_geom_v3 as G
 ledger=read(ev/'repair25_approved_cycle_20261101.json');plan=ledger['production_focused_plan_20261106'];assert plan['structural_method_decision']['status']=='AUTHOR_APPROVED_A' and not plan['earth_gap_resumption_allowed']
 source=ev/'source_context_repair_20261106';inputs=read(source/'INPUTS.json');composition=read(source/'COMPOSITION.json');banks=[]
 for entry in inputs['references']:
  for k in ('grid','binding','routing'):assert sha(entry[k])==entry[k+'_sha256']
  with np.load(entry['grid']) as f:z=f['height_m']
  with np.load(entry['binding']) as f:e=f['eligible']
  with np.load(entry['routing']) as f:labels=f['labels'];receivers=f['receivers'];routing=f['routing_height_m']
  banks.append(dict(id=entry['id'],height_m=z,eligible=e,labels=labels,receivers=receivers,routing_height_m=routing,step_m=25.))
 with np.load(source/'branch_graph.npz') as f:prior_graph={k:f[k] for k in f.files}
 a,qa=old.prepare_earth_branch_field(banks,prior_graph,composition,context_collar_cells=48,replacement_context=True)
 b,qb=F.prepare_earth_branch_field(banks,prior_graph,composition,context_collar_cells=48,replacement_context=True)
 with np.load(source/'source_field.npz') as f:assert qa==qb and all(np.array_equal(v,b[k],equal_nan=True) and np.array_equal(v,f[k],equal_nan=True) for k,v in a.items())
 funcs=lambda m:{n.name:ast.dump(n) for n in ast.parse(Path(m.__file__).read_text()).body if isinstance(n,ast.FunctionDef)}
 aa,bb=funcs(old),funcs(F);assert all(v==bb[k] for k,v in aa.items() if k not in ('compose_earth_branch_units','prepare_earth_branch_field'));del a,b
 save('DEFAULT.json',dict(old_context_arrays_and_receipts_exact=True,unchanged_functions=len(aa)-2,producer_sha256=sha(F.__file__)))
 water_path=ev/'source_water_inventory_20261106/water_overlap.npz';assert sha(water_path)==ledger['production_receiving_plan']['variety_repair']['water_surface_review']['mask_sha256']
 with np.load(water_path) as f:water={k:f[k] for k in f.files}
 contexts=read(ev/'production_source_observations_20261106/READBACK.json')['references'];inventory=[]
 for bank in banks:
  ident=bank['id'];bad=water.get(ident+'_mapped_water',np.zeros(bank['height_m'].shape,bool));safe=ndimage.binary_erosion(bank['eligible']&~bad,np.ones((3,3),bool));r=read(ev/'source_route_inventory_20261106'/(ident+'_READBACK.json'))
  # Whole observed landscape remains eligible even where a parent tree has
  # missing observations. Only selected replacement graph nodes must be dry.
  bank['nonterrain_surface_mask']=bad;bank['features']=r['features']['features'];counts=np.bincount(bank['labels'].ravel(),weights=(~safe).ravel(),minlength=int(bank['labels'].max())+1)
  viable=[x for x in bank['features'] if counts[x['label']]==0];assert viable
  bank['largest_observed_branch_km2']=max(x['area_km2'] for x in viable);bank['features']=viable
  inventory.append(dict(id=ident,original_approved_cells=int(bank['eligible'].sum()),known_observed_cells=int((bank['eligible']&~bad).sum()),all_inventory_features=len(r['features']['features']),fully_observed_graph_features=len(viable),largest_observed_branch_km2=bank['largest_observed_branch_km2']))
 banks.sort(key=lambda b:(-b['largest_observed_branch_km2'],b['id']))
 support=ev/'production_single_support_20261103';sr=read(support/'READBACK.json');assert sha(support/'read_support.npz')==sr['payload_sha256'];assert plan['fitting_support_review']['approved']
 ay,ax=sr['anchor_yx'];key='rolling_dendritic:LP-E024:observed_connected_production:3145_2312'
 save('INPUTS.json',dict(references=inputs['references'],bank_order=[b['id'] for b in banks],inventory=inventory,frame=sr['frame'],control_sha256=sr['payload_sha256'],support_sha256=plan['fitting_support_review']['surface_sha256'],water_sha256=sha(water_path),anchor_yx=[ay,ax],anchor_height_m=sr['retained_physical_anchor_height_m'],feature_key=key,terrain_attempts=0,physical_steps=0,scope='One representative connected proposal registered inside accepted production support; not a new pilot extent or full-frame launch.'))
 def observe(event):save('unit_%02d.json'%event['completed_units'],event);print('units',event['completed_units'],'evaluations',event['evaluated_layouts'],'seconds',time.perf_counter()-started,flush=True)
 history=read(ev/'production_connected_adaptation_20261106_r2/COMPOSITION.json')
 baseline_graph,baseline_comp=F.compose_earth_branch_units(banks,key,root_height_m=sr['retained_physical_anchor_height_m'],junction_metric='contact_profile',branch_replacement=True,context_collar_cells=48,observed_contexts=True)
 assert baseline_comp=={k:v for k,v in history.items() if k!='payload_sha256'}
 with np.load(ev/'production_connected_adaptation_20261106_r2/branch_graph.npz') as f:assert all(np.array_equal(f[k],v) for k,v in baseline_graph.items())
 save('COMPOSITION_DEFAULT.json',dict(saved_observed_composition_and_graph_exact=True))
 accepted_graph,accepted_comp=F.compose_earth_branch_units(banks,key,root_height_m=sr['retained_physical_anchor_height_m'],junction_metric='contact_profile',branch_replacement=True,context_collar_cells=48,observed_contexts=True,prior_compositions=[history])
 accepted_saved=read(ev/'production_connected_adaptation_20261106_r3/COMPOSITION.json')
 assert accepted_comp=={k:v for k,v in accepted_saved.items() if k!='payload_sha256'}
 with np.load(ev/'production_connected_adaptation_20261106_r3/branch_graph.npz') as f:assert all(np.array_equal(f[k],v) for k,v in accepted_graph.items())
 save('ACCEPTED_DEFAULT.json',dict(accepted_arrangement_bit_exact_with_flag_off=True))
 graph,comp=F.compose_earth_branch_units(banks,key,root_height_m=sr['retained_physical_anchor_height_m'],junction_metric='contact_profile',branch_replacement=True,context_collar_cells=48,observed_contexts=True,observer=observe,prior_compositions=[history],reserve_observed_receiving=True)
 receiving=comp['receiving_context'];course=np.array(receiving['coordinates_yx']);root_uid=receiving['unit_id'];upstream=graph['coordinates_yx'][graph['unit_ids']!=root_uid];upstream=upstream[np.any(upstream!=0,axis=1)]
 reserved={tuple(q+delta) for q in course for delta in np.array([(y,x) for y in (-1,0,1) for x in (-1,0,1)])}
 assert not reserved.intersection(map(tuple,upstream))
 save('RECEIVING_CHECK.json',dict(receiving_overlap_candidates_rejected=comp['receiving_overlap_candidates_rejected'],known_receiving_nodes=len(course),remaining_upstream_receiving_stencil_overlaps=0,original_earth_route_is_editable_guidance=True,physical_banks_and_continuation_unqualified=True))
 graph_sha=pack('branch_graph.npz',graph);save('COMPOSITION.json',dict(**comp,payload_sha256=graph_sha))
 field,fr=F.prepare_earth_branch_field(banks,graph,comp,context_collar_cells=48,replacement_context=True,observed_contexts=True)
 field_sha=pack('observed_guidance.npz',field);print('field',fr,flush=True)
 # Actual target coordinates, never the coarse locator/receiver graph as a
 # fixed boundary. This maps the proposed local network to its receiving
 # anchor, not the entire parent basin to the accepted pilot outlet.
 geom=G.sheet_geom('lp',frame=sr['frame']);h,w=sr['frame']['H'],sr['frame']['W'];lat,_=geom.latlon(np.arange(h),np.zeros(h));dy,dx=geom.nt.step_km(lat);dy=float(np.max(np.asarray(dy)))*1000;dx=np.broadcast_to(dx,lat.shape)*1000
 def target(points):
  y=ay+points[:,0]*25./dy;x=ax+points[:,1]*25./np.interp(y,np.arange(h),dx);return np.column_stack((y,x))
 mapped=target(graph['coordinates_yx']);assert np.array_equal(mapped[comp['terminal_index']],[ay,ax]);assert np.isfinite(mapped).all()
 origin=field['origin_yx'];fh,fw=field['valid'].shape;corners=target(origin+np.array([[0,0],[0,fw-1],[fh-1,0],[fh-1,fw-1]]));low=np.floor(corners.min(0)).astype(int)-2;high=np.ceil(corners.max(0)).astype(int)+3;assert (low>=2).all() and (high<np.array([h,w])-2).all()
 with np.load(plan['fitting_support_review']['surface']) as f:allowed=f['adaptation_allowed'];fixed=f['authored_fixed']
 roi=np.s_[low[0]:high[0],low[1]:high[1]];assert (allowed[roi]|fixed[roi]).all() and int(fixed[roi].sum())==1
 # The geometry proposal retains every original source edge except recorded
 # whole upstream replacements, with all resulting paths reaching this cut.
 ends=np.arange(len(mapped));recv=graph['receivers'];ends[recv>=0]=recv[recv>=0]
 for _ in range(len(mapped).bit_length()+1):ends=ends[ends]
 assert np.all(ends==comp['terminal_index'])
 check_rows=[]
 for unit in comp['units']:
  bank=banks[unit['bank_index']];mask=field['owner']==unit['unit_id'];sy,sx=field['source_y'][mask],field['source_x'][mask];observed=bank['eligible']&~bank['nonterrain_surface_mask'];safe=ndimage.binary_erosion(observed,np.ones((3,3),bool));assert safe[sy,sx].all()
  assert np.array_equal(field['seed'][mask],bank['height_m'][sy,sx]+unit['datum_shift_m'])
  old_pool=np.zeros(observed.shape,bool)
  for c in next(r for r in contexts if r['id']==bank['id'])['viable_context_pool']:
   a,b,c0,d=c['bbox_yxyx'];old_pool[a:b,c0:d]=True
  check_rows.append(dict(id=bank['id'],known_owned_cells=int(mask.sum()),known_context_cells_outside_old_pool=int((~old_pool[sy,sx]).sum()),source_geometry_and_height_differences_unchanged=True))
 target_sha=pack('target_registration.npz',dict(graph_yx=mapped,context_corners_yx=corners,target_bbox_yxyx=np.array([low[0],high[0],low[1],high[1]])))
 accepted=ledger['profile_repair_review'];assert sha(root/accepted['surface'])==accepted['surface_sha256']
 save('READBACK.json',dict(status='ACTUAL_TARGET_CONNECTED_PROPOSAL_REQUIRES_CONTEXT_AND_VISUAL_QUALIFICATION',graph_sha256=graph_sha,field_sha256=field_sha,target_registration_sha256=target_sha,field=fr,references=check_rows,source_replacements=len(comp['branch_replacement_history']),all_proposed_nodes_reach_local_receiving_cut=True,actual_control_and_accepted_pilot_unchanged=True,target_bbox_yxyx=[low[0],high[0],low[1],high[1]],elapsed_seconds=time.perf_counter()-started,terrain_attempts=0,layouts=0,limitations=['Raw source observations with datum jumps, not integrated terrain.','Source graph is a proposal, not authored hydrology or proof of physical drainage.','Missing source observations stay unavailable; source water elevations never shape dry land.','Context, natural joins, actual drainage, broad-bank detail and regional repetition remain gates.']))
