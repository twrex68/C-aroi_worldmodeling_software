"""Independent saved-array qualification; no rerun, shaping or new metric model.
REUSE CHECK: F5 band_rms, saved F70 maps/fit, E4 D8 and independent pointer walks.
Use full SQUARE Gaussian support, not default diamond binary erosion.
"""
import os,json,hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage
import cearoi_f5_metrics_v4 as M
import l3_source_support_v20 as S
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'whole_neighbourhood_check_20261101'
out=ev/'whole_neighbourhood_readback_20261101';out.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
r=json.loads((src/'READBACK.json').read_text());inp=json.loads((src/'INPUT.json').read_text())
for name,key in [('fitted.npz','payload_sha256'),('source_context.npz','input_sha256'),('comparison_samples.npz','comparison_sha256')]:assert sha(src/name)==r[key]
with np.load(src/'fitted.npz') as d:z=d['fitted'];valid=d['valid'];base=d['base'];free=d['free']
assert np.array_equal(z[~free],base[~free],equal_nan=True)
metric={k:np.full(z.shape,value,np.float32) for k,value in dict(gyy=.025,gxy=0,gyx=0,gxx=.025).items()}
raw=S.raw_drainage_transfer(z,valid,metric);recv=raw['receivers'].ravel();ends=np.arange(z.size);linked=recv>=0;ends[linked]=recv[linked]
for _ in range(z.size.bit_length()+1):ends=ends[ends]
assert np.array_equal(ends[valid.ravel()],raw['terminals'][valid])
assert np.unique(ends[valid.ravel()]).size==1
rows=[];bands=((.15,.3),(.3,.6),(.6,1.2))
with np.load(src/'comparison_samples.npz') as d,np.load(src/'source_context.npz') as field:
 for unit in inp['units']:
  ident=unit['reference_id'];source=d[ident+'_source'];fitted=d[ident+'_fitted'];owned=d[ident+'_owned'];core=np.zeros(source.shape,bool);core[48:-48,48:-48]=True
  assert owned[core].all();full=[];supported=[]
  for lo,hi in bands:
   radius=int(4*(hi/.025/4)+.5)
   safe=(ndimage.minimum_filter(owned.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)&core
   for mask,dest in ((core,full),(safe,supported)):
    assert mask.any();a=M.band_rms(source,.025,[(lo,hi)],mask);b=M.band_rms(np.nan_to_num(fitted),.025,[(lo,hi)],mask);key=f'{lo}-{hi}km'
    dest.append(dict(band_km=[lo,hi],cells=int(mask.sum()),std_ratio=b[key]/a[key]))
  rows.append(dict(id=ident,full_protected_core=full,complete_square_same_source_stencil=supported))
 assert int((field['core_owner']>0).sum())==124416
result=dict(status='SAVED_WHOLE_CONTEXT_READBACK_PASS_NOT_TARGET_ADMISSION',references=rows,all_core_samples_owned=True,terminal_changes=0,checks=['hashes_and_saved_masks','independent_pointer_destinations','fixed_height_identity','F5_reused','complete_square_Gaussian_stencil','full_core_metrics_also_reported'],source_receipt_sha256=sha(src/'READBACK.json'),script_sha256=sha(__file__),terrain_attempts=0,layouts=0,limitations=['Initial method receipt used diamond erosion for diagnostic support; these square-stencil counts supersede its supported-band counts.','Full-core statistics near seams include the actual joined neighbours.','Open source fixture is not target placement, fixed-interface or final no-copy admission.'])
with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(result),flush=True)
