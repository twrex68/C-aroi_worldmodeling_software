"""Resample source support at changed candidate headwater positions."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
PROFILE=PKG/'profiles/saral_headwater_support_v1.json'


def worker(report):
    p=load_json(PROFILE);r=p['inputs']['options'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];c=load_json(ROOT/r['path'])
    composed=load_json(ROOT/c['inputs']['composed']['path']);sr=composed['inputs']['regional_support'];assert file_identity(ROOT/sr['path'])['sha256']==sr['sha256']
    with np.load(ROOT/sr['path'],allow_pickle=False) as f:coarse=f['coarse_plain_datum_m'];origin=f['native_origin_yx']
    r=composed['inputs']['scaffold'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];step=load_json(ROOT/r['path'])['parameters']['coarse_step_native_cells']
    r=c['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:a={k:f[k] for k in f.files}
    results=[];data={};checks={}
    for tag in ['A','B']:
        line=a[tag+'_native_yx'];support=map_coordinates(coarse,[(line[:,0]-origin[0])/step,(line[:,1]-origin[1])/step],order=1,mode='nearest').astype(float);old=a[tag+'_regional_support_m'];water=a[tag+'_water_m'];diff=support-old
        data[tag+'_regional_support_m']=support;row=dict(id=tag,vertices=len(line),maximum_support_metadata_change_m=float(np.max(abs(diff))),head_actual_coarse_support_m=float(support[0]),head_water_m=float(water[0]),minimum_support_above_reference_water_m=float(np.min(support-water)),vertices_water_above_support=int(np.count_nonzero(water>support)))
        results.append(row);checks[tag+'_finite_support']=bool(np.isfinite(support).all());checks[tag+'_no_reference_water_above_coarse_support']=row['vertices_water_above_support']==0
    dest=report.parent/'SARAL_HEADWATER_SUPPORT_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**data)
    out=report.parent/'SARAL_HEADWATER_SUPPORT_v1.json';rec=dict(inputs=p['inputs'],regional_support=sr,payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),alternatives=results,checks=checks,integration_requirement='Use these resampled regional_support_m arrays when adopting either geometry option. The geometry-study payload retained old/interpolated support metadata; do not treat that metadata as a measurement at shifted positions.',scope='Coarse source-datum metadata only; does not validate final dry banks, a drainage divide, feature relief or finished terrain.',approved=False,terrain_adopted=False)
    write_new_json(out,rec);write_new_json(report,dict(passed=all(checks.values()),checks=checks,alternatives=results,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
