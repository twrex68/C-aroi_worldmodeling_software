"""Bounded qualification of existing source-support preparation on approved cut.
REUSE CHECK: fine_source_check_20261031, capacity receipt, S20/E4/geometry-v3.
No new rasterizer, router, terrain solve or source-selection mechanism.
"""
import argparse,hashlib,json,os,contextlib
from pathlib import Path
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
import l3_source_support_v20 as S
ap=argparse.ArgumentParser()
for k in ('tributary','capacity','slug','out','work'):ap.add_argument('--'+k,required=True)
ap.add_argument('--max-cells',type=int,required=True)
a=ap.parse_args();out=Path(a.out);work=Path(a.work);out.mkdir();work.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pack(name,values):
 p=out/name
 with p.open('xb') as f:np.savez_compressed(f,**values);f.flush();os.fsync(f.fileno())
 with np.load(p,allow_pickle=False) as saved:
  assert set(saved.files)==set(values)
  assert all(np.array_equal(saved[k],v,equal_nan=True) for k,v in values.items())
 return sha(p)
with (work/'check.log').open('x',encoding='utf-8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  root=Path(a.tributary);record=json.loads((root/'TRIBUTARY.json').read_text())
  capacity=json.loads(Path(a.capacity).read_text());option=capacity['options'][0]
  assert option['planning_cap']==a.max_cells
  assert sha(root/'native_support.npz')==record['payload_sha256']==capacity['parent_payload_sha256']
  with np.load(root/'native_support.npz') as d:parent={k:d[k] for k in d.files}
  g=G.sheet_geom(a.slug);assert sha(g.source)==record['source_hashes'][str(Path(g.source))]
  native,closure=S.nested_source_support(parent,g,option['cut_yx'])
  assert closure['native_basin_cells']==option['native_cells']
  assert closure['unchanged_path_to_parent_cut_yx']==option['unchanged_path_to_parent_cut_yx']
  assert abs(closure['area_km2']-option['area_km2'])<1e-8
  for k in closure['unchanged_arrays']:assert np.array_equal(native[k],parent[k],equal_nan=True)
  frame=S.plan_fine_frame(g,option['frame']['source_bounds_yxyx'],.025,a.max_cells)
  assert frame['H']*frame['W']==option['frame_cells']
  arrays,report=S.prepare_fine_support(native,g,frame,12,6)
  assert not np.any(arrays['editable']&(arrays['source_protected']|arrays['water']))
  payload=pack('fine_source_support.npz',arrays);native_sha=pack('native_support.npz',native)
  report.update(closure=closure,payload_sha256=payload,native_payload_sha256=native_sha,
    parent_record_sha256=sha(root/'TRIBUTARY.json'),parent_payload_sha256=record['payload_sha256'],
    capacity_sha256=sha(a.capacity),producer_sha256=sha(S.__file__),script_sha256=sha(__file__),
    checks=['exact_approved_nested_closure','unchanged_parent_context','all_native_cells_represented',
    'source_and_water_protection','maximum_25m_metric_spacing','saved_all_array_readback'],
    terrain_attempts=0,layouts=0)
  with (out/'QUALIFICATION.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
