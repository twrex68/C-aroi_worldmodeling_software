"""Carry the exact full-suite pass and read back the new floor certificates."""
import argparse,hashlib,json,subprocess,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
try:
    import numpy as np
    from world_model.district_descriptors_v5 import generated_metric_summary
    source=D.parent/'cg14/TEST_INPUTS.json';inputs=read(source)
    current=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*inputs['pathspecs']],cwd=a.root).decode('utf-8').strip('\0').split('\0')))
    assert current==[v['path'] for v in inputs['files']]
    for row in inputs['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    attpath=a.root/'ChatGPT/world_model/attestations/20261114_cg14_local.json';att=read(attpath)
    assert att['passed'] and att['tests_run']==443 and not att['skips'] and att['full_suite_rerun']
    for row in att['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    report=read(D/'diagnose_r1/out/REPORT.json');v=read(D/'verify_r2/out/VERIFY.json');floor=read(D/'diagnose_r2/out/REPORT.json')
    assert report['passed'] and v['passed'] and floor['passed'] and all(report['replay_fields_exact'].values())
    assert v['source_report_sha256']==floor['source_report_sha256']==sha(D/'diagnose_r1/out/REPORT.json')
    assert v['source_arrays_sha256']==floor['source_arrays_sha256']==sha(D/'diagnose_r1/out/ARRAYS.npz')
    assert v['bound_sources_sha256']==sha(D/'verify_r2/out/BOUND_SOURCES.npz') and floor['floors_sha256']==sha(D/'diagnose_r2/out/FLOORS.npz')
    with np.load(D.parent/'cg14/probe_r3/out/FIELDS.npz',allow_pickle=False) as f:stored={k:f[k] for k in f.files}
    with np.load(D/'diagnose_r1/out/ARRAYS.npz',allow_pickle=False) as f:stages={k:f[k] for k in f.files}
    cfg=read(D.parent/'bf14/baseline_r1/out/CONFIG.json');shape=stored['height_m'].shape;mask=stored['measurement_mask'];fixed=stored['authored_fixed']|stored['context_fixed']
    with np.load(D/'diagnose_r2/out/FLOORS.npz',allow_pickle=False) as f:
        assert len(f.files)==16;verified=[]
        for prefix,origin in [('init',stored['baseline_m']),('cut',stored['initial_m'])]:
            for box in ('physical','error'):
                name=prefix+'_'+box;z=f[name+'_floor'];r=f[name+'_receiver'].ravel();drop=f[name+'_drop'].ravel();clipped=f[name+'_diagnostic_clip']
                assert all(v.shape==shape and np.isfinite(v).all() for v in (z,clipped,f[name+'_drop']))
                assert np.array_equal(z[fixed],origin[fixed]) and np.array_equal(r<0,stored['outlets'].ravel())
                ids=np.flatnonzero(r>=0);assert np.all(z.ravel()[ids].astype(float)-z.ravel()[r[ids]]>=drop[ids])
                assert np.array_equal(clipped,np.clip(stages[prefix+'_target'],z,stages[prefix+'_'+box+'_upper']))
                row=floor['all_path_lower_bounds'][prefix][box]
                assert int(np.count_nonzero(mask&(stages[prefix+'_target']<z)))==row['request_below_all_path_floor_core']
                assert generated_metric_summary(clipped,mask,cfg['frame'])==row['pointwise_floor_clipped_measurements']
                assert generated_metric_summary(z,mask,cfg['frame'])==row['floor_measurements']
                verified.append(name)
    result=dict(passed=True,tests_passed=443,skips=0,full_suite_rerun=False,input_files=len(current),all_hashes_match=True,file_set_unchanged=True,
        source_identity=dict(path=source.relative_to(a.root).as_posix(),sha256=sha(source)),carried_attestation=dict(path=attpath.relative_to(a.root).as_posix(),sha256=sha(attpath)),
        verification_sha256=sha(D/'verify_r2/out/VERIFY.json'),floor_report_sha256=sha(D/'diagnose_r2/out/REPORT.json'),floor_certificates_read_back=verified,
        scientific_acceptance=False)
    (a.out/'IDENTITY.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
