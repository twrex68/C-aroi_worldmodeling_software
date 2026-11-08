"""Audit the accepted compound's full context before reusing it in placement.
REUSE CHECK: branch_profile fit/readback v3 and group_field_census; no new field,
new sources, fit, image, physical acceptance threshold or target generation.
"""
import os,json,hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
src=ev/'branch_profile_20261101/composition';fit=ev/'branch_profile_20261101/fit'
out=ev/'compound_context_audit_20261101';out.mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
assert sha(fit/'fitted.npz')==read(fit/'readback/READBACK.json')['fit_sha256']
with np.load(src/'branch_input.npz') as d:data={k:d[k] for k in d.files}
with np.load(fit/'fitted.npz') as d:z=d['fitted'];valid=d['valid']
with np.load(src/'source_bindings.npz') as d:bindings={k:d[k] for k in d.files}
records=[]
with np.load(ev/'earth_sampling_20261101/sampled_sources.npz') as samples:
 for u in read(src/'COMPOSITION.json')['units']:
  ident=u['reference_id'];source=samples[ident+'_original_mean'];sy,sx=np.indices(source.shape)
  pos=np.stack((sy,sx),axis=-1)@np.array(u['rotation']).T+u['shift_yx']-data['origin_yx'];y,x=pos[...,0],pos[...,1]
  inside=(y>=0)&(x>=0)&(y<z.shape[0])&(x<z.shape[1]);owned=np.zeros(source.shape,bool);adapted=np.full(source.shape,np.nan)
  owned[inside]=data['owner'][y[inside],x[inside]]==u['unit_id'];adapted[inside]=z[y[inside],x[inside]]
  selected=bindings[ident+'_labels']==u['source_label'];core=np.zeros(source.shape,bool);core[5:-5,5:-5]=True
  assert np.all(owned[selected])
  dist=ndimage.distance_transform_edt(owned);safe=dist>16
  def gradients(mask):
   mx=mask[:,:-1]&mask[:,1:];my=mask[:-1]&mask[1:]
   a=np.r_[np.diff(source,axis=1)[mx],np.diff(source,axis=0)[my]]
   b=np.r_[np.diff(adapted,axis=1)[mx],np.diff(adapted,axis=0)[my]]
   return dict(edges=len(a),source_rms_m=float(np.sqrt(np.mean(a*a))),output_rms_m=float(np.sqrt(np.mean(b*b))),difference_rms_m=float(np.sqrt(np.mean((a-b)**2))))
  nearest=ndimage.distance_transform_edt(~np.isfinite(adapted),return_distances=False,return_indices=True);full=adapted[tuple(nearest)]
  bands={}
  for lo,hi in ((.3,.6),(.6,1.2)):
   s0=max(.6,lo/.075/4);s1=max(s0*1.5,hi/.075/4)
   a=ndimage.gaussian_filter(source,s0)-ndimage.gaussian_filter(source,s1)
   b=ndimage.gaussian_filter(full,s0)-ndimage.gaussian_filter(full,s1)
   bands[f'{lo}-{hi}km']=dict(supported_owned_cells=int(safe.sum()),source_rms_m=float(np.sqrt(np.mean(a[safe]**2))) if safe.any() else None,output_rms_m=float(np.sqrt(np.mean(b[safe]**2))) if safe.any() else None)
  records.append(dict(id=ident,selected_cells=int(selected.sum()),owned_context_cells=int(owned.sum()),eligible_core_cells=int(core.sum()),retained_eligible_core_cells=int((owned&core).sum()),maximum_uninterrupted_context_radius_m=float(dist.max()*75),selected_gradient=gradients(selected),context_gradient=gradients(owned),bands=bands))
result=dict(status='READ_ONLY_COMPOUND_CONTEXT_AUDIT_NOT_PLACEMENT_ADMISSION',references=records,fit_sha256=sha(fit/'fitted.npz'),script_sha256=sha(Path(__file__)),limitations=['Existing author approval is preserved; this audit does not reinterpret or revoke it.','Small selected-branch comparisons do not qualify the full surrounding landscape.','Owned-context filters require all stencil samples to belong to the same donor; insufficient support is unresolved, not zero detail.','Repetition and target fixed-boundary compatibility are not proven.'],terrain_attempts=0)
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(result),flush=True)
