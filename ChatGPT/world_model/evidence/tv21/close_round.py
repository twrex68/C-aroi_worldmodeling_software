"""One-time tv21 close using the project's receipt and fixed-point storage accounting.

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
    temp = path.with_name(path.name + '.tv21.tmp')
    with temp.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    os.replace(temp, path)


lp = D.parent / 'LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp = R / 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
ip, sp = O / 'RETENTION.json', O / 'CHECKPOINT.json'
assert not sp.exists(), 'Round already closed'
ctl = read(D / 'CONTROL.json')
jobs = ctl['jobs']

def latest(prefix, output):
    paths = sorted(D.glob(prefix+'_r*/out/'+output),key=lambda p:int(p.parent.parent.name.split('_r')[-1]))
    return paths[-1]

valley_path = latest('find','VALLEY.json')
reference_path = latest('reference','REFERENCE.json')
structure_path = latest('reference','STRUCTURAL.json')
structure = read(structure_path)
fixture_path = latest('fixtures','FIXTURES.json')
valley, reference, fixtures = map(read,(valley_path,reference_path,fixture_path))
verification = read(latest('verify','VERIFY.json'))
source_check = read(latest('sources','SOURCE_CHECK.json'))
assert valley['passed'] and verification['passed'] and source_check['passed']
assert source_check['source_sha256'][reference_path.relative_to(R).as_posix()] == sha(reference_path)
assert structure["structural_anchor"]["mapped_bridge_river_locus_confirmed"]
assert source_check['source_sha256'][structure_path.relative_to(R).as_posix()] == sha(structure_path)
assert verification['verified_source'] == valley['terrain_sha256']
assert len(fixtures['cases']) == 2 and verification['attempt_27_held']
for case in fixtures['cases']:
    for key, identity in [(case['input_file'],case['input_sha256'])]+[
            (r['file'],r['sha256']) for r in [case['null'],*case['settings'].values()]]:
        assert sha(fixture_path.parent/key) == identity
assert fixtures['attempts_started'] == 0
release = read(D/'ACQUISITION_RELEASE.json')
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
assert 'd02_transverse_valley_tv21' not in ledger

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
                       source='codex_tv21', authority='D64_bounded_reference' if job['id'].startswith('acquire_') else 'standing_short_test_20261114'))
assert len(set(row['result'] for row in owners)) == len(owners) == len(list(D.glob('*_owner.start.json'))) == len(list(D.glob('*_owner.result.json')))
assert len(owners) == len(jobs)
for job in jobs:
    worker = R / job['worker']
    if sha(worker) != job['sha256']:
        assert sha(D / (job['id'] + '_source.py')) == job['sha256']
failures = [dict(job=Path(row['result']).name.split('_owner.')[0], exit_code=row['exit_code'])
            for row in owners if row['exit_code']]
acquisitions = [v for v in owners if v['authority'] == 'D64_bounded_reference']
acquisition_seconds = sum(v['seconds'] for v in acquisitions)
acquisition_output = sum(read(Path(v['result']))['logical_output_bytes'] for v in acquisitions)
assert acquisition_seconds <= release['owned_seconds_all_acquisition'] and acquisition_output <= release['retained_bytes_from_existing_balance']
owned = sum(row['seconds'] for row in owners)
plan = ledger['production_focused_plan_20261106']
allowance = plan['allowance_replacement_20261108']
balance = allowance['close_20261109']
assert balance['owned_seconds_remaining'] == .83 and free >= ledger['min_free_bytes']
assert ledger['candidate_attempts_used'] == ledger['candidate_attempts_max'] == 26
assert balance['comparison_layouts_used_cumulative'] == 205 and allowance['comparison_layouts_cumulative_ceiling'] == 165
assert balance['new_output_bytes_remaining'] == 1580148883 and balance['comparison_layouts_remaining'] == 0

extras = []
paths = sorted(p for p in D.rglob('*') if p.is_file() and p not in (ip, sp) and not p.name.endswith('.tv21.tmp'))
entries = [dict(path=p.relative_to(R).as_posix(), bytes=p.stat().st_size, sha256=sha(p)) for p in paths + [R / rel for rel in extras]]
growth = []
for name in ('AGENTS.md', 'README.md', 'CEAROI_CLAUDE_TO_CODEX_HANDOFF_2026-11-20.md',
             'ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md',
             'ChatGPT/world_model/LP_DISTRICT_CARVER_ARCHITECTURE_2026-11-20.md'):
    path = R / name
    before = int(subprocess.check_output(['git', 'cat-file', '-s', 'fc2da9d16:' + name], cwd=R))
    growth.append(dict(path=name, before_bytes=before, bytes=path.stat().st_size,
                       charged_growth=max(0, path.stat().st_size-before), sha256=sha(path)))
inventory_raw = encode(dict(written_utc=stamp, files=entries, tracked_growth=growth,
                            note='All round source, verification and proposal outputs, retained native control arrays, both close backups and incremental project records.'))
base_charge = sum(v['bytes'] for v in entries) + sum(v['charged_growth'] for v in growth) + len(inventory_raw)
summary = dict(written_utc=stamp, state='CLOSED', owners=len(owners), owned_seconds=owned, owned_test_seconds=owned-acquisition_seconds,
               acquisition_seconds=acquisition_seconds, acquisition_output_bytes=acquisition_output, acquisition_seconds_cap=release["owned_seconds_all_acquisition"],
               unused_acquisition_seconds_expired=release["owned_seconds_all_acquisition"]-acquisition_seconds,
               acquisition_existing_bytes_cap=release["retained_bytes_from_existing_balance"],
               new_storage_credit_bytes=0, new_production_code=False, working_tree_suite_rerun=False,
               publication_attestation=False, lp_connected_sections=1, lp_verified_spans=2,
               clean_reference_spans=structure['qualified_clean_spans'],
               limited_visible_reference_spans=structure['qualified_exposed_gorge_spans'],
               new_qualified_cores=0, bounded_cases=len(fixtures['cases']), nonnull_settings=len(fixtures['iterated_settings']),
               real_rerun_requested=False, full_join_run=False, saved_fixture_checks_pass=True,
               retained_nonzero_exits=failures, attempts_used=26, attempts_allowed=26, layouts_used=205, layouts_allowed=165,
               historical_layout_overrun=40,
               new_attempts=0, new_layouts=0, ordinary_non_test_seconds_remaining=.83, scientific_acceptance=False,
               source_admission=False, range_movement=False, nonowner_time='Shell inspections, editing and administrative actions unmetered.',
               new_payload_bytes=0, remaining_output_bytes=0)
# Only the used part of the bounded non-test release is added to the time cap.
ledger['new_owned_seconds_cap'] += acquisition_seconds
ledger['owners'].extend(owners); ledger['new_owned_seconds'] += owned
ledger['new_execution_seconds_charged'] = ledger['new_owned_seconds'] + ledger['unowned_failed_launch_seconds'] + ledger['non_owner_advisory_seconds_charged']
ledger['new_execution_seconds_remaining'] = ledger['new_owned_seconds_cap'] - ledger['new_execution_seconds_charged']
plan['charged_seconds_this_cycle'] += owned; plan['execution_remaining_seconds'] = ledger['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle'] = round(balance['charged_seconds_receiving_join_cycle'] + owned, 2)
allowance['charged_since_approval_seconds'] = round(allowance['charged_since_approval_seconds'] + owned, 2)
ledger['standing_short_test_policy_20261114']['actual_usage_seconds'] += owned-acquisition_seconds
ledger['standing_short_test_policy_20261114']['latest_checkpoint'] = str(sp)
ledger['new_payload_inventories'].append(str(ip))
ledger['d02_transverse_valley_tv21'] = dict(checkpoint=str(sp), inventory=str(ip), authority='D-64 bounded valley, fixtures and one-reach reference release',
    record='ChatGPT/world_model/evidence/tv21/REPORT.md', approval='ChatGPT/world_model/evidence/tv21/ACQUISITION_RELEASE.json',
    acquisition_seconds=acquisition_seconds, acquired_owner_output=acquisition_output, new_storage_credit=0)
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
for path, _, expected in outputs:
    assert path.read_bytes() == expected
assert read(sp)['remaining_output_bytes'] == 1580148883 - charge
assert all((R/e['path']).stat().st_size == e['bytes'] and sha(R/e['path']) == e['sha256'] for e in entries)
assert all(sha(R/e['path']) == e['sha256'] for e in growth)
print(json.dumps(summary, indent=2))
