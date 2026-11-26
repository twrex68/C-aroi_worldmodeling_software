"""One-time ds21 close using the project's receipt and fixed-point storage accounting.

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
    temp = path.with_name(path.name + '.ds21.tmp')
    with temp.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    os.replace(temp, path)


lp = D.parent / 'LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp = R / 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
ip, sp = O / 'RETENTION.json', O / 'CHECKPOINT.json'
assert not sp.exists(), 'Round already closed'
ctl = read(D / 'CONTROL.json')
proof = read(D / 'verify/out/VERIFY.json')
catalogue = read(D / 'catalogue/out/CATALOGUE.json')
assert ctl['decision'] == 'D-54' and ctl['terrain_attempts'] == 0
assert proof['passed'] and all(c['passed'] for c in proof['cases'].values())
assert set(catalogue['sites']) == {'au_riverine', 'eu_alfold', 'sa_pampas'}
for call in catalogue['calls']:
    if 'sha256' in call:
        assert sha(D / 'catalogue/out' / (call['label'] + '.response')) == call['sha256']
assert catalogue['metadata_reply_bytes'] <= 5000000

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
assert 'level_plain_scale_bank_ds21' not in ledger

owners = []
times = {'planes': 0., 'cores': 0.}
started = sorted(p.name.split('_owner.')[0] for p in D.glob('*_owner.start.json'))
assert set(started) == {'plane50', 'plane100', 'verify', 'catalogue'}
assert {p.name.split('_owner.')[0] for p in D.glob('*_owner.result.json')} == set(started)
for name in started:
    job = ctl['jobs'][name]
    path = D / (name + '_owner.result.json')
    result = read(path)
    assert result['accounting']['active_processes'] == 0 and result['exit_code'] == 0
    assert read(Path(result['start_record']))['limits']['wall_seconds'] == job['seconds']
    assert result['elapsed_seconds'] <= job['seconds'] and result['logical_output_bytes'] <= job['bytes']
    assert result['accounting']['applied_memory_limit_bytes'] == 4294967296
    assert not any(row.get('result') == str(path) for row in ledger['owners'])
    times[job['scope']] += result['elapsed_seconds']
    owners.append(dict(result=str(path), seconds=result['elapsed_seconds'], state=result['state'],
                       exit_code=result['exit_code'], active_processes=0,
                       peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],
                       source='codex_ds21', authority='D-54_' + job['scope'], worker_sha256=sha(D/job['file'])))
owned = sum(times.values())
expires = {g: ctl['scopes'][g]['seconds']-v for g,v in times.items()}
assert all(v >= 0 for v in expires.values())
plan = ledger['production_focused_plan_20261106']
allowance = plan['allowance_replacement_20261108']
balance = allowance['close_20261109']
assert balance['owned_seconds_remaining'] == .83 and free >= ledger['min_free_bytes']
assert ledger['candidate_attempts_used'] == ledger['candidate_attempts_max'] == 23
assert balance['comparison_layouts_used_cumulative'] == 202 and allowance['comparison_layouts_cumulative_ceiling'] == 162
assert balance['new_output_bytes_remaining'] == 2150355925 and balance['comparison_layouts_remaining'] == 0

paths = sorted(p for p in D.rglob('*') if p.is_file() and p not in (ip, sp) and not p.name.endswith('.ds21.tmp'))
entries = []
for p in paths:
    name = p.relative_to(D).parts[0]
    scope = 'cores' if name.startswith('catalogue') or name == 'SOURCES.md' else 'planes'
    entries.append(dict(path=p.relative_to(R).as_posix(), bytes=p.stat().st_size, sha256=sha(p), scope=scope))
core_bytes = sum(row['bytes'] for row in entries if row['scope'] == 'cores')
growth = []
for name in ('AGENTS.md', 'README.md', 'CEAROI_CLAUDE_TO_CODEX_HANDOFF_2026-11-20.md',
             'ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md',
             'ChatGPT/world_model/LP_DISTRICT_CARVER_ARCHITECTURE_2026-11-20.md'):
    path = R / name
    before = int(subprocess.check_output(['git', 'cat-file', '-s', '2272dec8f:' + name], cwd=R))
    growth.append(dict(path=name, before_bytes=before, bytes=path.stat().st_size,
                       charged_growth=max(0, path.stat().st_size-before), sha256=sha(path)))
inventory_raw = encode(dict(written_utc=stamp, files=entries, tracked_growth=growth,
                            note='Raw catalogue material, catalogue receipts and source disposition use 28.4. Plane fields and shared close metadata including both recovery copies use 28.3. Both allocations draw on existing storage.'))
base_charge = sum(v['bytes'] for v in entries) + sum(v['charged_growth'] for v in growth) + len(inventory_raw)
summary = dict(written_utc=stamp, state='CLOSED', owners=len(owners), owned_seconds=owned,
               owned_seconds_by_scope=times, released_scopes=ctl['scopes'], unused_seconds_expired=expires,
               new_storage_authorized=0, storage_charged_by_scope={}, registered_range_passes=2,
               newly_acquired_or_qualified_cores=0, existing_cores=4, required_cores=7,
               source_preflight_reply_bytes=catalogue['metadata_reply_bytes'],
               source_failures='Provider failures retained individually in catalogue/out/CATALOGUE.json.',
               attempts_used=23, attempts_allowed=23, layouts_used=202, layouts_allowed=162, historical_layout_overrun=40,
               new_attempts=0, new_layouts=0, unused_optional_layouts_expired=2, ordinary_non_test_seconds_remaining=.83,
               scientific_acceptance=False, source_admission=False, range_movement=False,
               nonowner_time='Editing, administrative actions and reading provider documentation were unmetered.',
               new_payload_bytes=0, remaining_output_bytes=0)
# Each exceptional release expires at close. The live cap credits only actual use.
ledger['new_owned_seconds_cap'] += owned
ledger['owners'].extend(owners); ledger['new_owned_seconds'] += owned
ledger['new_execution_seconds_charged'] = ledger['new_owned_seconds'] + ledger['unowned_failed_launch_seconds'] + ledger['non_owner_advisory_seconds_charged']
ledger['new_execution_seconds_remaining'] = ledger['new_owned_seconds_cap'] - ledger['new_execution_seconds_charged']
plan['charged_seconds_this_cycle'] += owned; plan['execution_remaining_seconds'] = ledger['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle'] = round(balance['charged_seconds_receiving_join_cycle'] + owned, 2)
allowance['charged_since_approval_seconds'] = round(allowance['charged_since_approval_seconds'] + owned, 2)
ledger['new_payload_inventories'].append(str(ip))
ledger['level_plain_scale_bank_ds21'] = dict(checkpoint=str(sp), inventory=str(ip), authority='D-54',
    control=str(D / 'CONTROL.json'), record=str(D / 'REPORT.md'), scopes=ctl['scopes'], seconds_consumed=times,
    unused_seconds_expired=expires, unused_optional_layouts_expired=2, storage_credit_bytes=0, ordinary_seconds_remaining=.83)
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
    summary['storage_charged_by_scope'] = dict(cores=core_bytes, planes=charge-core_bytes)
    lr, rr = encode(final_l, oldl), encode(final_r, oldr); sr = encode(summary)
    actual = base_charge + len(sr) + max(0, len(lr) - len(oldl)) + max(0, len(rr) - len(oldr))
    if actual == charge:
        break
    charge = actual
else:
    raise AssertionError('Accounting metadata byte count did not converge')
assert all(0 < v <= ctl['scopes'][g]['bytes'] for g,v in summary['storage_charged_by_scope'].items())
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
