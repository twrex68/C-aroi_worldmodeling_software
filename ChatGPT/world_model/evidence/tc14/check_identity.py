"""Check exact full-suite applicability and bind the fresh diagnostic readback."""
import argparse,hashlib,json,subprocess,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
try:
    source=D.parent/'pg14/TEST_INPUTS.json';inputs=read(source)
    current=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*inputs['pathspecs']],cwd=a.root).decode('utf-8').strip('\0').split('\0')))
    assert current==[v['path'] for v in inputs['files']]
    for row in inputs['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    attpath=a.root/'ChatGPT/world_model/attestations/20261114_pg14_local.json';att=read(attpath)
    assert att['passed'] and att['tests_run']==435 and not att['skips'] and att['full_suite_rerun']
    for row in att['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    verify=read(D/'verify_r1/out/VERIFY.json');assert verify['passed']
    for key,name in [('source_report_sha256','REPORT.json'),('source_arrays_sha256','ARRAYS.npz'),('source_chains_sha256','CHAINS.json')]:
        assert sha(D/'diagnose_r1/out'/name)==verify[key]
    assert sha(D/'verify_r1/out/SENSITIVITY.npz')==verify['sensitivity_sha256']
    result=dict(passed=True,tests_passed=435,skips=0,full_suite_rerun=False,input_files=len(current),
        all_hashes_match=True,file_set_unchanged=True,source_identity=dict(path=source.relative_to(a.root).as_posix(),sha256=sha(source)),
        carried_attestation=dict(path=attpath.relative_to(a.root).as_posix(),sha256=sha(attpath)),
        verification_sha256=sha(D/'verify_r1/out/VERIFY.json'),scientific_acceptance=False)
    (a.out/'IDENTITY.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
