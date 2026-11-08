"""Read-only diagnosis of F72 pre-sampling coverage failure.
REUSE CHECK: execute only the exact producer planning prefix, removing its
internal orientation-count proxy solely for metadata counting. No sample/height
assembly runs; no source reuse or altered geometry is admitted by this census.
"""
import ast,os,json,contextlib,hashlib
from pathlib import Path
import numpy as np
import l3_plains_stage_v72 as F
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'whole_target_coverage_diagnosis_20261101';work=ev/'_w_whole_target_coverage_diagnosis_20261101';out.mkdir();work.mkdir()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  tree=ast.parse(Path(F.__file__).read_text(encoding='utf-8'));fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='prepare_earth_target_neighbourhoods')
  keep=[]
  for node in fn.body:
   if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id=='owner':break
   keep.append(node)
  loop=next(n for n in keep if isinstance(n,ast.While));assert ast.unparse(loop.body[0]).startswith('if len(records) >= 4 * len(banks):');loop.body=loop.body[1:]
  keep.extend(ast.parse('return records, int((free & ~coverage).sum()), core_owner').body);fn.body=keep
  namespace=dict(F.__dict__);exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),str(F.__file__),'exec'),namespace)
  q=json.loads((ev/'fine_nested_source_20261101/QUALIFICATION.json').read_text())
  with np.load(ev/'fine_nested_source_20261101/fine_source_support.npz') as d:base=d['baseline_m']
  with np.load(ev/'all_terminal_guard_20261101/transfer_guard.npz') as d:free=d['allowed']
  receipt=json.loads((ev/'fine_gis_sampling_20261101/READBACK.json').read_text())
  with np.load(ev/'fine_gis_sampling_20261101/sampled_sources.npz') as d:banks=[dict(id=r['id'],height_m=d[r['id']+'_25m'],step_m=25.) for r in receipt['references']]
  cap=json.loads((ev/'whole_target_capacity_20261101/READBACK.json').read_text());centres=[p['centre_yx'] for p in cap['placements'][:6]]
  g=G.sheet_geom('lp',frame=q['frame']);lat,_=g.latlon(np.arange(base.shape[0]),np.zeros(base.shape[0]));dy,dx=g.nt.step_km(lat);dx=np.broadcast_to(dx,lat.shape)*1000
  placements,missing,cores=namespace['prepare_earth_target_neighbourhoods'](base,free,banks,dx,25.,centres,'rolling_dendritic:coverage_census')
  yy,xx=np.nonzero(free);result=dict(status='COVERAGE_PROXY_DIAGNOSIS_NOT_PLACEMENT',windows=len(placements),missing_cells=missing,core_cells=int((cores>0).sum()),target_bbox_yxyx=[int(yy.min()),int(yy.max()+1),int(xx.min()),int(xx.max()+1)],placements=placements,producer_sha256=hashlib.sha256(Path(F.__file__).read_bytes()).hexdigest(),scope='Planning prefix only; no donor sampled/assigned, no heights or changed field',terrain_attempts=0,layouts=0)
  with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(result),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
