"""Independent saved actual-target proposal readback, without shaping.
REUSE CHECK: source_recomposition_attribution and production_observed_readback
identity/ownership checks; actual source26 geometry and existing source masks.
"""
from pathlib import Path
import json,os,hashlib,contextlib,sys,traceback
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
src=ev/'production_receiving_arrangement_20261107';out=ev/'production_receiving_arrangement_readback_20261107';work=ev/'_w_prar_20261107';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 r=read(src/'READBACK.json');comp=read(src/'COMPOSITION.json');inp=read(src/'INPUTS.json');prior=read(ev/'production_connected_adaptation_20261106_r2/COMPOSITION.json')
 for name,key in (('branch_graph.npz','graph_sha256'),('observed_guidance.npz','field_sha256'),('target_registration.npz','target_registration_sha256')):assert sha(src/name)==r[key]
 with np.load(src/'observed_guidance.npz') as f:d={k:f[k] for k in f.files}
 with np.load(src/'branch_graph.npz') as f:g={k:f[k] for k in f.files}
 with np.load(src/'target_registration.npz') as f:mapped=f['graph_yx'];box=f['target_bbox_yxyx']
 def identities(c):
  units={u['unit_id']:u for u in c['units']};roots=set();links=set()
  for u in c['units']:
   if u['parent_unit']<0:roots.add((u['reference_id'],u['source_label']))
   else:links.add((u['reference_id'],u['source_label'],units[u['parent_unit']]['reference_id'],u['parent_source_index'],u['quarter_turn']))
  return roots,links
 roots,links=identities(comp);old_roots,old_links=identities(prior);assert len(roots)==1 and len(links)==5 and roots.isdisjoint(old_roots) and links.isdisjoint(old_links)
 assert len(comp['units'])==len({u['reference_id'] for u in comp['units']})==6 and r['field']['context_complete']
 with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as f:water={k:f[k] for k in f.files}
 h,w=d['valid'].shape;yy,xx=np.indices((h,w));points=np.stack((yy+d['origin_yx'][0],xx+d['origin_yx'][1]),-1);rows=[];diff=np.zeros((4,h,w));domain=np.zeros((h,w),bool)
 for u in comp['units']:
  e=next(x for x in inp['references'] if x['id']==u['reference_id'])
  for key in ('grid','binding','routing'):assert sha(e[key])==e[key+'_sha256']
  with np.load(e['grid']) as f:z=f['height_m']
  with np.load(e['binding']) as f:eligible=f['eligible']
  known=eligible&~water.get(u['reference_id']+'_mapped_water',np.zeros(z.shape,bool));safe=ndimage.binary_erosion(known,np.ones((3,3),bool))
  rotation=np.array(u['rotation']);shift=np.array(u['shift_yx']);local=(points-shift)@rotation;own=d['owner']==u['unit_id'];sy,sx=local[own].T;assert np.array_equal(sy,d['source_y'][own]) and np.array_equal(sx,d['source_x'][own]) and safe[sy,sx].all()
  assert np.array_equal(d['seed'][own],z[sy,sx]+u['datum_shift_m']);indices=sy*z.shape[1]+sx;assert len(indices)==len(np.unique(indices))
  removed=np.concatenate([np.array(x['removed_source_indices'],int) for x in comp['branch_replacement_history'] if x['parent_unit']==u['unit_id']]+[np.array([],int)]);assert not np.isin(indices,removed).any()
  for k,delta in enumerate(((0,1),(0,-1),(1,0),(-1,0))):
   dy,dx=np.array(delta)@rotation;v=z[sy+dy,sx+dx]-z[sy,sx];diff[k][own]=v if k in (0,2) else -v
  selected=g['unit_ids']==u['unit_id'];native=(g['coordinates_yx'][selected]-shift)@rotation;assert safe[native[:,0],native[:,1]].all();assert np.array_equal(native[:,0]*z.shape[1]+native[:,1],g['source_indices'][selected])
  if u['unit_id']==comp['receiving_context']['unit_id']:native=np.vstack((native,np.array(comp['receiving_context']['source_yx'])))
  low=np.maximum(native.min(0)-48,0);high=np.minimum(native.max(0)+49,z.shape);domain|=(local[:,:,0]>=low[0]+1)&(local[:,:,0]<high[0]-1)&(local[:,:,1]>=low[1]+1)&(local[:,:,1]<high[1]-1)
  rows.append(dict(id=u['reference_id'],owned_cells=int(own.sum()),proposal_nodes=int(selected.sum()),removed_source_cells_reintroduced=0,unknown_source_cells_consumed=0))
 assert np.array_equal(d['valid'],domain) and np.array_equal(d['valid'],d['owner']>0);assert ndimage.label(d['valid'],np.ones((3,3),bool))[1]==1 and np.isnan(d['seed'][~d['valid']]).all()
 east=.5*(diff[0,:,:-1]+diff[1,:,1:]);south=.5*(diff[2,:-1]+diff[3,1:]);east[~(d['valid'][:,:-1]&d['valid'][:,1:])]=np.nan;south[~(d['valid'][:-1]&d['valid'][1:])]=np.nan
 assert np.array_equal(east,d['east_difference_m'],equal_nan=True) and np.array_equal(south,d['south_difference_m'],equal_nan=True)
 nodes=g['coordinates_yx']-d['origin_yx'];flat=nodes[:,0]*w+nodes[:,1];rec=g['receivers'];ends=np.arange(len(rec));ends[rec>=0]=rec[rec>=0]
 for _ in range(len(rec).bit_length()+1):ends=ends[ends]
 assert np.all(ends==comp['terminal_index']) and np.array_equal(d['owner'].ravel()[flat[g['unit_ids']>0]],g['unit_ids'][g['unit_ids']>0])
 assert np.array_equal(mapped[comp['terminal_index']],inp['anchor_yx']) and np.array_equal(box,r['target_bbox_yxyx'])
 receiving=comp['receiving_context'];course=np.array(receiving['coordinates_yx'],int);native=np.array(receiving['source_yx'],int);u=next(u for u in comp['units'] if u['unit_id']==receiving['unit_id']);e=next(e for e in inp['references'] if e['id']==u['reference_id'])
 with np.load(e['routing']) as f:source_receiver=f['receivers']
 with np.load(e['grid']) as f:source_z=f['height_m']
 with np.load(e['binding']) as f:source_eligible=f['eligible']
 safe=ndimage.binary_erosion(source_eligible&~water.get(u['reference_id']+'_mapped_water',np.zeros(source_z.shape,bool)),np.ones((3,3),bool))
 assert safe[native[:,0],native[:,1]].all()
 source_ids=native[:,0]*source_z.shape[1]+native[:,1]
 assert np.array_equal(source_receiver.ravel()[source_ids[:-1]],source_ids[1:])
 assert np.array_equal(native@np.array(u['rotation']).T+u['shift_yx'],course)
 local_course=course-d['origin_yx'];assert np.all(d['owner'][local_course[:,0],local_course[:,1]]==u['unit_id'])
 reserved={tuple(q+delta) for q in course for delta in np.array([(y,x) for y in (-1,0,1) for x in (-1,0,1)])}
 other=g['coordinates_yx'][(g['unit_ids']>0)&(g['unit_ids']!=u['unit_id'])];assert not reserved.intersection(map(tuple,other))
 # A single receiving continuation can now be appended without returning to
 # an upstream node. This proves topology only, not elevations or bank form.
 overlap=set(map(tuple,course[1:])).intersection(map(tuple,g['coordinates_yx']));assert not overlap
 receiving_result=dict(known_course_nodes=len(course),known_course_length_m=float(np.linalg.norm(np.diff(course,axis=0),axis=1).sum()*25),upstream_course_overlaps=0,known_course_owner_exact=True,source_route_steps_exact=True,source_course_not_authored_constraint=True,complete_physical_receiving_banks_qualified=False)
 ledger=read(ev/'repair25_approved_cycle_20261101.json');accepted=ledger['profile_repair_review'];assert sha(root/accepted['surface'])==accepted['surface_sha256']
 report=dict(status='CONNECTED_PROPOSAL_READBACK_PASS_NOT_TERRAIN',receiving=receiving_result,source_directory=str(src),source_readback_sha256=sha(src/'READBACK.json'),field_sha256=r['field_sha256'],graph_sha256=r['graph_sha256'],references=rows,known_context_cells=int(domain.sum()),proposal_links=int((rec>=0).sum()),connected_context_components=1,unsupported_context_cells=0,all_saved_guidance_differences_exact=True,root_and_all_five_attachment_assignments_differ_from_previous=True,physical_anchor_registration_exact=True,accepted_pilot_unchanged=True,terrain_attempts=0,layouts=0,limitations=['Source observations form a connected proposal, not a continuous fitted bed.','Root/attachment uniqueness is not final regional novelty or a source-copy acceptance score.','Natural joins, actual receiving banks, physical drainage, source-detail survival through fitting and full regional placement remain unqualified.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(report),flush=True)
