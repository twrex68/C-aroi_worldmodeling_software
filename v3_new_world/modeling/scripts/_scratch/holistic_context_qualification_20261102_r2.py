"""Read-only holistic-domain qualification; no fine terrain or carving.
REUSE CHECK: S23 nested closure/frame geometry, transition_feature_binding
control census, existing E7 D-infinity and E4 raw routing. No new router or
boundary invention. Native routes are diagnostics, not authored fine courses.
"""
import os,json,hashlib,contextlib
from pathlib import Path
import numpy as np
from numba import njit
import l3_source_support_v23 as S
import cearoi_s12_sheet_geom_v3 as G
import cearoi_erosion_v7 as E
import cearoi_districts_loader_v2 as D
import l3_plains_stage_v79 as F

root=Path(os.environ['CEAROI_PROJECT'])
ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
rf=root/'v3_new_world/modeling/intermediates/rf1'
out=ev/'holistic_context_qualification_20261102_r2'
work=ev/'_w_holistic_context_qualification_20261102_r2'
out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json')
  assert ledger['holistic_proposal']['approved'] and ledger['layout_cap']==55
  source=ev/'tributary_inventory_20261031_v3';sr=read(source/'TRIBUTARY.json')
  assert sha(source/'native_support.npz')==sr['payload_sha256']
  with np.load(source/'native_support.npz') as d:parent={k:d[k] for k in d.files}
  g=G.sheet_geom('lp');native,closure=S.nested_source_support(parent,g,[3407,5406])
  assert closure['native_basin_cells']==97
  bounds=[3383,3415,5378,5416];frame=S.plan_fine_frame(g,bounds,.025,10_000_000)
  assert frame['H']*frame['W']==7_581_136
  z=native['height'];h,w=z.shape;oy,ox=map(int,native['origin_yx'])
  yy,xx=np.indices(z.shape);global_y=yy+oy;global_x=xx+ox
  inside=(global_y>=bounds[0])&(global_y<bounds[1])&(global_x>=bounds[2])&(global_x<bounds[3])
  analysis=native['basin'];metric=g.geom_grid(np.arange(h)+oy,np.arange(w)+ox)
  args=[metric[k].ravel() for k in ('gyy','gxy','gyx','gxx')]
  r1,r2,w1,w2,d1,d2=njit(cache=False)(E.dinf_receivers.py_func)(
    z.astype(float).ravel(),np.zeros(z.size,bool),*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX)
  receivers=np.column_stack((r1,r2));weights=np.column_stack((w1,w2))
  upstream=analysis.ravel().copy()
  # Strictly downhill receivers precede donors; propagate membership upstream.
  for p in np.argsort(z.ravel()):
   for q,weight in zip(receivers[p],weights[p]):
    if q>=0 and weight>0 and upstream[q]:upstream[p]=True
  # Reposition the same-size frame to contain the diagnosed native D-inf
  # upstream support with two native samples for interpolation. No cap rise.
  uy,ux=np.nonzero(upstream.reshape(z.shape));ux=ux+ox;uy=uy+oy
  width=bounds[3]-bounds[2]
  left=min(bounds[2],int(ux.min())-2)
  if int(ux.max())+3>left+width:raise ValueError('Complete context needs a larger frame')
  bounds=[bounds[0],bounds[1],left,left+width]
  frame=S.plan_fine_frame(g,bounds,.025,10_000_000)
  assert frame['H']*frame['W']<=7_581_136
  inside=(global_y>=bounds[0])&(global_y<bounds[1])&(global_x>=bounds[2])&(global_x<bounds[3])
  assert not np.any(upstream&~inside.ravel())
  known_edge=np.zeros(z.shape,bool);known_edge[[0,-1],:]=True;known_edge[:,[0,-1]]=True
  inflows=[]
  for p in np.flatnonzero(~inside.ravel()):
   for q,weight in zip(receivers[p],weights[p]):
    if q>=0 and weight>0 and inside.ravel()[q]:
     inflows.append(dict(donor_yx=[int(p//w+oy),int(p%w+ox)],receiver_yx=[int(q//w+oy),int(q%w+ox)],weight=float(weight),feeds_analysis=bool(upstream[q])))
  path=np.asarray(closure['unchanged_path_to_parent_cut_yx'],int)
  path_z=z[path[:,0]-oy,path[:,1]-ox]
  path_inside=(path[:,0]>=bounds[0])&(path[:,0]<bounds[1])&(path[:,1]>=bounds[2])&(path[:,1]<bounds[3])
  first_exit=int(np.flatnonzero(~path_inside)[0])
  sets={'analysis':np.column_stack((global_y[analysis],global_x[analysis])),
        'context_frame':np.column_stack((global_y[inside],global_x[inside])),
        'receiving_path':path,
        'dinf_upstream':np.column_stack((global_y.ravel()[upstream],global_x.ravel()[upstream]))}
  fields={'uplift':['source_cls','source_lake_id','source_selected_water','source_water_island','source_water_feature_id','source_water_body_code','protect','outlets','source_design_fixed','source_fixed_bank','source_bank_active','source_valley_active','source_inner_bank','pass_col','canyon_trunk','region_id','upl_type','upl_group','family','lone_target'],
    'partition':['cls','valley_id','corridor_id','lake_id'],
    'ranges':['range_id','range_mnt','lone_mnt','amb_mnt','owner']}
  files={'uplift':rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz',
    'partition':rf/'partition_20260924_v17d_lp/lp_partition.npz',
    'ranges':rf/'ranges_20260918_v3/lp_ranges.npz'}
  census={k:dict(native_points=len(p),fields={}) for k,p in sets.items()};hashes={}
  for label,source_path in files.items():
   hashes[str(source_path)]=sha(source_path)
   with np.load(source_path) as d:
    for key in fields[label]:
     a=d[key]
     for name,p in sets.items():
      vals=a[p[:,0],p[:,1]];v,c=np.unique(vals,return_counts=True)
      census[name]['fields'][label+'.'+key]={str(x.item()):int(n) for x,n in zip(v,c)}
     del a
  districts=D.load_districts('lp',purpose='terrain');dh,dw=districts['district'].shape
  for name,p in sets.items():
   by=np.minimum(p[:,0]//F.BLOCK,dh-1);bx=np.minimum(p[:,1]//F.BLOCK,dw-1)
   for key in ('district','instance'):
    v,c=np.unique(districts[key][by,bx],return_counts=True)
    census[name]['fields']['district.'+key]={str(x.item()):int(n) for x,n in zip(v,c)}
  report=dict(status='NATIVE_CONTEXT_AND_CONTROL_SCREEN_NOT_FINE_BOUNDARY_ADMISSION',frame=frame,closure=closure,
    raw_dinf=dict(upstream_cells=int(upstream.sum()),upstream_outside_context_cells=int(np.sum(upstream&~inside.ravel())),
      upstream_touches_acquired_boundary=bool(np.any(upstream&known_edge.ravel())),
      context_inflow_links=inflows,context_inflow_links_reaching_analysis=sum(p['feeds_analysis'] for p in inflows)),
    receiving=dict(path_yxz=np.column_stack((path,path_z)).tolist(),first_frame_exit_index=first_exit,
      first_frame_exit_yx=path[first_exit].tolist(),analysis_cut_height_m=float(path_z[0]),
      context_exit_height_m=float(path_z[first_exit]),parent_cut_height_m=float(path_z[-1]),
      downstream_context=sr['downstream_context'],selected_water_unchanged=True),
    census=census,district_records=districts['records'],source_hashes=hashes,
    parent_payload_sha256=sr['payload_sha256'],script_sha256=sha(__file__),layouts=0,terrain_attempts=0,
    limitations=['No new height or control field generated.',
      'Native D-infinity reachability screens only the current bed; new fine seed/conditioned routes and process influence must be checked separately.',
      'An empty source-ID census does not alone establish absence of authored drawings.',
      'Context edge values are numerical boundary data, not canon; any required external adaptation must be surfaced.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(dict(raw_dinf=report['raw_dinf'],census=census,receiving={k:v for k,v in report['receiving'].items() if k not in ('path_yxz','downstream_context')})),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
