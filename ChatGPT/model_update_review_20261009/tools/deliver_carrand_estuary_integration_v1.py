"""Verify and stage the approved estuary consumer and immutable growth work."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path

R = Path(__file__).resolve().parents[3]
E, P = R / 'ChatGPT/world_model/evidence', R / 'ChatGPT/world_model/profiles'
cache = {}


def read(p):
    return json.loads(p.read_bytes().decode('utf-8'))


def identity(p):
    p = p.resolve()
    if p not in cache:
        h = hashlib.sha256()
        with p.open('rb') as f:
            while b := f.read(1048576):
                h.update(b)
        cache[p] = dict(sha256=h.hexdigest(), bytes=p.stat().st_size)
    return cache[p]


def ref(p):
    return dict(path=p.relative_to(R).as_posix(), **identity(p))


def refs(value):
    if isinstance(value, dict):
        if isinstance(value.get('path'), str) and isinstance(value.get('sha256'), str):
            yield value
        for child in value.values():
            yield from refs(child)
    elif isinstance(value, list):
        for child in value:
            yield from refs(child)


jobs = ['carrand_estuary_native_support_v1', 'carrand_estuary_consumer_pilot_v1',
        'carrand_estuary_consumer_pilot_v2', 'carrand_estuary_consumer_full_v1',
        'carrand_estuary_coverage_v1', 'carrand_falls_edge_verified_v1',
        'carrand_estuary_coverage_v2', 'saral_immutable_reference_v1',
        'saral_immutable_interrupt_v1', 'saral_immutable_resume_v1']
policy = read(P / 'bounded_host_policy_v1.json')['limits']
rows = []
for name in jobs:
    path = E / (name + '.json')
    j = read(path)
    expected_failure = name in ('carrand_estuary_consumer_pilot_v1', 'saral_immutable_interrupt_v1')
    assert j['passed'] != expected_failure, name
    assert j['limits'] == policy and j['reason'] is None and j['changed'] == [], name
    assert j['accounting']['active_processes'] == 0
    assert j['accounting']['reported_peak_job_memory_bytes'] <= policy['memory_bytes']
    if name == 'carrand_estuary_consumer_pilot_v1':
        assert j['exit_code'] == 1 and 'Out of range float' in j['result']['error']
    elif name == 'saral_immutable_interrupt_v1':
        assert j['exit_code'] == 86 and j['result']['planned_interruption']
        assert all(j['result']['checks'].values())
    else:
        assert j['exit_code'] == 0
        assert all(j['result'].get('checks', {}).values())
    for r in j['identities']:
        assert identity(R / r['path'])['sha256'] == r['sha256'], r['path']
    rows.append(dict(name=name, passed=j['passed'], exit_code=j['exit_code'], receipt=ref(path),
                     seconds=j['seconds'], peak_job_memory_bytes=j['accounting']['reported_peak_job_memory_bytes']))

before = read(E / 'carrand_data_preservation_v2.json')
after = read(E / 'carrand_data_preservation_v3.json')
assert before['passed'] and after['passed'] and not after['failures']
previous = {a['path']: a for a in before['assets']}
current = {a['path']: a for a in after['assets']}
for path, a in previous.items():
    assert (current[path]['sha256'], current[path]['bytes']) == (a['sha256'], a['bytes'])
for a in after['assets'] + after['original_inputs']:
    assert identity(R / a['path']) == {k: a[k] for k in ('sha256', 'bytes')}, a['path']
contract = read(P / 'carrand_system_contract_v56.json')
approval = read(P / 'carrand_estuary_transition_approval_v1.json')
assert approval['approved'] and approval['author_reply'] == 'accepted proceed'
assert contract['pending_visual_decision'] is None and not contract['solve_ready']
assert contract['estuary_bed_design']['local_transition_proposal']['approved']
assert contract['current_terrain_reader']['path'].endswith('carrand_saral_terrain_v16.json')
assert contract['fresh_saral_driver_integration']['immutable_history']['steps'] == [25, 50, 75, 100, 125, 150, 175, 200, 220]

untracked = subprocess.check_output(['git', 'ls-files', '--others', '--exclude-standard', '-z'], cwd=R).decode('utf-8').split('\0')
exclude = {'ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md',
           'consulting - claude/README.md'}
prefixes = ('ChatGPT/model_update_review_20261009/tools/',
            'ChatGPT/model_update_review_20261009/terrain_candidates_v2/', 'ChatGPT/world_model/')
files = [p for p in untracked if p and p not in exclude and p.startswith(prefixes) and Path(p).suffix in ('.py', '.json')]
files += ['AUTHOR_DECISIONS_2026-10-10_WORLD_MODEL.md'] + ['ChatGPT/world_model/' + n for n in (
    'README.md', 'HANDOFF_CARRAND_PILOT.md', 'CARRAND_INPUT_CONTRACT.md', 'CARRAND_RELIEF_METHOD.md',
    'RUN_CONTROL.md', 'SARAL_INTEGRATION_AUDIT_2026-10-11.md')]
old = {(r['path'], r['sha256']) for r in refs(read(P / 'carrand_system_contract_v54.json'))}
checked = 0
for rel in files:
    path = R / rel
    if path.suffix == '.py':
        ast.parse(path.read_text(encoding='utf-8'), filename=rel)
    elif path.suffix == '.json':
        for r in refs(read(path)):
            if (r['path'], r['sha256']) in old:
                continue
            target = Path(r['path'])
            target = target if target.is_absolute() else R / target
            if not target.exists():
                target = path.parent / r['path']
            assert identity(target)['sha256'] == r['sha256'], (rel, r['path'])
            if 'bytes' in r:
                assert identity(target)['bytes'] == r['bytes']
            checked += 1
out = E / 'carrand_estuary_integration_delivery_v1.json'
value = dict(schema='carrand-estuary-integration-delivery-v1', passed=True,
             scope='Approved channel and local joining bed integrated with native coast/fine priority. Five upstream sampling gaps repaired; exhaustive accepted centre checks and immutable actual-driver core recovery pass. Full terrain and hydrology unfinished.',
             contract=ref(P / 'carrand_system_contract_v56.json'), approval=ref(P / 'carrand_estuary_transition_approval_v1.json'),
             retention_policy=ref(P / 'carrand_data_retention_v1.json'), preservation=ref(E / 'carrand_data_preservation_v3.json'),
             prior_assets_unchanged=len(previous), current_assets_reverified=len(current), jobs=rows,
             bound_references_checked=checked, maximum_job_seconds=max(r['seconds'] for r in rows),
             maximum_job_memory_bytes=max(r['peak_job_memory_bytes'] for r in rows),
             pending_visual_decision=None, staged_files=sorted(set(files + [out.relative_to(R).as_posix()])),
             unrelated_files_preserved=sorted(exclude), independent_backup_verified=False)
with out.open('x', encoding='utf-8', newline='\n') as f:
    json.dump(value, f, ensure_ascii=False, indent=2)
    f.write('\n')
subprocess.run(['git', 'add', '--', *value['staged_files']], cwd=R, check=True)
print(json.dumps(dict(passed=True, jobs=len(rows), assets=len(current), prior_unchanged=len(previous),
                      bound_references_checked=checked, staged_paths=len(value['staged_files']),
                      max_memory_mib=value['maximum_job_memory_bytes'] / 1048576,
                      max_seconds=value['maximum_job_seconds'])))
