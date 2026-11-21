"""One-time jn21 close using the project's receipt and fixed-point storage accounting.

Retain the actual before images and immutable close context. A restarted partial
publication accepts only original bytes or the exact intended postimage.
"""
from datetime import datetime, timezone
import copy, hashlib, json, os, shutil, subprocess
from pathlib import Path

D = Path(__file__).resolve().parent; R = D.parents[3]; O = D / 'checkpoint'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def encode(data, previous=b''):
    raw = (json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
    if b'\r\n' in previous:
        raw = raw.replace(b'\n', b'\r\n')
    return (b'\xef\xbb\xbf' if previous.startswith(b'\xef\xbb\xbf') else b'') + raw

def write(path, raw):
    temp = path.with_name(path.name + '.jn21.tmp')
    with temp.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    os.replace(temp, path)


lp = D.parent / 'LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp = R / 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
ip, sp = O / 'RETENTION.json', O / 'CHECKPOINT.json'
assert not sp.exists(), 'Round already closed'
ctl = read(D / 'CONTROL.json')
jobs = ctl['jobs']

approval = read(D / 'APPROVAL.json')
preflight = read(D / 'PREFLIGHT.json')
assert approval['execution_authorized'] and approval['automatic_retries'] == 0 and preflight['passed']
for rel, expected in preflight['pinned'].items():
    assert sha(R / rel) == expected, rel
front = D / 'candidate_r1/out/FRONT.npy'
verify = read(D / 'verify_r1/out/VERIFY.json')
assert read(D / 'candidate_r1_owner.result.json')['accounting']['active_processes'] == 0
if front.exists():
    assert sha(front) == read(front.with_name('FRONT.json'))['sha256']
terrain = front.with_name('TERRAIN.npy')
assert terrain.exists() == verify['whole_grid_verification_performed']
if terrain.exists():
    assert sha(terrain) == verify['terrain']['file_sha256'] == read(front.with_name('GENERATION.json'))['terrain_sha256']
assert not verify['scientific_acceptance']
assert len(verify['d09']['gate']['comparisons']) == 4
assert len(verify['current_seam']) == 60 and len(verify['historical_seam']) == 62 and len(verify['witnesses']) == 2
assert front.exists() and sha(front) == read(D.parent/'pr21/APPROVAL_SCOPE.json')['d02']['sha256']
if terrain.exists():
    assert len(verify['immutable_exceptions']) == 2 and verify['native_centers']['total'] == 1950
    assert 'mandatory_actual_crossing' in verify['gates']
    assert verify['passed'] == all(row['passed'] for row in verify['gates'].values())
    assert (verify['status'] == 'DIAGNOSTIC_CONDITIONS_MET') == verify['passed']
else:
    assert verify['status'] == 'DIAGNOSTIC_HELD' and front.with_name('D09_REFUSAL.json').is_file()
assert sha(D / 'render_r1/out/REVIEW.png') == read(D/'render_r1/out/RENDER.json')['image_sha256']
assert ctl['attempts_started'] == ctl['layouts_started'] == 1

O.mkdir(exist_ok=True)
context_path = O / 'close_context.json'
if not context_path.exists():
    write(context_path, encode(dict(written_utc=datetime.now(timezone.utc).isoformat(), free=shutil.disk_usage(R).free)))
context = read(context_path)
stamp, free = context['written_utc'], context['free']
for path, name in ((lp, 'before_ledger.json'), (rp, 'before_retention.json')):
    if not (O / name).exists():
        write(O / name, path.read_bytes())
oldl = (O / 'before_ledger.json').read_bytes()
oldr = (O / 'before_retention.json').read_bytes()
ledger, retention = json.loads(oldl), json.loads(oldr)
assert encode(ledger, oldl) == oldl and encode(retention, oldr) == oldr
assert 'real_join_attempt26_jn21' not in ledger

owners = []
for job in ctl['jobs']:
    path = D / (job['id'] + '_owner.result.json')
    result = read(path)
    assert read(Path(result['start_record']))['limits']['wall_seconds'] == job['wall_seconds']
    assert result['accounting']['active_processes'] == 0 and result['elapsed_seconds'] <= job['wall_seconds'] <= 600
    assert result['accounting']['applied_memory_limit_bytes'] == job['memory_bytes'] <= approval['memory_bytes']
    assert not any(row.get('result') == str(path) for row in ledger['owners'])
    owners.append(dict(result=str(path), seconds=result['elapsed_seconds'], state=result['state'],
                       exit_code=result['exit_code'], active_processes=0,
                       peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],
                       source='codex_jn21', authority='standing_short_test_20261114' if job['id'].startswith('preflight') else 'D62_attempt26'))
assert len(set(row['result'] for row in owners)) == len(owners) == len(list(D.glob('*_owner.start.json'))) == len(list(D.glob('*_owner.result.json')))
assert len(owners) == len(jobs)
for job in jobs:
    file = R / job['worker']
    if sha(file) != job['sha256']:
        file = D / (job['id'] + '_source.py')
    assert sha(file) == job['sha256']
failures = [dict(job=Path(row['result']).name.split('_owner.')[0], exit_code=row['exit_code'])
            for row in owners if row['exit_code']]
assert sum(job['id'] == 'candidate_r1' for job in jobs) == 1
assert read(D/'verify_r1_owner.result.json')['exit_code'] == read(D/'render_r1_owner.result.json')['exit_code'] == 0
assert sum(row['seconds'] for row in owners if Path(row['result']).name.startswith('render_')) <= approval['owned_seconds'][2]
owned = sum(row['seconds'] for row in owners)
tests = sum(r['seconds'] for r in owners if r['authority'] == 'standing_short_test_20261114')
assert owned-tests <= 900
plan = ledger['production_focused_plan_20261106']
allowance = plan['allowance_replacement_20261108']
balance = allowance['close_20261109']
assert balance['owned_seconds_remaining'] == .83 and free >= ledger['min_free_bytes']
assert ledger['candidate_attempts_used'] == 25 and ledger['candidate_attempts_max'] == 26
assert balance['comparison_layouts_used_cumulative'] == 204 and allowance['comparison_layouts_cumulative_ceiling'] == 165
assert balance['new_output_bytes_remaining'] == 1728365158 and balance['comparison_layouts_remaining'] == 1

extras = []
paths = sorted(p for p in D.rglob('*') if p.is_file() and p not in (ip, sp) and not p.name.endswith('.jn21.tmp'))
entries = [dict(path=p.relative_to(R).as_posix(), bytes=p.stat().st_size, sha256=sha(p)) for p in paths + [R / rel for rel in extras]]
growth = []
for name in ('AGENTS.md', 'README.md', 'CEAROI_CLAUDE_TO_CODEX_HANDOFF_2026-11-20.md',
             'ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md',
             'ChatGPT/world_model/LP_DISTRICT_CARVER_ARCHITECTURE_2026-11-20.md'):
    path = R / name
    before = int(subprocess.check_output(['git', 'cat-file', '-s', '5dcd340d8:' + name], cwd=R))
    growth.append(dict(path=name, before_bytes=before, bytes=path.stat().st_size,
                       charged_growth=max(0, path.stat().st_size-before), sha256=sha(path)))
inventory_raw = encode(dict(written_utc=stamp, files=entries, tracked_growth=growth,
                            note='All round source, verification and proposal outputs, saved pilot fields, review sheet, both close backups and incremental project records.'))
release_growth = max(0,len(oldl) - (D/'before_release_ledger.json').stat().st_size)
base_charge = release_growth + sum(v['bytes'] for v in entries) + sum(v['charged_growth'] for v in growth) + len(inventory_raw)
summary = dict(written_utc=stamp, state='CLOSED', owners=len(owners), owned_seconds=owned, owned_test_seconds=tests,
               released_diagnostic_seconds=owned-tests, new_production_code=False, working_tree_suite_rerun=False,
               publication_attestation=False, candidate_status=verify['status'], assembled_terrain=bool(verify['whole_grid_verification_performed']),
               retained_nonzero_exits=failures, attempts_used=26, attempts_allowed=26, layouts_used=205, layouts_allowed=165,
               historical_layout_overrun=40, new_attempts=1, new_layouts=1, automatic_retries=0, new_storage_credit_bytes=0,
               ordinary_non_test_seconds_remaining=.83, scientific_acceptance=False, source_admission=False, range_movement=False, nonowner_time='Shell inspections, editing and administrative actions unmetered.',
               new_payload_bytes=0, remaining_output_bytes=0)
if terrain.exists():
    summary.update(terrain_sha256=verify['terrain']['file_sha256'],
                   diagnostic_gates_passed=sum(row['passed'] for row in verify['gates'].values()),
                   diagnostic_gates_total=len(verify['gates']), fixed_exact=verify['fixed']['bit_exact'],
                   sanctioned_cells=verify['routing']['sanctioned_cells'], sanctioned_sinks=verify['routing']['sanctioned_sinks'],
                   registered_d09_measures_passing=verify['d09']['measures_passing'],
                   qualified_d02_structural_cores=verify['d02']['eligible_front_cores'])
ledger['owners'].extend(owners); ledger['new_owned_seconds'] += owned
ledger['new_execution_seconds_charged'] = ledger['new_owned_seconds'] + ledger['unowned_failed_launch_seconds'] + ledger['non_owner_advisory_seconds_charged']
ledger['new_execution_seconds_remaining'] = ledger['new_owned_seconds_cap'] - ledger['new_execution_seconds_charged']
plan['charged_seconds_this_cycle'] += owned; plan['execution_remaining_seconds'] = ledger['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle'] = round(balance['charged_seconds_receiving_join_cycle'] + owned, 2)
allowance['charged_since_approval_seconds'] = round(allowance['charged_since_approval_seconds'] + owned, 2)
ledger['standing_short_test_policy_20261114']['actual_usage_seconds'] += tests
ledger['standing_short_test_policy_20261114']['latest_checkpoint'] = str(sp)
ledger['candidate_attempts_used'] = 26
balance['comparison_layouts_used_cumulative'] = 205
balance['comparison_layouts_remaining'] = 0
ledger['pilot_attempt26_release'].update(state='CONSUMED_CLOSED',checkpoint=str(sp))
ledger['status'] = plan['status'] = 'ATTEMPT26_' + verify['status']
ledger['new_payload_inventories'].append(str(ip))
ledger['real_join_attempt26_jn21'] = dict(checkpoint=str(sp), inventory=str(ip), authority='D-62 one real diagnostic, one layout, zero retries',
    record='ChatGPT/world_model/evidence/jn21/REPORT.md', approval='ChatGPT/world_model/evidence/jn21/APPROVAL.json')
ledger['written_utc'] = stamp
retention.update(current_free_disk_bytes=free, written_utc=stamp)
retention['reconciled_run_records'].append(dict(inventory=str(ip), sha256=hashlib.sha256(inventory_raw).hexdigest(),
    new_payload_bytes=0, new_file_count=len(entries) + 2, written_utc=stamp, included_in_audit_closing_baseline=False))

charge = base_charge
for _ in range(12):
    final_l, final_r = copy.deepcopy(ledger), copy.deepcopy(retention)
    fa = final_l['production_focused_plan_20261106']['allowance_replacement_20261108']; fb = fa['close_20261109']
    final_l['new_cycle_payload_bytes'] += charge; fb['new_output_bytes_this_cycle'] += charge
    fb['new_output_bytes_remaining'] -= charge; fa['new_output_bytes_remaining_at_record'] -= charge
    final_r['new_payload_bytes_since_audit'] += charge; final_r['reconciled_run_records'][-1]['new_payload_bytes'] = charge
    summary.update(new_payload_bytes=charge, remaining_output_bytes=fb['new_output_bytes_remaining'])
    lr, rr = encode(final_l, oldl), encode(final_r, oldr); sr = encode(summary)
    actual = base_charge + len(sr) + max(0, len(lr) - len(oldl)) + max(0, len(rr) - len(oldr))
    if actual == charge:
        break
    charge = actual
else:
    raise AssertionError('Accounting metadata byte count did not converge')
assert summary['remaining_output_bytes'] > 0 and charge <= approval['output_bytes_from_existing']
# Before writing, reject concurrent changes to either shared file. A close that
# stopped after a replace can resume from its original snapshots without a second charge.
outputs = [(ip, None, inventory_raw), (lp, oldl, lr), (rp, oldr, rr), (sp, None, sr)]
for path, before, after in outputs:
    current = path.read_bytes() if path.exists() else None
    assert current in (before, after), 'Foreign change at ' + str(path)
for path, before, after in outputs:
    if path.exists() and path.read_bytes() == after:
        continue
    assert (path.read_bytes() if path.exists() else None) == before
    write(path, after)
print(json.dumps(summary, indent=2))
