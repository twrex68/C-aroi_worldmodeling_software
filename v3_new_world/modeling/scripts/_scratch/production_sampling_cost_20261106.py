"""Check equivalent exact geometry certification on real accepted source maps."""
from pathlib import Path
import os,json,hashlib,contextlib,runpy,time,sys,traceback
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
suffix=sys.argv[1] if len(sys.argv)>1 else '';assert suffix in ('','_r2')
out=ev/('production_sampling_cost_20261106'+suffix);work=ev/('_w_psc_20261106'+suffix);out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 runpy.run_path(str(s/'_s12_patchers/make_plains_stage_v112.py'))
 import l3_plains_stage_v111 as old
 import l3_plains_stage_v112 as F
 rows=[]
 for ref in read(ev/'production_source_observations_20261106/READBACK.json')['references']:
  with np.load(ref['payload']) as f:z=f['source_height_m'];obs=f['observed']
  yy,xx=np.indices(z.shape);xy=np.stack((xx*25.,-yy*25.),-1).astype(float)
  # The accepted original source maps exercise exact row structure, then the
  # four physical orientations used by target placement exercise both axes.
  for q,r in enumerate(([[1,0],[0,1]],[[0,-1],[1,0]],[[-1,0],[0,-1]],[[0,1],[-1,0]])):
   target=xy@np.array(r);mapped=xy
   t=time.perf_counter();generic=old.verify_sampled_feature_map(target,mapped);slow=time.perf_counter()-t
   t=time.perf_counter();fast=F.verify_sampled_feature_map(target,mapped,structured_rows=True);quick=time.perf_counter()-t
   assert generic['status']==fast['status']
   for part in ('target','source'):
    for key in ('triangles','boundary_vertices'):assert generic[part][key]==fast[part][key]
   rows.append(dict(id=ref['id'],quarter=q,generic_seconds=slow,structured_seconds=quick))
  a,ar=old.sample_earth_cell_means(z,25.,obs,xy,xy,allow_unobserved=True)
  b,br=F.sample_earth_cell_means(z,25.,obs,xy,xy,allow_unobserved=True)
  c,cr=F.sample_earth_cell_means(z,25.,obs,xy,xy,allow_unobserved=True,structured_rows=True)
  assert np.array_equal(a,b,equal_nan=True) and ar==br and np.array_equal(b,c,equal_nan=True)
  assert {k:v for k,v in br.items() if k!='embedding'}=={k:v for k,v in cr.items() if k!='embedding'}
 # These deliberately invalid maps test the certificate, not terrain generation.
 yy,xx=np.indices((7,9));xy=np.stack((xx*25.,-yy*25.),-1).astype(float);bad=[]
 v=xy.copy();v[3,4]=v[2,4];bad.append(v)
 v=xy.copy();v[3,:,1]=v[2,:,1];bad.append(v)
 v=xy.copy();v[3,4,1]+=.1;bad.append(v)
 v=xy.copy();v[:,:,0]*=-1;bad.append(v)
 for v in bad:
  try:F.verify_sampled_feature_map(xy,v,structured_rows=True)
  except ValueError:pass
  else:raise AssertionError('Malformed/reflected map admitted')
 with (out/'READBACK.json').open('x') as f:
  json.dump(dict(status='EXACT_STRUCTURED_MAP_CERTIFICATE_PASS',checks=rows,default_values_and_receipts_exact=True,observed_cell_means_bit_exact=True,malformed_maps_refused=len(bad),terrain_attempts=0,layouts=0),f,indent=2);f.flush();os.fsync(f.fileno())
