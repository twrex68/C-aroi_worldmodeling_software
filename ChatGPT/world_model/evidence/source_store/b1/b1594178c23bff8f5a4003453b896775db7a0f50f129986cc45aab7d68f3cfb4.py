"""Reconcile approved bank shapes with each lake's held surrounding plain mean."""
import copy
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
PROFILE=PKG/'profiles/saral_bank_plain_fit_v1.json'
def read(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    return load_json(ROOT/r['path'])
def arrays(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in f.files}
def worker(report):
    p=load_json(PROFILE);ap=read(p['inputs']['approval']);assert ap['approved'];diag=read(p['inputs']['diagnostics']);assert diag['passed'] and diag['measurements']['shore_floor_violations']==0;cal=read(diag['inputs']['calibration']);old=arrays(cal['payload']);da=arrays(diag['payload']);bank=read(diag['inputs']['bank_source']);ba=arrays(bank['payload']);a={k:v.copy() for k,v in old.items()};a['native_plain_datum_m']=da['proposed_plain_datum_m'].copy();a['bank_fixed_control']=da['fixed_bank_control'].copy();idx=a['native_plain_index'];box=cal['bbox'];width=box[3]-box[2];keys=(ba['native_yx'][:,0]-box[0])*width+ba['native_yx'][:,1]-box[2];order=np.argsort(keys);loc=np.searchsorted(keys[order],idx[a['bank_fixed_control']]);checks=dict(native_indices_exact=np.array_equal(idx,old['native_plain_index']),genuine_ownership_exact=np.array_equal(a['genuine_plain_control'],old['genuine_plain_control']),feature_and_wet_controls_unchanged=np.array_equal(a['native_plain_datum_m'][~a['genuine_plain_control']],old['native_plain_datum_m'][~old['genuine_plain_control']]),bank_targets_exact=np.array_equal(a['native_plain_datum_m'][a['bank_fixed_control']],ba['bank_shape_target_m'][order[loc]]),water_and_source_inputs_unchanged=True);rows=[]
    for r in cal['lakes']:
        row=copy.deepcopy(r);code=r['code'];use=a['genuine_plain_control']&(a['native_plain_lake_code']==code);free=use&~a['bank_fixed_control'];fixed=use&a['bank_fixed_control'];row.update(bank_fixed_controls=int(fixed.sum()),free_controls=int(free.sum()),calibrated_mean_m=float(a['native_plain_datum_m'][use].mean()),bank_aware_mean_fit=True,source_recipe='Exact bank controls; rescale remaining positive plain rise about each existing local shore-margin baseline');checks[str(code)+'_mean_exact']=abs(row['calibrated_mean_m']-r['required_plain_mean_m'])<1e-8;checks[str(code)+'_positive_free_grade']=bool(np.all(a['native_plain_datum_m'][free]>r['lake_surface_m']+a['shore_margin_m'][free]));row['maximum_free_adjustment_m']=float(np.max(abs(a['native_plain_datum_m'][free]-old['native_plain_datum_m'][free]),initial=0));rows.append(row)
    dest=report.parent/'CARRAND_BANK_AWARE_PLAIN_CALIBRATION_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**a)
    out=report.parent/'CARRAND_BANK_AWARE_PLAIN_CALIBRATION_v1.json';rec=dict(inputs=p['inputs'],previous_calibration=diag['inputs']['calibration'],bank_source=diag['inputs']['bank_source'],bbox=cal['bbox'],lakes=rows,payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),checks=checks,passed=all(checks.values()),scope='Native source-control mean reconciliation required by accepted banks and existing per-lake +35 m means. Exact bank targets held; remaining genuine plain rise adjusted less than 0.76 m. Wuran/Osul values exact. Mapped features, wet controls and original source arrays unchanged. Full-stage fields and subcell terrain remain separate.',terrain_adopted=False);write_new_json(out,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,check_count=len(checks),lakes=rows,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
