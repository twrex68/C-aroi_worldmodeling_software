"""Carry the exact prior full-suite pass only under unchanged source identities."""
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
    assert current==[v['path'] for v in inputs['files']], 'Changed complete input file set'
    for row in inputs['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    att_path=a.root/'ChatGPT/world_model/attestations/20261114_pg14_local.json';att=read(att_path)
    assert att['passed'] and att['tests_run']==435 and not att['skips'] and att['full_suite_rerun']
    for row in att['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    assert sha(source)==att['source_identity']['sha256']
    reports=[]
    for job in ('baseline_r1','compare_r1'):
        folder=D/job/'out';report=read(folder/'REPORT.json')
        assert report['passed'] and sha(folder/'FIELDS.npz')==report['fields_sha256']
        assert sha(folder/'SECTIONS.json')==report['sections_sha256']
        reports.append(dict(path=(folder/'REPORT.json').relative_to(a.root).as_posix(),sha256=sha(folder/'REPORT.json')))
    verify=read(D/'verify_r2/out/VERIFY.json');assert verify['passed']
    result=dict(passed=True,full_suite_rerun=False,tests_passed=435,skips=0,
        input_files=len(current),file_set_unchanged=True,all_hashes_match=True,
        source_identity=dict(path=source.relative_to(a.root).as_posix(),sha256=sha(source)),
        carried_attestation=dict(path=att_path.relative_to(a.root).as_posix(),sha256=sha(att_path)),
        independent_verification=dict(path=(D/'verify_r2/out/VERIFY.json').relative_to(a.root).as_posix(),sha256=sha(D/'verify_r2/out/VERIFY.json')),
        comparison_reports=reports,scientific_acceptance=False,hosted_ci_used=False)
    (a.out/'IDENTITY.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
