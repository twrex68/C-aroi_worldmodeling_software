"""Qualify known non-bed admission without adopting a changed source field.
REUSE CHECK: source_context_repair default replay, F104 window eligibility,
and saved official water overlap. Preserve source masks/data and all failures.
"""
from pathlib import Path
import os,json,hashlib,contextlib,ast
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_surface_admission_20261106';work=ev/'_w_ssa_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 import l3_plains_stage_v106 as old
 import l3_plains_stage_v107 as new
 src=ev/'source_context_repair_20261106';comp=read(src/'COMPOSITION.json');inputs=read(src/'INPUTS.json');banks=[]
 for e in inputs['references']:
  for p,k in (('grid','grid_sha256'),('binding','binding_sha256'),('routing','routing_sha256')):assert sha(e[p])==e[k]
  with np.load(e['grid']) as f:z=f['height_m']
  with np.load(e['binding']) as f:eligible=f['eligible']
  with np.load(e['routing']) as f:rr=f['receivers'];labels=f['labels'];routing=f['routing_height_m']
  banks.append(dict(id=e['id'],height_m=z,eligible=eligible,receivers=rr,labels=labels,routing_height_m=routing,step_m=25.))
 with np.load(src/'branch_graph.npz') as f:graph={k:f[k] for k in f.files}
 with np.load(src/'source_field.npz') as f:prior={k:f[k] for k in f.files}
 a,ar=old.prepare_earth_branch_field(banks,graph,comp,context_collar_cells=48,replacement_context=True);b,br=new.prepare_earth_branch_field(banks,graph,comp,context_collar_cells=48,replacement_context=True);assert ar==br and all(np.array_equal(a[k],b[k],equal_nan=True) and np.array_equal(prior[k],b[k],equal_nan=True) for k in a)
 zero=[dict(b,nonterrain_surface_mask=np.zeros(b['height_m'].shape,bool)) for b in banks];c,cr=new.prepare_earth_branch_field(zero,graph,comp,context_collar_cells=48,replacement_context=True);assert cr==ar and all(np.array_equal(c[k],a[k],equal_nan=True) for k in c);del a,b,c
 funcs=lambda m:{n.name:ast.dump(n) for n in ast.parse(Path(m.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
 oa,na=funcs(old),funcs(new);changed={'compose_earth_branch_units','prepare_earth_branch_field','prepare_distinct_earth_target_neighbourhoods'};assert all(na[k]==v for k,v in oa.items() if k not in changed)
 tests=['actual_default_arrays_receipts_exact','explicit_clear_masks_arrays_receipts_exact','all_other_functions_ast_exact'];rng=np.random.default_rng(17)
 for k in range(3):
  eligible=rng.random((17,19))>.1;bad=rng.random(eligible.shape)>.95;z=np.zeros(eligible.shape);result=new._earth_terrain_source_banks([dict(height_m=z,eligible=eligible,nonterrain_surface_mask=bad)])[0];expect=eligible&~bad;support=np.zeros_like(expect)
  for y in range(1,16):
   for x in range(1,18):support[y,x]=all(expect[y+dy,x+dx] for dy in (-1,0,1) for dx in (-1,0,1))
  assert np.array_equal(result['eligible'],expect) and np.array_equal(result['terrain_derivative_support'],support)
 tests.append('three_independent_mask_stencil_cases')
 for bad in (np.zeros((3,3),bool),np.zeros(banks[0]['height_m'].shape,float)):
  try:new._earth_terrain_source_banks([dict(banks[0],nonterrain_surface_mask=bad)])
  except ValueError:pass
  else:raise AssertionError('Invalid source-surface mask admitted')
 water=ev/'source_water_inventory_20261106';wr=read(water/'READBACK.json');assert sha(water/'water_overlap.npz')==wr['payload_sha256']
 with np.load(water/'water_overlap.npz') as f:screened=[dict(b,nonterrain_surface_mask=f[b['id']+'_mapped_water']) if b['id']+'_mapped_water' in f.files else b for b in banks]
 try:new.prepare_earth_branch_field(screened,graph,comp,context_collar_cells=48,replacement_context=True)
 except ValueError as error:refusal=str(error);assert 'context' in refusal.lower() or 'non-terrain' in refusal.lower()
 else:raise AssertionError('Known water-contaminated source field admitted')
 result=dict(status='SOURCE_SURFACE_ADMISSION_QUALIFIED_NO_NEW_TERRAIN',tests=tests,actual_bad_source_refused=refusal,source_masks_sha256=wr['payload_sha256'],producer_sha256=sha(new.__file__),source_field_unchanged=sha(src/'source_field.npz')==read(src/'READBACK.json')['source_field_sha256'],dryland_mask_adopted=False,non_us_sources_not_water_certified=True,layouts=0,terrain_attempts=0,physical_steps=0)
 with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(result),flush=True)
