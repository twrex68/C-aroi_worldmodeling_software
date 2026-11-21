"""One-time pr21 close using the project's receipt and fixed-point storage accounting.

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
    temp = path.with_name(path.name + '.pr21.tmp')
    with temp.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    os.replace(temp, path)


lp = D.parent / 'LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp = R / 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
ip, sp = O / 'RETENTION.json', O / 'CHECKPOINT.json'
assert not sp.exists(), 'Round already closed'
ctl = read(D / 'CONTROL.json')
jobs = ctl['jobs']

diagnosis = read(D/'diagnose_r1/out/DIAGNOSIS.json')
tests = read(D/'tests_r1/out/TESTS.json')
proposal = read(D/'APPROVAL_SCOPE.json')
first = read(D/'verify_r1/out/VERIFY.json')
final = read(D/'verify_r2/out/VERIFY.json')
assert tests['passed'] and tests['tests_run'] >= 497 and not tests['skipped']
assert not proposal['release_granted'] and not proposal['attempt_started'] and proposal['attempt'] == 26
assert not first['passed'] and final['passed']
assert first['bounded_fixtures']['east_large']['repaired']['float64']['routing']['unserved_origins'] == 4
assert final['paired_original_null']['passed'] and final['regression_counts']['original_refusals_reproduced'] == 2
assert diagnosis['full_panel'] == 2281500 and diagnosis['native_nonport_minima'] == 0
for name, (cells, fixed_count, outlets) in {'east_small': (96000, 16837, 141), 'east_large': (260000, 27407, 671)}.items():
    saved = final['bounded_fixtures'][name]['repaired']['float64']
    assert saved['routing']['served_origins'] == cells and saved['routing']['verified_declared_exit_arcs'] == outlets
    assert saved['routing']['all_nonport_sinks'] == 0 and saved['limits']['fixed_bit_exact'] == fixed_count
    assert saved['continuous_taper_limits']['passed'] and saved['limits']['passed']
    receipt = read(D / ('repair_r2/out/REPAIR_' + name + '.json'))
    for key in ('height','limits'):
        assert sha(D / 'repair_r2/out' / receipt[key+'_file']) == receipt[key+'_sha256']
historical_null = read(D/'repair_r1/out/NULL.json')
assert sha(D/'repair_r1_pit_drainage.py') == historical_null['pit_implementation_sha256']
for rel, expected in proposal['basis_sha256'].items():
    assert sha(R/rel) == expected, rel
assert ctl['attempts_started'] == ctl['layouts_started'] == 0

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
assert 'd09_pit_repair_attempt26_scope_pr21' not in ledger

owners = []
for job in ctl['jobs']:
    path = D / (job['id'] + '_owner.result.json')
    result = read(path)
    assert read(Path(result['start_record']))['limits']['wall_seconds'] == job['wall_seconds']
    assert result['accounting']['active_processes'] == 0 and result['elapsed_seconds'] <= job['wall_seconds'] <= 600
    assert result['accounting']['applied_memory_limit_bytes'] == 4294967296
    assert not any(row.get('result') == str(path) for row in ledger['owners'])
    owners.append(dict(result=str(path), seconds=result['elapsed_seconds'], state=result['state'],
                       exit_code=result['exit_code'], active_processes=0,
                       peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],
                       source='codex_pr21', authority='standing_short_test_20261114'))
assert len(set(row['result'] for row in owners)) == len(owners) == len(list(D.glob('*_owner.start.json'))) == len(list(D.glob('*_owner.result.json')))
assert len(owners) == len(jobs)
for job in jobs:
    worker = R / job['worker']
    if sha(worker) != job['sha256']:
        assert sha(D / (job['id'] + '_source.py')) == job['sha256']
failures = [dict(job=Path(row['result']).name.split('_owner.')[0], exit_code=row['exit_code'])
            for row in owners if row['exit_code']]
assert not failures
assert len(jobs) == 7
owned = sum(row['seconds'] for row in owners)
plan = ledger['production_focused_plan_20261106']
allowance = plan['allowance_replacement_20261108']
balance = allowance['close_20261109']
assert balance['owned_seconds_remaining'] == .83 and free >= ledger['min_free_bytes']
assert ledger['candidate_attempts_used'] == ledger['candidate_attempts_max'] == 25
assert balance['comparison_layouts_used_cumulative'] == 204 and allowance['comparison_layouts_cumulative_ceiling'] == 164
assert balance['new_output_bytes_remaining'] == 1778825426 and balance['comparison_layouts_remaining'] == 0

extras = ['ChatGPT/world_model/network_first_v2.py', 'ChatGPT/world_model/pit_drainage.py',
          'ChatGPT/world_model/tests/test_native_pit_drainage.py',
          'v3_new_world/modeling/scripts/_s12_patchers/make_network_first_v2.py']
paths = sorted(p for p in D.rglob('*') if p.is_file() and p not in (ip, sp) and not p.name.endswith('.pr21.tmp'))
entries = [dict(path=p.relative_to(R).as_posix(), bytes=p.stat().st_size, sha256=sha(p)) for p in paths + [R / rel for rel in extras]]
growth = []
for name in ('AGENTS.md', 'README.md', 'CEAROI_CLAUDE_TO_CODEX_HANDOFF_2026-11-20.md',
             'ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md',
             'ChatGPT/world_model/LP_DISTRICT_CARVER_ARCHITECTURE_2026-11-20.md'):
    path = R / name
    before = int(subprocess.check_output(['git', 'cat-file', '-s', '67b258627:' + name], cwd=R))
    growth.append(dict(path=name, before_bytes=before, bytes=path.stat().st_size,
                       charged_growth=max(0, path.stat().st_size-before), sha256=sha(path)))
inventory_raw = encode(dict(written_utc=stamp, files=entries, tracked_growth=growth,
                            note='All round source, verification and proposal outputs, retained native control arrays, both close backups and incremental project records.'))
base_charge = sum(v['bytes'] for v in entries) + sum(v['charged_growth'] for v in growth) + len(inventory_raw)
summary = dict(written_utc=stamp, state='CLOSED', owners=len(owners), owned_seconds=owned, owned_test_seconds=owned,
               new_production_code=True, working_tree_suite_rerun=True, tests=tests['tests_run'], skips=0,
               publication_attestation=False, attempt25_blocked_routes=93, legacy_blocked_routes_per_crop=[14,14],
               fixture_cells=[96000,260000], final_unserved_cells=[0,0], final_fixed_changes=[0,0],
               first_setting_unbound_origins=4, retained_scientific_holds=['verify_r1:east_large'],
               full_join_run=False,
               retained_nonzero_exits=failures, attempts_used=25, attempts_allowed=25, layouts_used=204, layouts_allowed=164,
               historical_layout_overrun=40,
               new_attempts=0, new_layouts=0, ordinary_non_test_seconds_remaining=.83, scientific_acceptance=False,
               source_admission=False, range_movement=False, nonowner_time='Shell inspections, editing and administrative actions unmetered.',
               new_payload_bytes=0, remaining_output_bytes=0)
ledger['owners'].extend(owners); ledger['new_owned_seconds'] += owned
ledger['new_execution_seconds_charged'] = ledger['new_owned_seconds'] + ledger['unowned_failed_launch_seconds'] + ledger['non_owner_advisory_seconds_charged']
ledger['new_execution_seconds_remaining'] = ledger['new_owned_seconds_cap'] - ledger['new_execution_seconds_charged']
plan['charged_seconds_this_cycle'] += owned; plan['execution_remaining_seconds'] = ledger['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle'] = round(balance['charged_seconds_receiving_join_cycle'] + owned, 2)
allowance['charged_since_approval_seconds'] = round(allowance['charged_since_approval_seconds'] + owned, 2)
ledger['standing_short_test_policy_20261114']['actual_usage_seconds'] += owned
ledger['standing_short_test_policy_20261114']['latest_checkpoint'] = str(sp)
ledger['new_payload_inventories'].append(str(ip))
ledger['d09_pit_repair_attempt26_scope_pr21'] = dict(checkpoint=str(sp), inventory=str(ip), authority='D-61 bounded D09 pit diagnosis, native repair and independent saved readback, attempt 26 proposal',
    record='ChatGPT/world_model/evidence/pr21/REPORT.md', proposal='ChatGPT/world_model/evidence/pr21/APPROVAL_SCOPE.json')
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
assert summary['remaining_output_bytes'] > 0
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
