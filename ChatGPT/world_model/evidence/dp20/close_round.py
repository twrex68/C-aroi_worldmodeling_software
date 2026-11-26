"""One-time dp20 close using the project's receipt and fixed-point storage accounting.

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
    temp = path.with_name(path.name + '.dp20.tmp')
    with temp.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    os.replace(temp, path)


lp = D.parent / 'LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp = R / 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
ip, sp = O / 'RETENTION.json', O / 'CHECKPOINT.json'
assert not sp.exists(), 'Round already closed'
ctl = read(D / 'CONTROL.json')
approval = read(D / 'APPROVAL.json')
index = read(D / 'verify_r1/out/DATA_INDEX.json')
fetch = read(D / 'fetch_r1/out/FETCH.json')
roles = read(D / 'fetch_r2/out/ROLES.json')
assert ctl['owned_seconds_cap'] == approval['owned_seconds_granted'] == 600
assert ctl['retained_bytes_cap'] == approval['storage_from_existing_bytes'] == 180000000
assert ctl['attempts_started'] == ctl['layouts_started'] == 0
assert index['passed'] and len(index['retained_grids']) == 29 and len(index['marine_control_inputs']) == 12
counts = {'ruby_humboldt': 210, 'wisconsin_lakes': 4316}
assert set(index['acquisitions']) == set(fetch) == set(roles) == set(counts)
for site, count in counts.items():
    item = index['acquisitions'][site]
    assert item['count'] == count and fetch[site]['full_numeric_coverage']
    assert sha(R / item['terrain']) == item['sha256']
    assert sha(R / item['features']) == item['features_sha256']
    assert item['geographic_context_cells'] == 1690000 and item['study_numeric_area_km2'] == 2500
    assert item['study_eligible_area_km2'] is None and not item['qualified']
assert [job['id'] for job in ctl['jobs']] == ['fetch_r1', 'fetch_r2', 'verify_r1']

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
assert 'lp_district_procurement_dp20' not in ledger

owners = []
for job in ctl['jobs']:
    assert sha(R / job['worker']) == job['sha256']
    path = D / (job['id'] + '_owner.result.json')
    result = read(path)
    assert read(Path(result['start_record']))['limits']['wall_seconds'] == job['wall_seconds']
    assert result['accounting']['active_processes'] == 0 and result['elapsed_seconds'] <= job['wall_seconds'] <= 600
    assert result['accounting']['applied_memory_limit_bytes'] == 4294967296
    assert not any(row.get('result') == str(path) for row in ledger['owners'])
    assert result['exit_code'] == 0 and result['logical_output_bytes'] <= job['output_bytes']
    owners.append(dict(result=str(path), seconds=result['elapsed_seconds'], state=result['state'],
                       exit_code=result['exit_code'], active_processes=0,
                       peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],
                       source='codex_dp20', authority='D-53_bounded_procurement'))
assert len(set(row['result'] for row in owners)) == len(owners) == len(list(D.glob('*_owner.start.json'))) == len(list(D.glob('*_owner.result.json'))) == 3
owned = sum(row['seconds'] for row in owners)
assert 0 < owned <= ctl['owned_seconds_cap']
unused = ctl['owned_seconds_cap'] - owned
plan = ledger['production_focused_plan_20261106']
allowance = plan['allowance_replacement_20261108']
balance = allowance['close_20261109']
assert balance['owned_seconds_remaining'] == .83 and free >= ledger['min_free_bytes']
assert ledger['candidate_attempts_used'] == ledger['candidate_attempts_max'] == 23
assert balance['comparison_layouts_used_cumulative'] == 202 and allowance['comparison_layouts_cumulative_ceiling'] == 162
assert balance['new_output_bytes_remaining'] == approval['storage_available_before_bytes'] and balance['comparison_layouts_remaining'] == 0

extras = ['ChatGPT/world_model/LP_DISTRICT_CARVER_ARCHITECTURE_2026-11-20.md']
paths = sorted(p for p in D.rglob('*') if p.is_file() and p not in (ip, sp) and not p.name.endswith('.dp20.tmp'))
entries = [dict(path=p.relative_to(R).as_posix(), bytes=p.stat().st_size, sha256=sha(p)) for p in paths + [R / rel for rel in extras]]
growth = []
for name in ('AGENTS.md', 'README.md', 'CEAROI_CLAUDE_TO_CODEX_HANDOFF_2026-11-20.md',
             'ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md'):
    path = R / name
    before = int(subprocess.check_output(['git', 'cat-file', '-s', '9bc37ac87:' + name], cwd=R))
    growth.append(dict(path=name, before_bytes=before, bytes=path.stat().st_size,
                       charged_growth=max(0, path.stat().st_size-before), sha256=sha(path)))
inventory_raw = encode(dict(written_utc=stamp, files=entries, tracked_growth=growth,
                            note='Includes complete GIS payloads, raw responses, two recovery copies, administrative metadata and the architecture plan.'))
base_charge = sum(v['bytes'] for v in entries) + sum(v['charged_growth'] for v in growth) + len(inventory_raw)
summary = dict(written_utc=stamp, state='CLOSED', owners=len(owners), owned_seconds=owned,
               owned_seconds_released=ctl['owned_seconds_cap'], unused_seconds_expired=unused,
               storage_cap_from_existing=ctl['retained_bytes_cap'], new_storage_authorized=0,
               eligible_area_measured=False, acquired_feature_records=counts, terrain_grids=2,
               verified_existing_grids=29, verified_existing_marine_controls=12, independent_readback=True,
               attempts_used=23, attempts_allowed=23, layouts_used=202, layouts_allowed=162, historical_layout_overrun=40,
               new_attempts=0, new_layouts=0, ordinary_non_test_seconds_remaining=.83, scientific_acceptance=False,
               source_admission=False, range_movement=False, preowner_failure='PowerShell parse failure before first owner, recorded in PREOWNER_PARSE_FAILED.txt',
               preowner_reported_shell_seconds=.2653276, nonowner_time='Administrative and authoring time unmetered. Pre-owner failure created no owner.',
               new_payload_bytes=0, remaining_output_bytes=0)
# The exceptional grant expires with this round. Only consumed seconds increase
# the accounting cap, leaving ordinary execution authority unchanged.
ledger['new_owned_seconds_cap'] += ctl['owned_seconds_cap'] - unused
ledger['owners'].extend(owners); ledger['new_owned_seconds'] += owned
ledger['new_execution_seconds_charged'] = ledger['new_owned_seconds'] + ledger['unowned_failed_launch_seconds'] + ledger['non_owner_advisory_seconds_charged']
ledger['new_execution_seconds_remaining'] = ledger['new_owned_seconds_cap'] - ledger['new_execution_seconds_charged']
plan['charged_seconds_this_cycle'] += owned; plan['execution_remaining_seconds'] = ledger['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle'] = round(balance['charged_seconds_receiving_join_cycle'] + owned, 2)
allowance['charged_since_approval_seconds'] = round(allowance['charged_since_approval_seconds'] + owned, 2)
ledger['new_payload_inventories'].append(str(ip))
ledger['lp_district_procurement_dp20'] = dict(checkpoint=str(sp), inventory=str(ip), authority='D-53',
    approval=str(D / 'APPROVAL.json'), record=extras[0], owned_seconds_released=ctl['owned_seconds_cap'],
    owned_seconds_consumed=owned, unused_seconds_expired=unused, byte_cap_from_existing=ctl['retained_bytes_cap'],
    storage_credit_bytes=0, ordinary_seconds_remaining=.83)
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
assert 0 < charge <= ctl['retained_bytes_cap'] and summary['remaining_output_bytes'] > 0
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
