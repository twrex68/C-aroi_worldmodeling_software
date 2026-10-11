"""Resolve native bank mean gates against the verified four-lake calibration."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run

PROFILE=PKG/'profiles/saral_native_bank_source_v2.json'

def read(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    return load_json(ROOT/r['path'])

def arrays(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in f.files}

def worker(report):
    p=load_json(PROFILE);old=read(p['inputs']['bank_source']);cal=read(p['inputs']['calibration']);assert old['passed'] and cal['passed'];a=arrays(old['payload']);b=arrays(cal['payload']);held=a['bank_mean_held'];box=cal['bbox'];width=box[3]-box[2];keys=(a['native_yx'][held,0]-box[0])*width+a['native_yx'][held,1]-box[2];index=b['native_plain_index'];order=np.argsort(index);loc=order[np.searchsorted(index[order],keys)]
    checks=dict(held_indices_match=bool(np.array_equal(index[loc],keys)),held_are_fixed_calibration_controls=bool(np.all(b['bank_fixed_control'][loc])),held_targets_exact=bool(np.array_equal(b['native_plain_datum_m'][loc],a['bank_shape_target_m'][held])),mapped_features_not_held=not bool(np.any(held&a['bank_requires_feature_fit'])))
    a['bank_target_m'][held]=b['native_plain_datum_m'][loc];a['bank_requires_mean_fit'][held]=False;a['bank_mean_fit_resolved']=held.copy()
    plain=(a['bank_source_kind']==1)|(a['bank_source_kind']==3)
    checks['all_plain_bank_targets_exact']=bool(np.array_equal(a['bank_target_m'][plain],a['bank_shape_target_m'][plain]))
    checks['feature_gates_retained']=bool(np.all(a['bank_requires_feature_fit'][~plain]) and np.isnan(a['bank_target_m'][~plain]).all())
    checks['no_unresolved_native_mean_gates']=not bool(a['bank_requires_mean_fit'].any())
    for r in cal['lakes']:
        use=b['genuine_plain_control']&(b['native_plain_lake_code']==r['code']);checks[str(r['code'])+'_mean_preserved']=abs(float(b['native_plain_datum_m'][use].mean())-r['required_plain_mean_m'])<1e-8
    dest=report.parent/'SARAL_NATIVE_BANK_SOURCE_v2.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**a)
    out=report.parent/'SARAL_NATIVE_BANK_SOURCE_v2.json';rec=dict(inputs=p['inputs'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),checks=checks,passed=all(checks.values()),measurements=dict(**old['measurements'],resolved_held_native_mean_controls=int(held.sum()),unresolved_native_mean_controls=0,pending_native_feature_fits=int(a['bank_requires_feature_fit'].sum())),scope='Native source controls: exact approved banks and reconciled lake-plain means. Feature fits remain blocked pending local-relief review. Reader v8 still reports analytic mean gates; this native pack resolves them with calibration v2. Original terrain untouched; whole-stage source generation and continuous/subcell mean fitting remain pending.',terrain_adopted=False)
    write_new_json(out,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,check_count=len(checks),measurements=rec['measurements'],control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
