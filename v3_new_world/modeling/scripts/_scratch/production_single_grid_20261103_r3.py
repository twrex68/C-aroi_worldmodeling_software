"""Qualify physical-anchor registration and unforced receiving cross-sections.
REUSE CHECK: source25 extends source24 geometry; integrity14 extends13's
exact raw kernels. Existing native inventory and accepted r6 are read only.
No new terrain, source selection, installation, physical step or layout.
"""
from pathlib import Path
import os,json,hashlib,contextlib,subprocess,sys,ast
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_single_grid_20261103_r3';work=ev/'_w_psingle_20261103_r3'
out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import traceback
def record_exception(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=record_exception
import numpy as np
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
funcs=lambda m:{n.name:ast.dump(n) for n in ast.parse(Path(m.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 for patch in ():  # Installed versions retained; recover the original unreported failure.
  subprocess.run([sys.executable,'-B',str(Path('_s12_patchers')/patch)],check=True,stdout=log,stderr=log)
 # Diagnostic only: expose the rejected geometry measurement without
 # adopting it or changing the installed source25 gate. Preserve it before repair.
 import l3_source_support_v25 as rejected
 import cearoi_s12_sheet_geom_v3 as geometry
 _text=Path(rejected.__file__).read_text(encoding='utf-8')
 _node=next(n for n in ast.parse(_text).body if isinstance(n,ast.FunctionDef) and n.name=='plan_anchored_fine_frame')
 _fn=ast.get_source_segment(_text,_node).replace("if maximum>max_step_km*(1+1e-9):raise ValueError('Anchored grid exceeds physical spacing')","if maximum>max_step_km*(1+1e-9): pass  # diagnostic return only, never admission")
 _namespace=dict(rejected.__dict__);exec(compile(_fn,'rejected_geometry_measurement','exec'),_namespace)
 _ar=read(ev/'holistic_alignment_20261102/READBACK.json');_g=geometry.sheet_geom('lp');_og=geometry.sheet_geom('lp',frame=_ar['frame'])
 _anchor=tuple(map(float,_og.latlon(*_ar['anchor_yx'])))
 _nr=read(ev/'production_geography_review_20261103/READBACK.json')
 with np.load(ev/'production_geography_review_20261103/native_inventory.npz') as _d:
  _m=_d['first_shared_receiving_catchment']|_d['pilot_native_support'];_yy,_xx=np.nonzero(_m);_o=_d['origin_yx'];_box=[int(_yy.min()+_o[0]-2),int(_yy.max()+_o[0]+3),int(_xx.min()+_o[1]-2),int(_xx.max()+_o[1]+3)]
 _f,_q=_namespace['plan_anchored_fine_frame'](_g,_box,.025,64000000,_anchor)
 _q['status']='REJECTED_GEOMETRY_MEASUREMENT_NOT_ADOPTED';_q['overshoot_m']=_q['maximum_cardinal_step_m']-25.
 (out/'REJECTED_GEOMETRY.json').write_text(json.dumps(_q,indent=2))
 assert 0<_q['overshoot_m']<25.e-6, _q
 subprocess.run([sys.executable,'-B','_s12_patchers/make_source_support_v26.py'],check=True,stdout=log,stderr=log)
 import l3_source_support_v24 as P
 import l3_source_support_v26 as S
 import l3_drainage_integrity_v13 as IP
 import l3_drainage_integrity_v14 as I
 import cearoi_s12_sheet_geom_v3 as G
 for parent,child in ((P,S),(IP,I)):
  a,b=funcs(parent),funcs(child);assert all(b[k]==v for k,v in a.items())
 ledger=read(ev/'repair25_approved_cycle_20261101.json')
 assert ledger['production_receiving_plan']['exact_pilot_embedding_required'] is False
 accepted=ledger['profile_repair_review'];surface=root/accepted['surface'];assert sha(surface)==accepted['surface_sha256']
 ar=read(ev/'holistic_alignment_20261102/READBACK.json');g=G.sheet_geom('lp');oldg=G.sheet_geom('lp',frame=ar['frame'])
 anchor=tuple(map(float,oldg.latlon(*ar['anchor_yx'])))
 src=ev/'production_geography_review_20261103';nr=read(src/'READBACK.json');assert sha(src/'native_inventory.npz')==nr['inventory_sha256']
 with np.load(src/'native_inventory.npz') as d:
  origin=d['origin_yx'];pilot=d['pilot_native_support'];native_shape=d['height_m'].shape
  rows=[]
  for scope in nr['scopes']:
   if scope['id']=='raw_ocean_catchment':continue
   m=d[scope['id']]|pilot;yy,xx=np.nonzero(m)
   # Two native samples supply interpolation and kernel READ context only.
   # They are not an invented natural bank width or an editable terrain mask.
   box=[int(yy.min()+origin[0]-2),int(yy.max()+origin[0]+3),int(xx.min()+origin[1]-2),int(xx.max()+origin[1]+3)]
   frame,q=S.plan_anchored_fine_frame(g,box,.025,ledger['cell_cap'],anchor)
   fg=G.sheet_geom('lp',frame=frame);ny,nx=g.inverse(*fg.latlon(*frame['anchor_yx']))
   assert max(abs(float(ny)-float(g.inverse(*anchor)[0])),abs(float(nx)-float(g.inverse(*anchor)[1])))<1e-7
   a0,a1,b0,b1=box;sl=np.s_[a0-origin[0]:a1-origin[0],b0-origin[1]:b1-origin[1]]
   controls={k:{str(v.item()):int(n) for v,n in zip(*np.unique(d[k][sl],return_counts=True))} for k in ('protect','source_cls','district','instance','source_selected_water','source_design_fixed')}
   rows.append(dict(id=scope['id'],frame=frame,geometry=q,native_analysis_cells=int(d[scope['id']].sum()),native_read_controls=controls,
    editable_extent_approved=False,complete_banks_qualified=False,read_guard_native_cells=2))
 # Origin/footprint coverage at southern and equatorial latitudes, independent
 # of the actual LP case; all previous functions remain AST-exact.
 fixture_rows=[]
 for lat0 in (40.,-40.,.001):
  ng=G.sheet_geom('lp',frame=dict(H=20,W=30,lat_n=lat0,lon_w=80.,dlat_deg=.001,dlon_deg=.001))
  aa=tuple(map(float,ng.latlon(8.25,12.75)))
  f,q=S.plan_anchored_fine_frame(ng,[2,18,3,27],.025,1000000,aa);fixture_rows.append(q)
 refused=False
 try:S.plan_anchored_fine_frame(g,rows[0]['frame']['source_bounds_yxyx'],.025,10,anchor)
 except ValueError:refused=True
 assert refused
 # Split Dinf flow crosses an interior section without changing heights or
 # planting outlet seeds. Compare two storage partitions, then refuse a pit,
 # a missing crossing branch and a section without outside stencil support.
 yy,xx=np.indices((48,60));z=1000.-.3*yy-.7*xx;need=np.zeros(z.shape,bool);need[10:14,10:14]=True
 section=np.zeros(z.shape,bool);section[:,35]=True
 metric={k:np.full(z.shape,v) for k,v in (('gyy',.025),('gxx',.025),('gxy',0.),('gyx',0.))}
 r,a=I.audit_receiving_sections(z,need,section,metric,block_shape=(11,13))
 r2,a2=I.audit_receiving_sections(z,need,section,metric,block_shape=(19,17))
 assert r['numerical_pass'] and r==r2 and all(np.array_equal(a[k],a2[k]) for k in a)
 assert r['outgoing_links_by_kernel'][1]>0 and r['outgoing_links_by_kernel'][2]>0
 assert not r['physical_admission'] and r['forced_outlet_seeds']==0
 cut=section.copy();cut[20:30,35]=False
 missing,_=I.audit_receiving_sections(z,need,cut,metric);assert not missing['numerical_pass']
 pit=z.copy();pit[11,11]=-1000.;bad,_=I.audit_receiving_sections(pit,need,section,metric);assert not bad['numerical_pass']
 edge=np.zeros_like(section);edge[:,-1]=True
 outside,_=I.audit_receiving_sections(z,need,edge,metric);assert not outside['numerical_pass']
 # Independent straightforward per-start traversal of all three raw branches.
 rec=np.full((3,z.size),-1,np.int32);weight=np.zeros((2,z.size))
 for box,d8,di in IP.iter_raw_route_blocks(z,np.zeros_like(need),metric,(48,60)):
  rec[0]=d8.ravel();rec[1]=di[0].ravel();rec[2]=di[1].ravel();weight[:]=np.array([di[2].ravel(),di[3].ravel()])
 seen=set();cross=set();todo=list(map(int,np.flatnonzero(need)))
 while todo:
  p=todo.pop()
  if p in seen:continue
  seen.add(p)
  for k in range(3):
   if k and weight[k-1,p]<=0:continue
   q=int(rec[k,p]);assert q>=0
   if section.ravel()[p] and not section.ravel()[q]:cross.add((k,p,q))
   else:todo.append(q)
 assert seen==set(map(int,np.flatnonzero(a['dependencies'])))
 assert cross==set(map(tuple,a['crossing_kernel_source_receiver'].tolist()))
 np.savez_compressed(out/'fixture_transfer.npz',**a)
 assert sha(surface)==accepted['surface_sha256']
 report=dict(status='SINGLE_GRID_AND_SECTION_DIAGNOSTICS_PASS_NOT_TERRAIN',anchor_latlon=list(anchor),
  anchor_height_m=ar.get('anchor_height_m'),candidate_frames=rows,anchor_fixtures=fixture_rows,cell_cap_refusal=True,
  source_parent_functions_exact=len(funcs(P)),integrity_parent_functions_exact=len(funcs(IP)),section_fixture=r,
  independent_all_branch_traversal_exact=True,partition_invariant=True,missing_branch_refused=True,pit_refused=True,frame_edge_refused=True,
  accepted_surface_sha256=sha(surface),source_inventory_sha256=nr['inventory_sha256'],layouts=0,terrain_attempts=0,
  source_producer_sha256=sha(S.__file__),integrity_producer_sha256=sha(I.__file__),
  limitations=['Anchored frames are proposed read geometry, not editable-extent approval or complete natural banks.',
   'Section diagnostic is not production admission: outside continuation and reviewed bank/profile evidence remain required.',
   'No old pilot values resampled, no shaping, no new physical erosion.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(report),flush=True)
