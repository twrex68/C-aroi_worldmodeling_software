"""Metadata-only production extent sizing; no new terrain or domain selection.
REUSE CHECK: retained whole-sheet raw context and complete tributary inventory,
source23 frame planner, geometry3. No new router, catchment solver or harness.
Coarse graph membership is evidence to plan semantic/fine-support qualification,
not an authored boundary, classified subclass or requirement to generate it all.
"""
from pathlib import Path
import contextlib, hashlib, json, math
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
import cearoi_metric_v1 as M
import l3_source_support_v23 as S

root=Path(__file__).resolve().parents[4]
ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_receiving_extent_plan_20261103'
work=ev/'_w_prep_20261103'
out.mkdir();work.mkdir()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()

with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  sources=[ev/'raw_drainage_context_20261031/CONTEXT.json',ev/'tributary_inventory_20261031_v3/TRIBUTARY.json',ev/'holistic_alignment_20261102/READBACK.json',ev/'receiving_admission_check_20261103/READBACK.json']
  context,parent,aligned,admission=map(read,sources)
  current=read(ev/'repair25_approved_cycle_20261101.json')
  assert current['production_receiving_plan']['extent_direction_author_reply']=='Plan complete production receiving extent (recommended)'
  for p,digest in context['source_hashes'].items():assert sha(Path(p))==digest
  assert sha(ev/'tributary_inventory_20261031_v3/native_support.npz')==parent['payload_sha256']
  accepted=root/current['profile_repair_review']['surface']
  assert sha(accepted)==current['profile_repair_review']['surface_sha256']
  g=G.sheet_geom('lp');rows=[]
  for name,box,area in [('parent_tributary',parent['native_basin_bbox'],parent['area_km2']),('ocean_terminal_raw_catchment',context['bbox_y0_y1_x0_x1'],context['raw_catchment_area_km2'])]:
   frame=S.plan_fine_frame(g,box,.025,4_000_000_000)
   cells=frame['H']*frame['W'];equivalent=area/.025**2
   rows.append(dict(id=name,coarse_evidence_area_km2=area,source_bbox=box,frame=frame,rectangular_cells=cells,area_equivalent_cells=equivalent,
    rectangular_float64_bytes=cells*8,area_equivalent_float64_bytes=math.ceil(equivalent)*8,
    lower_bound_10M_work_units=math.ceil(equivalent/10_000_000),
    limitations='Not an approved fine extent. Area-equivalent counts exclude banks, neighbors, overlap, masks, checkpoints and solver state. Work-unit count is arithmetic, not a qualified partition or reinterpretation of the current total cell cap.'))
  path=np.asarray(parent['downstream_context'],float);lat,lon=g.latlon(path[:,0],path[:,1]);lat=np.radians(lat);dl=np.radians(np.diff(lon));da=np.diff(lat)
  arc=2*np.arcsin(np.minimum(1,np.sqrt(np.sin(da/2)**2+np.cos(lat[:-1])*np.cos(lat[1:])*np.sin(dl/2)**2)))
  length=float(np.sum(arc)*M.KM_PER_DEG*180/np.pi)
  record=dict(status='PRODUCTION_EXTENT_PLANNING_ONLY_NO_NEW_TERRAIN',author_direction=current['production_receiving_plan']['extent_direction_author_reply'],
   accepted_surface_sha256=sha(accepted),evidence_hashes={str(p):sha(p) for p in sources},source_hashes=context['source_hashes'],
   current_frame_cells=aligned['frame']['H']*aligned['frame']['W'],nonterminal_edge_contacts=admission['actual_saved_context']['nonterminal_boundary_cells'],
   scope_scenarios=rows,parent_to_ocean_raw_route=dict(samples=len(path),length_km=length,start_yx=path[0,:2].astype(int).tolist(),end_yx=path[-1,:2].astype(int).tolist(),meaning='Reference direction/connectivity screen; neither a prescribed pixel course nor a mandatory carve.'),
   raw_full_catchment_controls=context['source_inventory'],off_district_cells_at_last_land_sample=parent['candidate_sizes'][-1]['off_district_cells'],
   current_caps=dict(frame_cells=current['cell_cap'],memory_bytes=current['memory_bytes'],cpu_count=current['cpu_count'],output_bytes=current['new_output_cap_bytes'],cumulative_output_bytes=current['cumulative_output_cap_bytes'],free_floor=current['min_free_bytes']),
   recommendation='Plan the connected receiving system and adjoining landforms before choosing computational partitions. Reuse accepted pilot and outlet. Do not automatically materialize the entire raw ocean catchment or treat coarse class12 as one accepted subclass.',
   required_before_extent_commit=['Map identified authored features and their relationships, including the 1169 protected native samples; distinguish numerical locks.','Resolve upstream inputs and downstream permitted terminal, profile, banks and confluences; choose complete semantic work units.','Qualify affected subclasses with distinct 6-12-example GIS banks, including any terminal coastal terrain.','Prove bounded memory/disk cross-unit receiving admission and global D8/all-positive-Dinf readback before declaring a tiled production capability.','Measure representative unit end-to-end runtime/state footprint before proposing complete execution caps.'],
   physical_steps=0,terrain_attempts=0,layouts=0)
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2)
  print(json.dumps(record),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
