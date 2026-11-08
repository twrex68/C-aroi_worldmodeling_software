"""Attribute the long near-flat reach before changing the fit.
REUSE CHECK: saved independent profile trace and source lineage. Read-only;
inherited-profile repair requires a connected reference and cannot be assumed.
"""
from pathlib import Path
import json,os,hashlib,contextlib
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_fit_attribution_20261106';work=ev/'_w_sfa_20261106';out.mkdir();work.mkdir()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
with (work/'check.log').open('x') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 import l3_source_support_v27 as S
 src=ev/'source_context_repair_20261106';comp=read(src/'COMPOSITION.json');report=read(ev/'source_recomposition_fit_readback_20261106/READBACK.json');path=np.array(report['longest_near_flat_course_yx']);sourceinputs=read(src/'INPUTS.json')
 with np.load(src/'source_field.npz') as f:d={k:f[k] for k in f.files}
 with np.load(ev/'source_recomposition_fit_20261106/fitted.npz') as f:z=f['height_m'];valid=f['valid']
 with np.load(ev/'source_recomposition_readback_20261106_r2/projection.npz') as f:before=f['height_m']
 ids=np.ravel_multi_index(path.T,z.shape);owned=d['owner'].ravel()[ids];prescribed={tuple(e) for e in d['prescribed_edges']};membership=[tuple(e) in prescribed for e in zip(ids[:-1],ids[1:])];rows=[]
 for u in comp['units']:
  mask=owned==u['unit_id']
  if not mask.any():continue
  e=next(e for e in sourceinputs['references'] if e['id']==u['reference_id'])
  with np.load(e['grid']) as f:earth=f['height_m']
  sy=d['source_y'].ravel()[ids[mask]];sx=d['source_x'].ravel()[ids[mask]];rows.append(dict(id=u['reference_id'],course_cells=int(mask.sum()),source_first_last_m=[float(earth[sy[0],sx[0]]),float(earth[sy[-1],sx[-1]])],source_elevation_range_m=[float(earth[sy,sx].min()),float(earth[sy,sx].max())]))
 metric={k:np.full(z.shape,v,np.float32) for k,v in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()};raw=S.raw_drainage_transfer(before,valid,metric);rr=raw['receivers'].ravel();term=raw['terminals'].ravel()[ids];result=dict(status='LONG_REACH_CAUSAL_DIAGNOSTIC',course_length_m=report['longest_connected_near_flat_m'],edges=len(ids)-1,prescribed_source_edges=int(sum(membership)),context_edges=len(membership)-int(sum(membership)),owner_changes=int(np.sum(owned[:-1]!=owned[1:])),source_rows=rows,prefit_first_last_m=list(map(float,before.ravel()[ids[[0,-1]]])),fitted_first_last_m=list(map(float,z.ravel()[ids[[0,-1]]])),maximum_raise_m=float(np.max((z-before).ravel()[ids])),maximum_cut_m=float(np.max((before-z).ravel()[ids])),prefit_distinct_terminals=len(np.unique(term)),prefit_actual_course_edges=int(np.sum(rr[ids[:-1]]==ids[1:])),source_compound_nodes=len(d['prescribed_edges']),full_context_cells=int(valid.sum()),fixture_single_root_is_not_authored_geography=True,existing_profile_repair_applicable=False,reason='Integrity14 requires an accepted reference proving required connections; this accepted detail field has unresolved pits and does not provide that reference.',layouts=0,terrain_attempts=0)
 with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(result),flush=True)
