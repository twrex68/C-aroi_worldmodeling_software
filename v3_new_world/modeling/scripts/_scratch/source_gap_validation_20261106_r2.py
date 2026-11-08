"""Independent held-out readback; reuse source-support raw routing and band checks.
No fitting, source selection, terrain acceptance or withheld-truth feedback.
"""
from pathlib import Path
import json,hashlib,os
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_validation_20261106_r2';work=ev/'_w_sgval_20261106_r2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
import l3_source_support_v27 as S
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
cases=read(ev/'source_gap_screen_20261106/READBACK.json');run=read(ev/'source_gap_reconstruction_20261106_r2/READBACK.json');rows=[]
for c in cases['references']:
 r=next(r for r in run['references'] if r['id']==c['id'])
 for p,h in ((c['truth'],c['truth_sha256']),(c['observations'],c['observations_sha256']),(r['payload'],r['payload_sha256'])):assert sha(p)==h
 with np.load(c['truth']) as f:z=f['height_m'];hidden=f['hidden'];course=f['course_yx'];distance=f['distance_m'];valid=f['truth_valid'] if 'truth_valid' in f.files else np.ones(z.shape,bool)
 with np.load(c['observations']) as f:obs=f['observed'];observations=f['height_m']
 with np.load(r['payload']) as f:a=f['height_m'];assert np.array_equal(obs,f['observed'])
 assert np.array_equal(a[obs],observations[obs]) and np.isnan(observations[~obs]).all() and np.isfinite(a).all()
 forbidden={str(Path(c['truth']).resolve()),str(Path(c['source_grid']).resolve())};assert not forbidden.intersection(r['opened_numeric_inputs']) and r['selected_guidance']['reference_id']!=c['id']
 test=hidden&valid;diff=a-z;gsafe=ndimage.binary_erosion(valid,np.ones((3,3),bool))&test;g0=np.array(np.gradient(z,25.));g1=np.array(np.gradient(a,25.));bands=[]
 for lo,hi in ((150,300),(300,600),(600,1200)):
  sig0,sig1=lo/100.,hi/100.;radius=int(4*sig1+.5);safe=ndimage.minimum_filter(valid.astype('u1'),size=2*radius+1,mode='constant',cval=0).astype(bool)&test;inside=ndimage.minimum_filter(test.astype('u1'),size=2*radius+1,mode='constant',cval=0).astype(bool)
  b0=ndimage.gaussian_filter(z,sig0)-ndimage.gaussian_filter(z,sig1);b1=ndimage.gaussian_filter(a,sig0)-ndimage.gaussian_filter(a,sig1)
  bands.append(dict(wavelength_m=[lo,hi],known_ground_supported_hidden_centres=int(safe.sum()),support_entirely_inside_gap_cells=int(inside.sum()),source_std_m=float(b0[safe].std()) if safe.any() else None,candidate_std_m=float(b1[safe].std()) if safe.any() else None,correlation=float(np.corrcoef(b0[safe],b1[safe])[0,1]) if safe.sum()>1 else None,warning='Neighbourhoods may include fixed surrounding ground; not an isolated gap-only band proof.'))
 metric={k:np.full(z.shape,val,np.float32) for k,val in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()};raw0=S.raw_drainage_transfer(z,valid,metric);raw1=S.raw_drainage_transfer(a,valid,metric);p0=(raw0['receivers']<0)&test&~raw0['edge'];p1=(raw1['receivers']<0)&test&~raw1['edge']
 yy,xx=course.T;good=valid[yy,xx];interior=hidden[yy,xx]&good;drop0=z[yy[:-1],xx[:-1]]-z[yy[1:],xx[1:]];drop1=a[yy[:-1],xx[:-1]]-a[yy[1:],xx[1:]];links=good[:-1]&good[1:]&(interior[:-1]|interior[1:])
 row=dict(id=c['id'],payload=r['payload'],payload_sha256=r['payload_sha256'],truth_sha256=c['truth_sha256'],known_hidden_cells=int(test.sum()),unknown_hidden_cells=int((hidden&~valid).sum()),other_unknown_cells=int((~obs&~hidden).sum()),observed_exact=True,target_truth_excluded=True,guidance=r['selected_guidance'],height_rmse_m=float(np.sqrt(np.mean(diff[test]**2))),height_mean_error_m=float(diff[test].mean()),height_max_abs_error_m=float(abs(diff[test]).max()),source_hidden_relief_p95_p05_m=float(np.ptp(np.percentile(z[test],[5,95]))),candidate_hidden_relief_p95_p05_m=float(np.ptp(np.percentile(a[test],[5,95]))),gradient_support_cells=int(gsafe.sum()),source_gradient_rms=float(np.sqrt(np.mean(g0[:,gsafe]**2))),candidate_gradient_rms=float(np.sqrt(np.mean(g1[:,gsafe]**2))),gradient_error_rms=float(np.sqrt(np.mean((g1[:,gsafe]-g0[:,gsafe])**2))),bands=bands,source_raw_gap_pits=int(p0.sum()),candidate_raw_gap_pits=int(p1.sum()),new_raw_gap_pit_locations=int((p1&~p0).sum()),measured_course_links_tested=int(links.sum()),source_course_uphill_links=int(np.sum((drop0<0)&links)),candidate_course_uphill_links=int(np.sum((drop1<0)&links)),maximum_course_uphill_step_m=float(max(0.,-drop1[links].min())) if links.any() else None,drainage_scope='Raw finite crop, water/unknown terrain excluded in both cases. New pits/course mismatches are diagnostics, not proof of full catchment connectivity.')
 rows.append(row)
report=dict(status='INDEPENDENT_GAP_RECONSTRUCTION_DIAGNOSTIC_NOT_ACCEPTANCE',references=rows,physical_steps=0,terrain_attempts=0,layouts=0,limitations=['Hidden truth used only after candidate selection and reconstruction finished.','Exact Earth recovery is not expected; displaced valleys still require natural connected drainage and subclass morphology.','Known ground alone is scored. Unknown water-covered terrain is never ground truth.','No all-landscape fidelity average; all error/relief statistics concern the hidden known-ground subset.'])
with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps([{k:r[k] for k in ('id','height_rmse_m','height_max_abs_error_m','source_raw_gap_pits','candidate_raw_gap_pits','candidate_course_uphill_links')} for r in rows],indent=2))
