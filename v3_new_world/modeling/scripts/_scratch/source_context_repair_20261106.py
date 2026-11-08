"""Qualify the F106 context-ownership correction against frozen F105 inputs.
REUSE CHECK: F105 saved-field replay, F104 source-mask checks. This is a
source-method test only; no Cëaroi target, erosion, imagery or extra attempt.
"""
from pathlib import Path
import json,os,hashlib,contextlib,ast,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_context_repair_20261106';work=ev/'_w_scr_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):
 with p.open('x') as f:json.dump(j,f,indent=2,default=lambda x:x.item());f.flush();os.fsync(f.fileno())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 import l3_plains_stage_v105 as old
 import l3_plains_stage_v106 as new
 src=ev/'source_branch_replacement_20261106_r2';comp=read(src/'COMPOSITION.json');inputs=read(src/'INPUTS.json');banks=[]
 for e in inputs['references']:
  for p,k in (('grid','grid_sha256'),('routing','routing_sha256'),('binding','binding_sha256')):assert sha(e[p])==e[k]
  with np.load(e['grid']) as f:z=f['height_m']
  with np.load(e['binding']) as f:eligible=f['eligible']
  with np.load(e['routing']) as f:r=f['receivers'];labels=f['labels'];routing=f['routing_height_m']
  banks.append(dict(id=e['id'],height_m=z,eligible=eligible,receivers=r,labels=labels,routing_height_m=routing,step_m=25.))
 with np.load(src/'branch_graph.npz') as f:graph={k:f[k] for k in f.files}
 with np.load(src/'source_field.npz') as f:prior={k:f[k] for k in f.files}
 a,ar=old.prepare_earth_branch_field(banks,graph,comp,context_collar_cells=48);b,br=new.prepare_earth_branch_field(banks,graph,comp,context_collar_cells=48)
 assert ar==br and all(np.array_equal(a[k],b[k],equal_nan=True) and np.array_equal(a[k],prior[k],equal_nan=True) for k in a)
 funcs=lambda m:{n.name:ast.dump(n) for n in ast.parse(Path(m.__file__).read_text(encoding='utf-8')).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 oa,na=funcs(old),funcs(new);assert all(na[k]==v for k,v in oa.items() if k!='prepare_earth_branch_field')
 save(out/'NULL.json',dict(default_arrays_receipts_exact=True,unchanged_functions_exact=True));del a,b
 field,report=new.prepare_earth_branch_field(banks,graph,comp,context_collar_cells=48,replacement_context=True)
 assert np.array_equal(field['valid'],prior['valid']) and np.array_equal(field['origin_yx'],prior['origin_yx'])
 rows=[]
 for u in comp['units']:
  bank=banks[u['bank_index']];own=field['owner']==u['unit_id'];sy,sx=field['source_y'][own],field['source_x'][own];assert bank['eligible'][sy,sx].all();indices=sy*bank['height_m'].shape[1]+sx
  removed=set(i for h in comp['branch_replacement_history'] if h['parent_unit']==u['unit_id'] for i in h['removed_source_indices']);assert not removed.intersection(map(int,indices))
  rows.append(dict(id=bank['id'],owned_cells=int(own.sum()),removed_source_cells_reintroduced=0))
 with (out/'source_field.npz').open('xb') as f:np.savez_compressed(f,**field);f.flush();os.fsync(f.fileno())
 with np.load(out/'source_field.npz') as f:assert all(np.array_equal(f[k],v,equal_nan=True) for k,v in field.items())
 for name in ('INPUTS.json','COMPOSITION.json','branch_graph.npz'):shutil.copyfile(src/name,out/name);assert sha(src/name)==sha(out/name)
 save(out/'READBACK.json',dict(status='CONTEXT_OWNERSHIP_CORRECTED_SCALAR_UNQUALIFIED',field=report,references=rows,changed_owner_cells=int(np.sum(field['owner']!=prior['owner'])),source_field_sha256=sha(out/'source_field.npz'),same_output_extent=True,complete_graph_preserved=True,layouts=0,terrain_attempts=0))
