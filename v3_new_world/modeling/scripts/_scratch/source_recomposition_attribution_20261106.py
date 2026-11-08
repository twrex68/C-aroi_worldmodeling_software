"""Read-only attribution of the inspected source-method failure.
REUSE CHECK: F105 field ownership, S27 raw routing and saved recomposition
readback. No alternate compositor, field mutation, erosion or extra layout.
"""
from pathlib import Path
import json,os,hashlib,contextlib
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_recomposition_attribution_20261106';work=ev/'_w_sra_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from scipy import ndimage
 import l3_source_support_v27 as S
 src=ev/'source_branch_replacement_20261106_r2';check=ev/'source_recomposition_readback_20261106';comp=read(src/'COMPOSITION.json');inputs=read(src/'INPUTS.json');rb=read(check/'READBACK.json')
 assert sha(check/'projection.npz')==rb['projection_sha256'] and sha(src/'source_field.npz')==rb['source_field_sha256']
 with np.load(src/'source_field.npz') as f:field={k:f[k] for k in f.files}
 with np.load(check/'projection.npz') as f:z=f['height_m'];valid=f['valid']
 with np.load(src/'branch_graph.npz') as f:graph={k:f[k] for k in f.files}
 metric={k:np.full(valid.shape,v,np.float32) for k,v in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()};raw=S.raw_drainage_transfer(z,valid,metric);rows=[];units={u['unit_id']:u for u in comp['units']};origin=field['origin_yx']
 for h in comp['branch_replacement_history']:
  u=units[h['parent_unit']];e=inputs['references'][u['bank_index']]
  with np.load(e['grid']) as f:source=f['height_m']
  removed=np.array(h['removed_source_indices']);sy,sx=np.divmod(removed,source.shape[1]);q=np.column_stack((sy,sx))@np.array(u['rotation']).T+u['shift_yx']-origin;inside=np.all(q>=0,axis=1)&np.all(q<z.shape,axis=1);q=q[inside];same=field['owner'][q[:,0],q[:,1]]==u['unit_id'];owned=field['owner']==u['unit_id'];idx=field['source_y'][owned]*source.shape[1]+field['source_x'][owned];revived=np.isin(idx,removed)
  child=units[h['new_unit']];receiver=np.array(child['receiving_yx_global'])-origin;cross=(graph['unit_ids']==child['unit_id'])&(graph['receivers']>=0);nodes=np.flatnonzero(cross);nodes=nodes[graph['unit_ids'][graph['receivers'][nodes]]!=child['unit_id']];assert len(nodes)==1;n=int(nodes[0]);a=graph['coordinates_yx'][n]-origin;b=graph['coordinates_yx'][graph['receivers'][n]]-origin;ai=int(np.ravel_multi_index(a,z.shape));bi=int(np.ravel_multi_index(b,z.shape));actual=int(raw['receivers'].ravel()[ai])
  rows.append(dict(parent=u['reference_id'],child=child['reference_id'],removed_cells=len(removed),removed_inside_frame=int(inside.sum()),removed_source_cells_reintroduced_as_context=int(revived.sum()),removed_replaced_by_other_donor=int(np.sum(~same)),intended_attachment_drop_m=float(z[tuple(a)]-z[tuple(b)]),actual_receiver_matches_intended=actual==bi,actual_receiver_yx=list(map(int,np.unravel_index(actual,z.shape))) if actual>=0 else None))
 banks=[]
 for u in comp['units']:
  e=inputs['references'][u['bank_index']]
  with np.load(e['grid']) as f:source=f['height_m']
  own=field['owner']==u['unit_id'];y=field['source_y'][own];x=field['source_x'][own];before=source[y,x];after=z[own];residual=after-before;inside=ndimage.binary_erosion(own,iterations=48);iy=field['source_y'][inside];ix=field['source_x'][inside];b=source[iy,ix];a=z[inside]
  banks.append(dict(id=u['reference_id'],owned_cells=int(own.sum()),duplicate_source_cells=int(len(y)-len(np.unique(y*source.shape[1]+x))),source_correlation=float(np.corrcoef(before,after)[0,1]),datum_removed_rms_m=float(residual.std()),deep_interior_cells=int(inside.sum()),deep_interior_correlation=float(np.corrcoef(b,a)[0,1]) if len(a)>1 else None,deep_interior_datum_removed_rms_m=float((a-b).std()) if len(a)>1 else None))
 report=dict(status='ATTRIBUTION_ONLY_NOT_ADMISSION',replacement_contacts=rows,source_identity=banks,source_field_sha256=sha(src/'source_field.npz'),projection_sha256=sha(check/'projection.npz'),physical_steps=0,terrain_attempts=0,layouts=0,limitations=['No numerical correlation threshold declares novelty or realism.','No repeated source cells within one fixture does not prove regional variety.','Routing-only source geometry is not prescribed hydrology.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(report),flush=True)
