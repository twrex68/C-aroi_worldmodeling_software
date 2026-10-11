"""Verify source identities and serialize this integration checkpoint's inventory."""
import ast,hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[3];E=R/'ChatGPT/world_model/evidence';P=R/'ChatGPT/world_model/profiles'
def read(p):return json.loads(p.read_bytes().decode('utf-8'))
cache={}
def identity(p):
    p=p.resolve()
    if p not in cache:
        h=hashlib.sha256()
        with p.open('rb') as f:
            while a:=f.read(1048576):h.update(a)
        cache[p]=dict(sha256=h.hexdigest(),bytes=p.stat().st_size)
    return cache[p]
def ref(p):return dict(path=p.relative_to(R).as_posix(),**identity(p))
jobs=['saral_driver_controls_v1','saral_driver_growth_v1','saral_driver_reference_v1','saral_driver_interrupt_v1','saral_driver_resume_v1']
policy=read(P/'bounded_host_policy_v1.json')['limits'];rows=[];snapshot_count=0
for name in jobs:
    p=E/(name+'.json');j=read(p);assert j['passed']==(name!='saral_driver_interrupt_v1');assert j['accounting']['active_processes']==0 and not j['changed'] and j['reason'] is None;assert j['limits']==policy
    if name=='saral_driver_interrupt_v1':assert j['exit_code']==86 and j['result']['planned_interruption'] and all(j['result']['checks'].values())
    assert j['accounting']['reported_peak_job_memory_bytes']<=policy['memory_bytes']
    for r in j['identities']:assert identity(R/r['path'])['sha256']==r['sha256'],r['path']
    rows.append(dict(name=name,receipt=ref(p),passed=j['passed'],seconds=j['seconds'],peak_job_memory_bytes=j['accounting']['reported_peak_job_memory_bytes']))
# Limit the staged inventory to this task's new text artifacts, preserving the
# two unrelated untracked documents that were present before this turn.
new=subprocess.check_output(['git','ls-files','--others','--exclude-standard','-z'],cwd=R).decode('utf-8').split('\0')
exclude={'ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md','consulting - claude/README.md'}
files=[p for p in new if p and p not in exclude and (p.startswith('ChatGPT/model_update_review_20261009/tools/') or p.startswith('ChatGPT/world_model/')) and Path(p).suffix in ('.py','.json')]
files+=['AUTHOR_DECISIONS_2026-10-10_WORLD_MODEL.md']+['ChatGPT/world_model/'+n for n in ['README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md']]
files+=['ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v45_saral.py','ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v46_saral.py']
def refs(o):
    if isinstance(o,dict):
        if 'path' in o and 'sha256' in o:yield o
        for v in o.values():yield from refs(v)
    elif isinstance(o,list):
        for v in o:yield from refs(v)
oldrefs={(r['path'],r['sha256']) for r in refs(read(P/'carrand_system_contract_v50.json'))};verified=0
for rel in files:
    p=R/rel
    if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8'),filename=rel)
    elif p.suffix=='.json':
        d=read(p)
        for r in refs(d):
            if (r['path'],r['sha256']) in oldrefs:continue
            target=Path(r['path']);target=target if target.is_absolute() else R/target
            if not target.exists():target=p.parent/r['path']
            assert identity(target)['sha256']==r['sha256'],(rel,r['path'])
            if 'bytes' in r:assert target.stat().st_size==r['bytes']
            verified+=1
    identity(p)
delivery=E/'saral_driver_integration_delivery_v1.json'
d=dict(schema='carrand-delivery-receipt-v1',passed=True,scope='Actual driver hold, resampling, converged growth and exact checkpoint recovery on registered fresh source core. Full-component fits and later terrain remain unfinished.',contract=ref(P/'carrand_system_contract_v51.json'),approval=ref(P/'saral_valley_grade_approval_v1.json'),jobs=rows,bound_references_checked=verified,maximum_job_memory_bytes=max(r['peak_job_memory_bytes'] for r in rows),maximum_job_seconds=max(r['seconds'] for r in rows),staged_files=sorted(set(files+[delivery.relative_to(R).as_posix()])),unrelated_files_preserved=sorted(exclude),pending_visual_decision=None)
with delivery.open('x',encoding='utf-8',newline='\n') as f:json.dump(d,f,ensure_ascii=False,indent=2);f.write('\n')
subprocess.run(['git','add','--',*d['staged_files']],cwd=R,check=True)
print(json.dumps(dict(passed=True,jobs=len(rows),bound_references_checked=verified,staged_paths=len(d['staged_files']),max_memory_mib=d['maximum_job_memory_bytes']/1048576,max_seconds=d['maximum_job_seconds'])))
