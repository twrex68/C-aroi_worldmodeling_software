"""Adopt only the explicitly selected, saved wider head shoulder."""
import copy
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
PROFILE=PKG/'profiles/saral_head_land_adoption_v1.json'
def read(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    return load_json(ROOT/r['path'])
def arrays(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in f.files}
def worker(report):
    p=load_json(PROFILE);ap=read(p['inputs']['approval']);assert ap['approved'] and ap['selected_option']=='wide'
    review=read(ap['review']);assert review['control']==ap['options'] and review['plate']==ap['plate'];assert file_identity(ROOT/ap['plate']['path'])['sha256']==ap['plate']['sha256']
    old=read(p['inputs']['tributaries']);rec=copy.deepcopy(old);before=arrays(old['payload']);data={k:v.copy() for k,v in before.items()};opt=read(ap['options']);oa=arrays(opt['payload'])
    row=next(r for r in rec['branches'] if r['id']==ap['branch']);prefix=row['payload_prefix']+'_';key=prefix+'outer_join_km';assert key not in before
    data[key]=oa['wide_override_outer_join_km'].copy();s=data[prefix+'chainage_km'];w=np.clip(1-s/ap['bank_taper_current_chainage_km'],0,1);w=w*w*(3-2*w)
    checks={'selected_saved_override_exact':np.array_equal(data[key],oa['wide_override_outer_join_km']),'documented_taper_exact':np.array_equal(data[key],1+3*w),'after_8km_original_join_exact':bool(np.all(data[key][s>=8]==1)),'head_join_4km':float(data[key][0])==4,'only_one_new_bank_field':set(data)-set(before)=={key},'branch_metadata_exact':rec['branches']==old['branches']}
    for r in rec['branches']:
        pre=r['payload_prefix']+'_';checks[r['id']+'_all_prior_arrays_exact']=all(np.array_equal(v,data[k]) for k,v in before.items() if k.startswith(pre))
    rec.update(schema='saral-tributary-head-land-adoption-v1',inputs=p['inputs'],previous_control=p['inputs']['tributaries'],head_land_approval=p['inputs']['approval'],checks=checks,approved=True,terrain_adopted=False,scope=ap['scope'])
    dest=report.parent/'SARAL_TRIBUTARIES_v3.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**data)
    rec['payload']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest));out=report.parent/'SARAL_TRIBUTARIES_v3.json';write_new_json(out,rec)
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,check_count=len(checks),control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
