"""Verify this delivery's identities, retained assets and bounded job outcomes."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[3];E=R/'ChatGPT/world_model/evidence';P=R/'ChatGPT/world_model/profiles'


def read(p):return json.loads(p.read_bytes().decode('utf-8'))
cache={}


def identity(p):
    p=p.resolve()
    if p not in cache:
        h=hashlib.sha256()
        with p.open('rb') as f:
            while b:=f.read(1048576):h.update(b)
        cache[p]=dict(sha256=h.hexdigest(),bytes=p.stat().st_size)
    return cache[p]


def ref(p):return dict(path=p.relative_to(R).as_posix(),**identity(p))


def refs(o):
    if isinstance(o,dict):
        if isinstance(o.get('path'),str) and isinstance(o.get('sha256'),str):yield o
        for value in o.values():yield from refs(value)
    elif isinstance(o,list):
        for value in o:yield from refs(value)


jobs=['carrand_estuary_join_v1','carrand_estuary_transition_v1','carrand_estuary_transition_v2','carrand_estuary_transition_v3','carrand_estuary_transition_v4','carrand_estuary_transition_verified_v1']
policy=read(P/'bounded_host_policy_v1.json')['limits'];rows=[]
for name in jobs:
    path=E/(name+'.json');j=read(path)
    assert j['passed']==(name not in jobs[1:3]),name
    assert j['limits']==policy and j['reason'] is None and j['changed']==[]
    assert j['accounting']['active_processes']==0 and j['accounting']['reported_peak_job_memory_bytes']<=policy['memory_bytes']
    if name==jobs[1]:assert j['exit_code']==0 and j['result']['checks']['all_new_beds_below_mean_sea'] is False
    if name==jobs[2]:assert j['exit_code']==1 and 'zero-size array' in j['result']['error']
    for r in j['identities']:assert identity(R/r['path'])['sha256']==r['sha256'],r['path']
    rows.append(dict(name=name,passed=j['passed'],receipt=ref(path),seconds=j['seconds'],peak_job_memory_bytes=j['accounting']['reported_peak_job_memory_bytes']))
before=read(E/'carrand_data_preservation_v1.json');after=read(E/'carrand_data_preservation_v2.json')
assert before['passed'] and after['passed'] and not after['failures']
previous={a['path']:a for a in before['assets']};current={a['path']:a for a in after['assets']}
for path,a in previous.items():assert (current[path]['sha256'],current[path]['bytes'])==(a['sha256'],a['bytes'])
for a in after['assets']+after['original_inputs']:assert identity(R/a['path'])=={k:a[k] for k in ('sha256','bytes')},a['path']
approval=read(P/'carrand_estuary_bed_approval_v1.json');contract=read(P/'carrand_system_contract_v54.json')
assert approval['approved'] and approval['author_reply']=='approved on channel design'
assert contract['estuary_bed_design']['approved'] and contract['pending_visual_decision']['id']=='carrand_estuary_transition_v1'
untracked=subprocess.check_output(['git','ls-files','--others','--exclude-standard','-z'],cwd=R).decode('utf-8').split('\0')
exclude={'ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md','consulting - claude/README.md'}
files=[p for p in untracked if p and p not in exclude and (p.startswith('ChatGPT/model_update_review_20261009/tools/') or p.startswith('ChatGPT/world_model/')) and Path(p).suffix in ('.py','.json')]
files+=['AUTHOR_DECISIONS_2026-10-10_WORLD_MODEL.md']+['ChatGPT/world_model/'+n for n in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')]
old={(r['path'],r['sha256']) for r in refs(read(P/'carrand_system_contract_v52.json'))};checked=0
for rel in files:
    path=R/rel
    if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8'),filename=rel)
    elif path.suffix=='.json':
        for r in refs(read(path)):
            if (r['path'],r['sha256']) in old:continue
            target=Path(r['path']);target=target if target.is_absolute() else R/target
            if not target.exists():target=path.parent/r['path']
            assert identity(target)['sha256']==r['sha256'],(rel,r['path'])
            if 'bytes' in r:assert identity(target)['bytes']==r['bytes']
            checked+=1
out=E/'carrand_preservation_transition_delivery_v1.json'
value=dict(schema='carrand-preservation-transition-delivery-v1',passed=True,
    scope='Author retention requirement and main-estuary approval recorded. All saved pilot assets verified. Local joining-bed v4 is independently checked and pending author review; full terrain/hydrology unfinished.',
    contract=ref(P/'carrand_system_contract_v54.json'),approval=ref(P/'carrand_estuary_bed_approval_v1.json'),retention_policy=ref(P/'carrand_data_retention_v1.json'),preservation=ref(E/'carrand_data_preservation_v2.json'),
    prior_assets_unchanged=len(previous),current_assets_reverified=len(current),jobs=rows,bound_references_checked=checked,
    maximum_job_seconds=max(r['seconds'] for r in rows),maximum_job_memory_bytes=max(r['peak_job_memory_bytes'] for r in rows),
    pending_visual_decision=contract['pending_visual_decision'],staged_files=sorted(set(files+[out.relative_to(R).as_posix()])),unrelated_files_preserved=sorted(exclude),independent_backup_verified=False)
with out.open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
subprocess.run(['git','add','--',*value['staged_files']],cwd=R,check=True)
print(json.dumps(dict(passed=True,jobs=len(rows),assets=len(current),prior_unchanged=len(previous),bound_references_checked=checked,staged_paths=len(value['staged_files']),max_memory_mib=value['maximum_job_memory_bytes']/1048576,max_seconds=value['maximum_job_seconds'])))
