"""Read-only whole nested-frame routing and native continuation census.
REUSE CHECK: fine_transfer_check, source-support20 raw metric D8, geometry3,
saved whole-parent proof. No new routing algorithm or chosen output water.
"""
import os,json,hashlib,contextlib
from pathlib import Path
import numpy as np
import l3_source_support_v20 as S
import cearoi_s12_sheet_geom_v3 as G
from numba import njit
import cearoi_erosion_v4 as E
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'fine_nested_source_20261101'
out=ev/'fine_nested_transfer_20261101';work=ev/'_w_fine_nested_transfer_20261101';out.mkdir();work.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  q=json.loads((src/'QUALIFICATION.json').read_text());assert sha(src/'fine_source_support.npz')==q['payload_sha256']
  with np.load(src/'fine_source_support.npz') as d:z=d['baseline_m'];valid=d['valid'];edit=d['editable']
  fg=G.sheet_geom('lp',frame=q['frame']);h,w=z.shape;metric=fg.geom_grid(np.arange(h),np.arange(w))
  raw=S.raw_drainage_transfer(z,valid,metric);terminals,counts=np.unique(raw['terminals'][edit],return_counts=True)
  parent=ev/'tributary_inventory_20261031_v3';pr=json.loads((parent/'TRIBUTARY.json').read_text());assert sha(parent/'native_support.npz')==pr['payload_sha256']
  with np.load(parent/'native_support.npz') as d:native={k:d[k] for k in d.files}
  g=G.sheet_geom('lp');oy,ox=native['origin_yx'];nh,nw=native['height'].shape;nm=g.geom_grid(np.arange(nh)+oy,np.arange(nw)+ox)
  nr,_=njit(cache=False)(E.steepest_receivers.py_func)(native['height'].astype(float).ravel(),np.zeros(nh*nw,bool),*[nm[k].ravel() for k in ('gyy','gxy','gyx','gxx')],nh,nw,False)
  parent_cut=int(native['cut_yx'][0]*nw+native['cut_yx'][1]);rows=[]
  for terminal,count in zip(terminals,counts):
   fy,fx=divmod(int(terminal),w);lat,lon=fg.latlon(float(fy),float(fx));ny,nx=g.inverse(lat,lon)
   py,px=int(np.floor(ny+.5)-oy),int(np.floor(nx+.5)-ox);path=[];i=py*nw+px
   in_parent=bool(0<=py<nh and 0<=px<nw and native['basin'][py,px])
   if in_parent:
    while i!=parent_cut:
     assert i>=0 and i not in path and native['basin'].ravel()[i];path.append(i);i=int(nr[i])
    path.append(parent_cut)
   rows.append(dict(terminal=int(terminal),fine_yx=[fy,fx],editable_cells=int(count),on_context_edge=bool(raw['edge'][fy,fx]),native_nearest_yx=[int(py+oy),int(px+ox)],nearest_native_in_parent=in_parent,native_path_to_original_cut=[[int(i//nw+oy),int(i%nw+ox)] for i in path]))
  payload=out/'raw_transfer.npz'
  with payload.open('xb') as f:np.savez_compressed(f,**raw);f.flush();os.fsync(f.fileno())
  with np.load(payload) as d:assert all(np.array_equal(d[k],v) for k,v in raw.items())
  result=dict(status='NESTED_FINE_BASELINE_TRANSFER_CENSUS_NOT_ADMISSION',source_sha256=q['payload_sha256'],payload_sha256=sha(payload),terminals=rows,editable_cells=int(edit.sum()),internal_terminal_cells=sum(r['editable_cells'] for r in rows if not r['on_context_edge']),native_parent_continuation_cells=sum(r['editable_cells'] for r in rows if r['nearest_native_in_parent']),terrain_attempts=0,layouts=0,limitations=['Nearest-native endpoint association alone is not full cross-resolution hydraulic coupling.','All original fine terminals and fixed-neighbour obligations must be preserved by target fitting.','No source-method field is consumed and no target terrain is shaped.'])
  with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(result),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
