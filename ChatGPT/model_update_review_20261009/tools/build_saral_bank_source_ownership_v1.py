"""Compact, explicit source ownership for the approved bank consumer."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
PROFILE=PKG/'profiles/saral_bank_source_ownership_v1.json'
def read(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    return load_json(ROOT/r['path'])
def arrays(r,keys):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in keys}
def worker(report):
    p=load_json(PROFILE);assert read(p['inputs']['approval'])['approved'];own=read(p['inputs']['ownership']);comp=read(own['inputs']['components']);a=arrays(own['payload'],['generated_feature_except_pass_cols','class12_plain_candidate']);b=arrays(comp['payload'],['cls','source_protect']);old=arrays(p['inputs']['historical_locator'],['water_feature_id'])['water_feature_id'];cal=read(p['inputs']['calibration']);q=arrays(cal['payload'],['native_plain_index','genuine_plain_control']);shape=b['cls'].shape;code=np.zeros(shape,np.uint8);code[a['class12_plain_candidate']]=1;code[a['generated_feature_except_pass_cols']]=2;retired=(b['cls']==3)&(old==6);code[retired]=3;code[b['source_protect']]|=8;held=np.zeros(shape,bool);held.ravel()[q['native_plain_index'][q['genuine_plain_control']]]=True;code[held]|=16
    checks=dict(feature_identity_exact=np.array_equal((code&7)==2,a['generated_feature_except_pass_cols']),plain_identity_exact=np.array_equal((code&7)==1,a['class12_plain_candidate']),retired_identity_exact=np.array_equal((code&7)==3,retired),protected_identity_exact=np.array_equal((code&8)>0,b['source_protect']),held_controls_exact=int(held.sum())==int(q['genuine_plain_control'].sum()),registration_exact=own['bbox']==cal['bbox'])
    dest=report.parent/'SARAL_BANK_SOURCE_OWNERSHIP_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,source_code=code,native_bbox=np.array(own['bbox']))
    out=report.parent/'SARAL_BANK_SOURCE_OWNERSHIP_v1.json';rec=dict(inputs=p['inputs'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),bbox=own['bbox'],codes={'kind_bits_0_2':{'0':'unclassified; refuse bank source application','1':'source plain','2':'mapped generated relief','3':'historical class-3 inside retired Saral locator'},'bit_3':'original source protection; never globally cleared','bit_4':'genuine held lake-plain control; require mean fit'},checks=checks,passed=all(checks.values()),source_arrays_modified=False);write_new_json(out,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
