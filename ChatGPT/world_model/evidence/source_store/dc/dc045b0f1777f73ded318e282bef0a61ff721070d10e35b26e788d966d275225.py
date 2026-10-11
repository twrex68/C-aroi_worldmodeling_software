"""Apply the reviewed mountain-margin cut controls and retain every other field."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
PROFILE=PKG/'profiles/saral_feature_cut_adoption_v2.json'

def read(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];return load_json(ROOT/r['path'])
def arrays(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in f.files}
def worker(report):
    p=load_json(PROFILE);ap=read(p['inputs']['approval']);assert ap['approved'];c=read(p['inputs']['native_bank']);d=read(p['inputs']['diagnostics']);old=arrays(c['payload']);da=arrays(d['payload']);a={k:v.copy() for k,v in old.items()};feature=a['bank_requires_feature_fit'].copy();checks=dict(registration_exact=np.array_equal(a['native_yx'],da['native_yx']),feature_identity_exact=np.array_equal(feature,da['source_feature']))
    a['bank_target_m'][feature]=da['proposed_feature_join_m'][feature];a['bank_requires_feature_fit'][feature]=False;a['bank_feature_fit_applied']=feature.copy()
    for k,v in old.items():
        use=~feature if k in ('bank_target_m','bank_requires_feature_fit') else np.ones(len(feature),bool)
        checks[k+'_unaffected_exact']=bool(np.array_equal(a[k][use],v[use],equal_nan=True))
    checks['accepted_cut_targets_exact']=bool(np.array_equal(a['bank_target_m'][feature],da['proposed_feature_join_m'][feature]));checks['all_native_targets_finite']=bool(np.isfinite(a['bank_target_m']).all());checks['no_remaining_native_feature_or_mean_gate']=not bool(a['bank_requires_feature_fit'].any() or a['bank_requires_mean_fit'].any())
    out=report.parent/'SARAL_NATIVE_BANK_SOURCE_v4.npz'
    with out.open('xb') as f:np.savez_compressed(f,**a)
    record=report.parent/'SARAL_NATIVE_BANK_SOURCE_v4.json';rec=dict(inputs=p['inputs'],payload=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),checks=checks,passed=all(checks.values()),feature_cut_controls_applied=int(feature.sum()),dry_bank_controls=len(feature),approved=True,terrain_adopted=False,scope='Approved source-reference cuts applied at all 637 mapped native bank controls. Other controls and reconciled means exact. Broader surrounding valley grading follows under the new author direction; complete fresh terrain stages and hydraulics remain separate.')
    write_new_json(record,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,control=dict(path=record.relative_to(ROOT).as_posix(),**file_identity(record)),feature_cut_controls_applied=int(feature.sum())))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
