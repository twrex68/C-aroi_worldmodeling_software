"""Extend the existing six-window diagnosis to all pre-fit bank interiors.
REUSE CHECK: F67/F68 saved scalar projections and F5 difference-of-Gaussians
definition. No fitting, new references, image selection or acceptance gate.
Nominal 75-m diagnostic only; final plates retain physical-metric resampling.
"""
import os,json,hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'group_field_census_20261101';out.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
refs=read(ev/'branch_profile_20261101/composition/SOURCE_BINDINGS.json')['references']
with np.load(ev/'fine_transfer_check_20261031/transfer_guard.npz') as d:free=d['allowed']
with np.load(ev/'target_gradient_contacts_20261101/placement/reference_influence.npz') as d:influence=d['reference_influence']
with np.load(ev/'gradient_contact_fit_qualification_20261101/scalar_projection.npz') as d:z=d['proposal']
assert np.isfinite(z[free]).all();z=np.nan_to_num(z)
safe=ndimage.distance_transform_edt(free)>16
masks=[safe&(ndimage.distance_transform_edt(influence==i)>16) for i in range(6)]
records=[dict(id=r['id'],interior_cells=int(m.sum()),bands={}) for r,m in zip(refs,masks)]
with np.load(ev/'earth_sampling_20261101/sampled_sources.npz') as sources:
 for lo,hi in ((.3,.6),(.6,1.2)):
  s0=max(.6,lo/.075/4);s1=max(s0*1.5,hi/.075/4)
  target=ndimage.gaussian_filter(z,s0)-ndimage.gaussian_filter(z,s1)
  for i,ref in enumerate(refs):
   source=sources[ref['source_key']].astype(float);band=ndimage.gaussian_filter(source,s0)-ndimage.gaussian_filter(source,s1)
   bank=band[16:-16,16:-16];v=target[masks[i]]
   records[i]['bands'][f'{lo}-{hi}km']=dict(source_core_std_m=float(bank.std()),all_target_interior_std_m=float(v.std()),ratio=float(v.std()/bank.std()),source_abs_p50_p90_p99_m=np.percentile(abs(bank),[50,90,99]).tolist(),target_abs_p50_p90_p99_m=np.percentile(abs(v),[50,90,99]).tolist())
result=dict(status='DIAGNOSTIC_SCALAR_JOIN_NOT_FITTED_TERRAIN',selection='Every predeclared reference-influence interior more than 16 cells from boundaries; no height-based selection.',scope='Unconstrained source integration; not final routing, local conditional fit or terrain acceptance.',references=records)
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(records),flush=True)
