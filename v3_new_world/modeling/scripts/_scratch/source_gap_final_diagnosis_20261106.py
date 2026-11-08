"""Attribute remaining loss to donor choice versus fit; no further terrain solve.
Reuse independent raw-D8 and existing scientific inspector/renderer.
"""
from pathlib import Path
import json,hashlib,os,subprocess
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_final_diagnosis_20261106';work=ev/'_w_sgfd_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
import l3_source_support_v27 as S
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def destinations(r,valid):
 p=np.arange(r.size,dtype=np.int64);linked=r.ravel()>=0;p[linked]=r.ravel()[linked]
 for _ in range(r.size.bit_length()+1):p=p[p]
 return p
report=read(ev/'source_gap_validation_20261106_r2/READBACK.json');cases=read(ev/'source_gap_screen_20261106/READBACK.json')['references']
for c in cases:
 row=next(r for r in report['references'] if r['id']==c['id']);g=row['guidance'];donor=next(d for d in cases if d['id']==g['reference_id'])
 with np.load(c['truth']) as f:z=f['height_m'];gap=f['hidden'];valid=f['truth_valid'] if 'truth_valid' in f.files else np.ones(z.shape,bool)
 with np.load(c['observations']) as f:obs=f['observed']
 with np.load(row['payload']) as f:a=f['height_m']
 with np.load(donor['truth']) as f:source=np.rot90(f['height_m'],g['quarter_turn']);source_valid=np.rot90(f['truth_valid'],g['quarter_turn']) if 'truth_valid' in f.files else np.ones(source.shape,bool)
 safe=ndimage.binary_erosion(gap&valid,np.ones((3,3),bool));yy,xx=np.nonzero(safe);dy,dx=g['source_shift_yx'];assert source_valid[yy+dy,xx+dx].all()
 gradients=[np.array(np.gradient(q,25.)) for q in (z,a,source)];rms0=float(np.sqrt(np.mean(gradients[0][:,yy,xx]**2)));rms1=float(np.sqrt(np.mean(gradients[1][:,yy,xx]**2)));rmsg=float(np.sqrt(np.mean(gradients[2][:,yy+dy,xx+dx]**2)))
 metric={k:np.full(z.shape,val,np.float32) for k,val in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()};raw0=S.raw_drainage_transfer(z,valid,metric);raw1=S.raw_drainage_transfer(a,valid,metric);r0=raw0['receivers'].ravel();r1=raw1['receivers'].ravel();p0=destinations(r0,valid);p1=destinations(r1,valid);known=obs.ravel()&valid.ravel();incoming=np.flatnonzero(known&(r0>=0)&gap.ravel()[np.maximum(r0,0)]);t0=p0[incoming];t1=p1[incoming];pit1=(r1<0)&valid.ravel()&~raw1['edge'].ravel();newpit=pit1&~((r0<0)&valid.ravel()&~raw0['edge'].ravel());newblocked=newpit[t1];unknownedge=ndimage.binary_dilation(~valid)&valid
 row['causal_diagnosis']=dict(fully_hidden_known_gradient_cells=len(yy),measured_gradient_rms=rms0,selected_donor_gradient_rms=rmsg,fitted_gradient_rms=rms1,donor_to_measured_gradient_ratio=rmsg/rms0,fitted_to_measured_gradient_ratio=rms1/rms0,fitted_to_donor_gradient_ratio=rms1/rmsg,source_incoming_contact_cells=len(incoming),incoming_contacts_ending_at_new_interior_pits=int(newblocked.sum()),incoming_contacts_with_changed_crop_terminal=int((t0!=t1).sum()),incoming_contacts_ending_on_unknown_water_boundary=int(unknownedge.ravel()[t1].sum()),warning='Contact cells are not independent rivers. Changed endpoints are not automatically wrong; newly blocked observed inflows and lost morphology matter. Finite-window endpoints do not certify production outlets.')
report['status']='RECONSTRUCTION_METHOD_NOT_QUALIFIED_AFTER_ONE_CORRECTION';report['method_revisions_used']=1;report['method_adopted']=False;report['new_terrain_attempts']=0
with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
gis=root/'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'
with (work/'view.log').open('x') as log:subprocess.run([str(gis),'-B','-m','_scratch.earth_source_inspection_20261031_v53','--gap-validation',str(out),'--cases',str(ev/'source_gap_screen_20261106'),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
print(json.dumps([dict(id=r['id'],**r['causal_diagnosis']) for r in report['references']],indent=2))
