"""Carry exact local test inputs forward and bind this separate real evidence."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,runpy,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
runpy.run_path(str(D/'check_test_scope.py'))
prior=R/'ChatGPT/world_model/attestations/20261114_ib14_local.json';att=read(prior)
assert att['passed'] and att['tests_run']==421 and not att['skips']
for row in att['files']:assert sha(R/row['path'])==row['sha256'],row['path']
owners=[(p,read(p)) for p in sorted(D.glob('*_owner.result.json'))]
ctl=read(D/'CONTROL.json');assert len(owners)==len(ctl['jobs'])
assert all(v['accounting']['active_processes']==0 for _,v in owners)
att.update(written_utc=datetime.now(timezone.utc).isoformat(),full_suite_rerun=False,
    carried_forward_from=dict(path=prior.relative_to(R).as_posix(),sha256=sha(prior)),
    source_revision_verified_after_run=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
    no_production_source_changes=True,all_10948_input_identities_and_file_set_match=True,
    new_terrain_attempts=ctl['attempts_started'],new_layouts=ctl['render_jobs_started'],
    real_candidate_failed=read(D/'candidate_r1_owner.result.json')['exit_code']!=0,
    production_acceptance=False,scientific_acceptance=False,
    limits_of_claim=['421-test local pass is carried forward under unchanged exact input identities and file set, not rerun.',
        'New evidence workers independently check saved terrain; the earlier suite did not execute this real candidate.',
        'Numerical verification, reference measures, morphology, novelty and full LP acceptance are separate claims.'])
paths=[]
for pattern in ('*_owner.result.json','preflight_r1/out/*.json','candidate_r1/out/*.json','candidate_r1/out/*.txt',
                'verify_r1/out/*.json','render_r1/out/*.json','VISUAL_REVIEW.json'):
    paths.extend(sorted(D.glob(pattern)))
att['run_evidence_files']=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in paths]
att['run_owned_seconds']=sum(v['elapsed_seconds'] for _,v in owners)
att['run_owners_closed']=len(owners)
out=R/'ChatGPT/world_model/attestations/20261114_il14_local.json';assert not out.exists()
out.write_text(json.dumps(att,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(passed=True,tests_carried=421,skips=0,full_suite_rerun=False,owners=len(owners))))
