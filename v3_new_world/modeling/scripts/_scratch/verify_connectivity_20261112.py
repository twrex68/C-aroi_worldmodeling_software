"""Independent saved-surface and routing oracle, never calls the carver.
REUSE CHECK: checkpoint identity format and published descriptor definitions;
direct window/segment arithmetic replaces producer filters and routing helpers.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

R=Path(__file__).resolve().parents[4]
B=R/'ChatGPT/world_model/evidence/LP_R04_20261025/dcr12'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
a.out.mkdir(parents=True,exist_ok=False)
candidate=B/'candidate_r6/out';record=read(candidate/'journal/commit-000001.json');state=read(candidate/'REPORT.json')
assert record['state']==state
blob=candidate/'journal'/record['blob']['path'];assert sha(blob)==record['blob']['sha256']
assert blob.stat().st_size==record['blob']['bytes']
profile=read(B/'prepare_r6/out/PROFILE.json');assert state['profile']==profile
for rel,h in profile['code'].items():assert sha(R/rel)==h,rel
for item in profile['inputs'].values():assert sha(R/item['path'])==item['sha256']
with np.load(blob,allow_pickle=False) as f:arr={k:f[k] for k in f.files}
with np.load(R/profile['inputs']['terrain']['path'],allow_pickle=False) as f:
    for k in f.files:np.testing.assert_array_equal(arr['baseline_m' if k=='height_m' else k],f[k])
z=arr['height_m'];fixed=arr['authored_fixed']|arr['context_fixed'];outlets=arr['outlets'];mask=arr['measurement_mask']
assert z.dtype==np.float32 and z.shape==(256,256) and np.isfinite(z).all()
for k in ('height_m','initial_m','carved_m'):np.testing.assert_array_equal(arr[k][fixed],arr['baseline_m'][fixed])
delta=z.astype(float)-arr['carved_m'];np.testing.assert_array_equal(delta,arr['conditioning_delta_m'])
g=state['generation'];assert g['maximum_conditioning_raise_m']==float(delta.max())
assert g['conditioning_cells']==int(np.count_nonzero(delta))
assert abs(g['conditioning_volume_m3']-float(delta.sum()*2500))<1e-6
rec=arr['receiver'].ravel();height=z.ravel();n=z.size;ny,nx=z.shape
assert ((rec>=-1)&(rec<n)).all()
linked=rec>=0;assert (height[linked]>height[rec[linked]]).all()
# Independent vectorized 8-neighbor maximum-drop oracle, including raw pits.
best=np.zeros(z.shape);actual=np.zeros(z.shape)
yy,xx=np.indices(z.shape)
for dy in (-1,0,1):
    for dx in (-1,0,1):
        if not (dy or dx):continue
        sy=slice(max(0,-dy),min(ny,ny-dy));sx=slice(max(0,-dx),min(nx,nx-dx))
        ty=slice(max(0,dy),min(ny,ny+dy));tx=slice(max(0,dx),min(nx,nx+dx))
        slope=(z[sy,sx].astype(float)-z[ty,tx])/(50*np.hypot(dy,dx))
        best[sy,sx]=np.maximum(best[sy,sx],slope)
        chosen=rec.reshape(z.shape)[sy,sx]==((yy[ty,tx]*nx+xx[ty,tx]))
        actual[sy,sx]=np.where(chosen,slope,actual[sy,sx])
np.testing.assert_allclose(actual[~outlets],best[~outlets],rtol=1e-6,atol=1e-8)
pits=np.flatnonzero((rec<0)&~outlets.ravel()); assert len(pits)==g['raw_interior_terminals']
roots=np.full(n,-1,np.int64);roots[outlets.ravel()]=np.flatnonzero(outlets)
for c in np.argsort(height):
    if rec[c]>=0:roots[c]=roots[rec[c]]
assert outlets.ravel()[roots[roots>=0]].all()
for start,end in profile['required_connections']:
    c=start
    for _ in range(n):
        if c==end:break
        c=int(rec[c]);assert c>=0
    else:raise AssertionError('Required path does not arrive')
# Independent complete-window/segment checks on the actual measurement domain.
evidence={}
for phase,key in (('initial','initial_m'),('carved','carved_m'),('final','height_m')):
    h=arr[key].astype(float);d=state['measurements'][phase]
    full=sliding_window_view(mask,(3,3)).all(axis=(-1,-2))
    gx=(h[1:-1,2:]-h[1:-1,:-2])/100;gy=(h[2:,1:-1]-h[:-2,1:-1])/100
    slopes=np.degrees(np.arctan(np.hypot(gx,gy)))[full]
    np.testing.assert_allclose(np.percentile(slopes,[50,90]),[d['slope_p50_deg'],d['slope_p90_deg']],rtol=1e-12)
    windows=[]
    for y in range(10,ny-10,5):
        for x in range(10,nx-10,5):
            sl=np.s_[y-10:y+11,x-10:x+11]
            if mask[sl].all():windows.append(np.ptp(h[sl]))
    assert len(windows)==d['relief_1km_mw_m_centres'] and float(np.median(windows))==d['relief_1km_mw_m']
    iy,ix=np.nonzero(mask);A=np.column_stack((np.ones(iy.size),iy,ix));coef=np.linalg.lstsq(A,h[mask],rcond=None)[0]
    detrended=h-(coef[0]+coef[1]*yy+coef[2]*xx);rms=[];pairs=0
    for lag in (100.,200.,400.,800.,1600.):
        L=int(lag/50);values=[]
        for axis in (0,1):
            complete=sliding_window_view(mask,L+1,axis=axis).all(axis=-1)
            diff=np.diff(np.stack((np.take(detrended,range(detrended.shape[axis]-L),axis=axis),
                np.take(detrended,range(L,detrended.shape[axis]),axis=axis))),axis=0)[0]
            values.append(diff[complete]**2)
        values=np.concatenate(values);published=d['structure_increments'][str(lag)]
        assert len(values)==published['pairs'];pairs+=len(values)
        np.testing.assert_allclose(np.mean(values),published['mean_square_m2'],rtol=1e-12)
        rms.append(np.sqrt(np.mean(values)))
    hurst=float(np.polyfit(np.log([100,200,400,800,1600]),np.log(rms),1)[0])
    assert abs(hurst-d['structure_hurst'])<1e-12
    evidence[phase]=dict(slope_cells=int(slopes.size),complete_1km_windows=len(windows),eligible_segment_pairs=pairs)
local_proof={}
if 'requested_initial_delta_m' in arr:
    original=R/'ChatGPT/world_model/evidence/LP_R04_20261025/dcp12/candidate_r3/out'
    old_entry=read(original/'journal/commit-000001.json');old_blob=original/'journal'/old_entry['blob']['path']
    assert sha(old_blob)==old_entry['blob']['sha256']
    desired=arr['requested_initial_delta_m'];adjustment=arr['initial_bound_adjustment_m']
    with np.load(old_blob,allow_pickle=False) as f:
        np.testing.assert_array_equal((arr['baseline_m'].astype(float)+desired).astype(np.float32),f['initial_m'])
    assert np.all(adjustment>=0) and np.all(adjustment[desired>=0]==0)
    assert np.all(adjustment[desired<0]<=-desired[desired<0])
    perturbation=desired+adjustment
    np.testing.assert_array_equal((arr['baseline_m'].astype(float)+perturbation).astype(np.float32),arr['initial_m'])
    np.testing.assert_allclose(float(np.linalg.norm(perturbation[~fixed])/np.linalg.norm(desired[~fixed])),g['retained_perturbation_rms_ratio'],rtol=1e-13)
    assert float(adjustment.max())==g['maximum_initial_upward_adjustment_m']
    assert float(np.mean(adjustment[~fixed]))==g['mean_initial_upward_adjustment_m']
    local_proof=dict(original_seed_field_reconstructed_exactly=True,positive_requested_excursions_unchanged=True,
        adjustment_nonnegative_and_bounded=True,reported_rms_and_adjustment_verified=True)
report=dict(verification_passed=True,candidate_drainage_pass=bool((roots>=0).all()),cells=n,fixed_cells=int(fixed.sum()),phases=evidence,raw_interior_pits=len(pits),local_initialization=local_proof,
    all_cells_reach_declared_receiving_boundary=bool((roots>=0).all()),unconnected_cells=int(np.sum(roots<0)),pit_neighborhoods=[dict(index=int(c),yx=[int(c//nx),int(c%nx)],heights=z[max(0,c//nx-1):c//nx+2,max(0,c%nx-1):c%nx+2].tolist(),floor=arr['feasibility_floor_m'][max(0,c//nx-1):c//nx+2,max(0,c%nx-1):c%nx+2].tolist()) for c in pits],prescribed_channel_pass=True,
    maximum_conditioning_raise_m=float(delta.max()),conditioning_cells=int(np.count_nonzero(delta)),
    candidate_report_sha256=sha(candidate/'REPORT.json'),checkpoint_blob_sha256=sha(blob),
    source_array_inputs=False,scientific_acceptance=False,novelty_qualified=False,
    limitation='Independent arithmetic verifies implementation; range overlap and routing do not prove district morphology')
assert np.all(delta<=0) and np.max(-delta)<=profile['connectivity']['max_cut_m']
assert np.all(arr['initial_m']>=arr['feasibility_floor_m']) and np.all(arr['carved_m']>=arr['feasibility_floor_m']) and np.all(z>=arr['feasibility_floor_m'])
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report))
