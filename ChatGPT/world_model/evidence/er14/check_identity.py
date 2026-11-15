"""Bind completed refusal checks and unchanged full-suite identities."""
import argparse,hashlib,json,subprocess,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    v=read(D/'verify_r1/out/VERIFY.json');assert v['passed'] and v['no_selected_pair']
    assert sha(D/'probe_r1/out/REPORT.json')==v['report_sha256'] and sha(D/'probe_r1/out/PROPOSALS.npz')==v['arrays_sha256']
    tiny=read(D/'focused_r1/out/TESTS.json');assert tiny['passed'] and tiny['prototype_sha256']==sha(D/'error_paths.py')==v['prototype_sha256']
    assert tiny['joint_sha256']==sha(D.parent/'jt14/joint.py') and sha(D/'focused_r1/out/TINY.npz')==tiny['arrays_sha256']
    assert tiny['enumerated_fields']==3000 and len(tiny['cases'])==48 and tiny['feasible_nulls']==24
    with np.load(D/'focused_r1/out/TINY.npz',allow_pickle=False) as f:
        readback_arrays=sum(1 for k in f.files if f[k].size)
    source=D.parent/'cg14/TEST_INPUTS.json';identity=read(source)
    actual=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*identity['pathspecs']],cwd=a.root).decode('utf-8').strip('\0').split('\0')))
    assert actual==[v['path'] for v in identity['files']]
    for row in identity['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    attpath=a.root/'ChatGPT/world_model/attestations/20261114_cg14_local.json';att=read(attpath)
    assert att['passed'] and att['tests_run']==443 and not att['skips'] and att['full_suite_rerun']
    for row in att['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    save(a.out/'IDENTITY.json',dict(passed=True,tests_passed=443,skips=0,full_suite_rerun=False,input_files=len(actual),all_hashes_match=True,file_set_unchanged=True,
        source_identity=dict(path=source.relative_to(a.root).as_posix(),sha256=sha(source)),carried_attestation=dict(path=attpath.relative_to(a.root).as_posix(),sha256=sha(attpath)),
        verification_sha256=sha(D/'verify_r1/out/VERIFY.json'),focused_sha256=sha(D/'focused_r1/out/TESTS.json'),tiny_arrays_readback=readback_arrays,
        no_selected_pair=True,scientific_acceptance=False,production_adoption=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
