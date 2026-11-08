"""Read-only attribution of saved receiving-context defects; no new terrain.
REUSE CHECK: raw_drainage_transfer (S23), geometry3, and exact helper ASTs
from holistic_profile_integrity_readback_20261103 supply existing checks.
The prior checker omits receiving reach coordinates/stage attribution; this
throwaway diagnosis extends its evidence without a second production method.
"""
import os,json,hashlib,ast,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'receiving_production_audit_20261103';work=ev/'_w_rpa_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import l3_source_support_v23 as S
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
helper=Path('_scratch/holistic_profile_integrity_readback_20261103.py')
tree=ast.parse(helper.read_text());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('lengths','receiving_paths')]
assert len(nodes)==2
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(helper),'exec'))
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');accepted=ledger['profile_repair_review'];payload=root/accepted['surface'];assert sha(payload)==accepted['surface_sha256']
  with np.load(payload) as d:final=d['height_m'];analysis=d['analysis'];held=d['protected']
  inputs={'prepared':ev/'holistic_fine_grade_fit_20261103_r7/diagnostic_surface.npz','physical':root/'v3_new_world/modeling/intermediates/rf1/hp25_20261103_r2/step_001.npz','repaired':payload}
  fields={};hashes={}
  for label,path in inputs.items():
   hashes[label]=sha(path)
   with np.load(path) as d:fields[label]=d['height_m']
  assert hashes['prepared']==ledger['fine_connected_profile_review']['surface_sha256'] and hashes['physical']==ledger['physical_first_step_review']['surface_sha256']
  with np.load(ev/'holistic_seed_20261102/support.npz') as d:valid=d['valid'];floor=d['minimum_m']
  with np.load(ev/'holistic_seed_20261102/source_context.npz') as d:owner=d['context_owner']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');h,w=final.shape;geom=G.sheet_geom('lp',frame=ar['frame']).geom_grid(np.arange(h),np.arange(w));area=geom['area_km2'];ids=np.arange(final.size);summaries={};paths={}
  for label,z in fields.items():
   raw=S.raw_drainage_transfer(z,valid,geom);rr=raw['receivers'].ravel();q=np.maximum(rr,0);dy=q//w-ids//w;dx=q%w-ids%w
   step=1000*np.hypot(dy*geom['gyy'].ravel()+dx*geom['gyx'].ravel(),dy*geom['gxy'].ravel()+dx*geom['gxx'].ravel());step[rr<0]=1
   order=np.argsort(z.ravel()).astype(np.int32);union=receiving_paths(order,rr,analysis.ravel());drop=z.ravel()-z.ravel()[q];flat=union&(rr>=0)&(drop>0)&(drop/step<=2e-6);runs=lengths(order,rr,step,flat)
   start=int(np.argmax(np.where(~analysis.ravel(),runs,-1)));trace=[start]
   while flat[trace[-1]]:trace.append(int(rr[trace[-1]]))
   trace=np.array(trace);paths[label]=trace
   summaries[label]=dict(receiving_path_cells=int(np.sum(union&~analysis.ravel())),near_numeric_receiving_edges=int(np.sum(flat&~analysis.ravel())),longest_near_numeric_m=float(runs[start]),start_yx=list(map(int,divmod(start,w))),end_yx=list(map(int,divmod(int(trace[-1]),w))),reach_cells=len(trace),reach_pilot_cells=int(analysis.ravel()[trace].sum()),terminal_ids_at_pilot=np.unique(raw['terminals'][analysis]).astype(int).tolist())
   if label=='repaired':final_receivers=rr;final_steps=step;final_union=union
  p=paths['repaired'];q=p[1:];p0=p[:-1];distance=np.r_[0.,np.cumsum(final_steps[p0])];reach={}
  for label,z in fields.items():
   dz=z.ravel()[p0]-z.ravel()[q];reach[label]=dict(end_to_end_drop_m=float(z.ravel()[p[0]]-z.ravel()[p[-1]]),near_numeric_edges=int(np.sum((dz>0)&(dz/final_steps[p0]<=2e-6))),uphill_edges=int(np.sum(dz<0)),level_edges=int(np.sum(dz==0)),min_drop_m=float(dz.min()),max_drop_m=float(dz.max()))
  delta=final-fields['physical'];physical_delta=fields['physical']-fields['prepared'];context=~analysis;changed=delta!=0;pilot_end=np.ravel_multi_index(ar['anchor_yx'],final.shape);peak=int(np.argmax(np.where(context,abs(delta),-1)));py,px=divmod(peak,w)
  section=[]
  for xx in range(max(0,px-20),min(w,px+21)):
   section.append([py,xx,*[float(fields[k][py,xx]) for k in ('prepared','physical','repaired')]])
  volume={}
  for label,mask in (('pilot',analysis),('context',context)):
   volume[label]=dict(geometric_cut_m_km2=float(-np.sum(delta[mask]*area[mask])),physical_net_removal_m_km2=float(-np.sum(physical_delta[mask]*area[mask])),changed_cells=int(np.sum(changed&mask)))
  final_path_owners=np.unique(owner.ravel()[p]).astype(int).tolist();touched_units=np.unique(owner[changed&context]).astype(int).tolist()
  result=dict(status='READ_ONLY_PRODUCTION_RECEIVING_ATTRIBUTION',inputs={k:dict(path=str(inputs[k]),sha256=hashes[k]) for k in inputs},helper_sha256=sha(helper),frame_cells=final.size,analysis_cells=int(analysis.sum()),stage_routing=summaries,accepted_reach_same_coordinates=reach,accepted_reach_owners=final_path_owners,changed_context_owners=touched_units,context_max_cut=dict(yx=[py,px],cut_m=float(-delta[py,px]),area_km2=float(area[py,px]),held=bool(held[py,px]),floor_m=float(floor[py,px]) if np.isfinite(floor[py,px]) else None),volume=volume,changed_context_on_required_d8_path=int(np.sum(changed.ravel()&context.ravel()&final_union)),held_exact=bool(np.array_equal(final[held],fields['physical'][held])),anchor_exact=bool(final.ravel()[pilot_end]==fields['physical'].ravel()[pilot_end]),source_context_sha256=sha(ev/'holistic_seed_20261102/source_context.npz'),layouts=0,terrain_attempts=0,limitations=['Same-coordinate profiles establish timing, not causal attribution between all preparation operations.','D8 context diagnostic supplements existing all-branch Dinf readback; does not replace it.','Held mask is numerical protection, not a complete authored-feature overlap audit.','Cross-section is east-west at maximum cut, not claimed normal to the channel.','No new material calibration or receiving morphology acceptance.'])
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2,allow_nan=False)
  with (out/'profiles.npz').open('xb') as f:np.savez_compressed(f,accepted_reach=np.column_stack((p//w,p%w,distance,*[fields[k].ravel()[p] for k in ('prepared','physical','repaired')])),max_cut_east_west=np.array(section));f.flush();os.fsync(f.fileno())
  assert sha(payload)==accepted['surface_sha256']
  print(json.dumps({k:v for k,v in result.items() if k not in ('stage_routing','inputs')}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
