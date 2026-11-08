"""Read-only extent/feature evidence for the receiving-datum choice.
REUSE CHECK: saved native receiving path, S23 frame sizing, geometry3 and
existing authored-control census. No terrain, corridor width or new scope.
"""
import os,json,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_receiving_options_20261102';work=ev/'_w_hro';out.mkdir();work.mkdir()
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
import cearoi_metric_v1 as M
import l3_source_support_v23 as S
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  r=read(ev/'holistic_receiving_qualification_20261102/READBACK.json');seed=read(ev/'holistic_seed_20261102/READBACK.json')
  path=np.asarray(r['representative_native_path_yxz'],float);low=float(r['analysis_minimum_m'])
  found=np.flatnonzero(path[:,2]<low);assert len(found);j=int(found[0]);section=path[:j+1]
  g=G.sheet_geom('lp');la,lo=g.latlon(section[:,0],section[:,1]);lat=np.radians(la)
  dlat=np.diff(lat);dlon=np.radians(np.diff(lo));arc=2*np.arcsin(np.minimum(1,np.sqrt(np.sin(dlat/2)**2+np.cos(lat[:-1])*np.cos(lat[1:])*np.sin(dlon/2)**2)))
  distance=float(np.sum(arc)*(M.KM_PER_DEG*180/np.pi))
  b=seed['frame']['source_bounds_yxyx'];bounds=[min(b[0],int(section[:,0].min())),max(b[1],int(section[:,0].max())+1),min(b[2],int(section[:,1].min())),max(b[3],int(section[:,1].max())+1)]
  frame=S.plan_fine_frame(g,bounds,.025,1_000_000_000)
  # Geometry-only budget high enough to REPORT an unapproved extent; no array.
  points=section[:,:2].astype(int);controls={}
  rf=root/'v3_new_world/modeling/intermediates/rf1'
  with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as d:
   for key in ('source_cls','source_selected_water','source_water_feature_id','protect','source_design_fixed','source_fixed_bank','source_valley_active','pass_col','canyon_trunk','lone_target'):
    a=d[key];values=a[points[:,0],points[:,1]];v,c=np.unique(values,return_counts=True)
    controls[key]=dict(counts={str(x.item()):int(n) for x,n in zip(v,c)},nonzero_path_indices=np.flatnonzero(values!=0).tolist() if key!='source_cls' else [])
  with np.load(rf/'partition_20260924_v17d_lp/lp_partition.npz') as d:
   for key in ('valley_id','corridor_id','lake_id'):
    a=d[key];values=a[points[:,0],points[:,1]];v,c=np.unique(values,return_counts=True)
    controls[key]=dict(counts={str(x.item()):int(n) for x,n in zip(v,c)},nonzero_path_indices=np.flatnonzero(values!=0).tolist())
  report=dict(status='RECEIVING_OPTIONS_NOT_SCOPE_OR_DATUM_APPROVAL',seed_sha256=seed['seed_sha256'],
    required_height_gap_m=r['fixed_exit_height_lower_bound_m'],current_analysis_minimum_m=low,
    existing_receiving_path_first_lower=dict(native_yx=section[-1,:2].astype(int).tolist(),height_m=float(section[-1,2]),
      path_samples=len(section),distance_from_frame_continuation_km=distance),
    minimum_axis_aligned_25m_frame_for_existing_frame_plus_path=frame,
    frame_cell_count=frame['H']*frame['W'],existing_frame_cell_count=seed['frame']['H']*seed['frame']['W'],approved_cell_cap=10_000_000,
    path_controls=controls,terrain_attempts=0,layouts=0,
    alternatives=[
      'Whole connected-bed datum/profile alignment: preserve relative source relief and drain naturally into the approved receiving direction; a flat fill or artificial frame-shaped ramp is not acceptable. No such field has been generated.',
      'Continue incision downstream: open numerical receiving terrain with source/author control qualification; current rectilinear extent estimate excludes adequate lateral/upstream support and is not a qualified corridor or runtime estimate.'],
    limitations=['The existing native pixel path is a dependency measurement, not an authored fine river course or mandatory corridor.',
      'The first naturally lower sample is a lower-bound reach, not a designed gradient or full tributary context.',
      'A constant shift preserves relative heights mathematically but alone does not establish a natural external join.',
      'No new heights, terrain attempt, output allocation or cap change authorized by this metadata.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps({k:v for k,v in report.items() if k!='path_controls'}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
