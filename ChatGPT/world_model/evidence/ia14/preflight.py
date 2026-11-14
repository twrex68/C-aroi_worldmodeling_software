"""Check frozen inputs and publication status without constructing terrain."""
import argparse,hashlib,json,os,runpy,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
try:
    runpy.run_path(str(D/'check_test_scope.py'))
    continuation=read(D/'CONTINUATION.json')
    for key in ('plan','reused_layout_approval'):
        row=continuation[key];assert sha(a.root/row['path'])==row['sha256']
    prior=D.parent/'il14';diag=read(prior/'publication_r2/out/DIAGNOSIS.json')
    blob=a.root/diag['blob_relative_path'];alias=a.root/diag['staging_relative_path']
    assert os.path.samefile(blob,alias) and blob.stat().st_size==diag['unique_payload_bytes']
    assert sha(blob)==diag['blob_sha256']
    assert not (prior/'candidate_r1/out/REPORT.json').exists()
    assert not list((prior/'candidate_r1/out/journal').glob('commit-*.json'))
    profile=read(prior/'preflight_r1/out/PROFILE.json')
    for rel,digest in profile['code'].items():assert sha(a.root/rel)==digest,rel
    for row in profile['authority'].values():assert sha(a.root/row['path'])==row['sha256']
    ctl=read(D/'CONTROL.json')
    assert sha(a.root/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
    report=dict(passed=True,blob_sha256=diag['blob_sha256'],profile_sha256=sha(prior/'preflight_r1/out/PROFILE.json'),
        same_file_identity=True,committed_checkpoint=False,production_report_available=False,
        all_10948_inputs_and_file_set_match=True,terrain_generated=False)
    (a.out/'PREFLIGHT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
