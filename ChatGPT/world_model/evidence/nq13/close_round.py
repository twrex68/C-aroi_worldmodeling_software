"""Administrative CAS closure; no numerical work, network or terrain launch."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil

D = Path(__file__).resolve().parent
R = D.parents[3]
O = D / 'checkpoint'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def write(p, raw):
    temp = p.with_name(p.name + '.nq13.tmp')
    with temp.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, p)


def save(p, value):
    before = p.read_bytes() if p.exists() else b''
    raw = (json.dumps(value, indent=2, ensure_ascii=False) + '\n').encode()
    if b'\r\n' in before:
        raw = raw.replace(b'\n', b'\r\n')
    write(p, (b'\xef\xbb\xbf' if before.startswith(b'\xef\xbb\xbf') else b'') + raw)


ctl = read(D / 'CONTROL.json')
lp = R / 'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp = R / 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before = [sha(lp), sha(rp)]
assert before == [ctl['ledger_before_sha256'], ctl['retention_before_sha256']]
j, ret = read(lp), read(rp)
fp = j['production_focused_plan_20261106']
al = fp['allowance_replacement_20261108']
cl = al['close_20261109']
assert len(j['owners']) == 913
assert cl['owned_seconds_remaining'] == 823.99 and cl['new_output_bytes_remaining'] == 4030686241
assert j['candidate_attempts_used'] == 15 and cl['comparison_layouts_used_cumulative'] == 191
assert al['comparison_layouts_cumulative_ceiling'] == 151
tests = read(D / 'checks_r1/out/TESTS.json')
assert tests['passed'] and tests['tests_run'] == 395 and tests['skipped'] == []
for source in tests['test_sources']:
    assert sha(R / 'ChatGPT/world_model' / source['path']) == source['sha256']
assert read(D / 'verify_r1/out/VERIFY.json')['passed']
assert read(D / 'retained_r1/out/RETAINED_QUALIFICATION.json')['complete']
owners = []
for p in sorted(D.glob('*_owner.result.json')):
    v = read(p)
    assert v['accounting']['active_processes'] == 0
    assert not any(old.get('result') == str(p) for old in j['owners'])
    expected_failure = p.name.startswith(('nested_', 'regression_red_', 'ruby_'))
    assert v['exit_code'] == int(expected_failure)
    owners.append(dict(result=str(p), seconds=v['elapsed_seconds'], state=v['state'], exit_code=v['exit_code'],
        active_processes=0, peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],
        source='codex_roster_qualification_and_supervisor_repair'))
assert len(owners) == 8 and sum(x['exit_code'] for x in owners) == 4
spent = sum(x['seconds'] for x in owners)
remaining = round(cl['owned_seconds_remaining'] - spent, 2)
assert spent < ctl['reservation_owned_seconds'] and remaining > 0
stamp = datetime.now(timezone.utc).isoformat()
O.mkdir()
for i, p in enumerate((lp, rp)):
    shutil.copy2(p, O / f'before_{i}_{p.name}')
for job in ctl['jobs']:
    v = read(D / (job['id'] + '_owner.result.json'))
    job.update(status=v['state'], elapsed_seconds=v['elapsed_seconds'])
ctl.update(status='ROSTERS_APPROVED_SUPERVISOR_REPAIRED_QUALIFICATION_INCOMPLETE', closed_utc=stamp,
    owned_seconds_charged=spent, owned_seconds_remaining=remaining, new_layouts=0, new_terrain_attempts=0,
    tests_passed=395, tests_skipped=0, fine_acquisition_attempts=2, acquired_elevation_bytes=0)
save(D / 'CONTROL.json', ctl)
record = R / 'ChatGPT/world_model/ROSTER_QUALIFICATION_AND_SUPERVISOR_REPAIR_2026-11-13.md'
pointer = ('**13 November - all eleven rosters approved; supervisor repaired; source qualification continues.** '
    'Author approves all eleven roster pages and proposed windows, with no repeat content decision required. '
    'Independent checks bind the unchanged pages/catalogues and all 29 retained grids. '
    'Napf has 574 successfully read tiles from a 2,859-tile catalogue; 99.52 percent of missing cell centres lie in unattempted tiles and the remainder within 25 m of read-tile edges. '
    'Maniototo has a retained lidar survey-coverage gap, not a project occlusion mask; its compressional D06 rejection remains independent. '
    'The full-suite startup failure is reproduced as WinError 1816 from an extra Windows venv launcher exceeding the existing eight-process job quota. '
    'Run the existing suite in the owned worker process. Limits and the four-second readiness gate are unchanged; null-completion failure reporting and retained diagnostics are repaired. '
    '395 local tests pass, zero skips. Two bounded Ruby Valley catalogue requests return HTTP 504; no new elevation data or bank admission. '
    f'All eight owners are closed and charged, including four retained failures; {remaining:.2f} owned seconds remain. '
    'Attempts stay 15/15. Layouts stay 191 against allowance 151, with the prior 40 overrun preserved and none available. '
    'Dated imagery, role/exclusion masks, uncertainty, source-use and bank diversity remain open before the held full 50 m LP plate. '
    'Record: ChatGPT/world_model/ROSTER_QUALIFICATION_AND_SUPERVISOR_REPAIR_2026-11-13.md.')
docs = ['AGENTS.md', 'AUTHOR_DECISION_QUEUE.md', 'CEAROI_CURRENT_STATE_MANIFEST.md', 'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p = R / rel
    raw = p.read_bytes()
    bom = b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    nl = b'\r\n' if b'\r\n' in raw else b'\n'
    write(p, bom + pointer.encode() + nl * 2 + raw[len(bom):])
base = record.read_bytes()
paths = {p for p in D.rglob('*') if p.is_file()} | {record} | {R / x for x in docs + [
    'README.md', 'ChatGPT/world_model/TESTING.md', 'ChatGPT/world_model/tests/test_supervisor.py',
    'ChatGPT/world_model/tools/run_supervisor_fixture_v1.py']}
entries = [dict(path=p.relative_to(R).as_posix(), bytes=p.stat().st_size, sha256=sha(p)) for p in sorted(paths)]
ip, sp = O / 'RETENTION.json', O / 'CHECKPOINT.json'
charge = inventory_size = 0
summary = dict(written_utc=stamp, owners_reconciled=8, retained_failed_owners=4, owned_seconds_charged=spent,
    remaining_seconds=remaining, tests=395, tests_passed=395, skips=0, full_suite_passed=True,
    approved_rosters=11, retained_grids_checked=29, qualified_new_banks=0, source_admissions=0,
    new_layouts=0, cumulative_layouts=191, recorded_layout_ceiling=151, historical_overrun=40,
    new_terrain_attempts=0, acquired_elevation_bytes=0, catalogue_http_504_failures=2,
    production_manifest_unchanged=True, full_lp_plate_held=True,
    next='Continue dated-imagery, role and uncertainty qualification on retained preferred sources; resolve bounded D06/D13 numeric access. No automatic repeat of the failed USGS queries or new terrain/layout allowance.')
capacity = cl['new_output_bytes_remaining']
for _ in range(16):
    tail = (f'\n## Closed resource checkpoint\n\nAll eight owners are closed, including four retained failures. '
        f'Exact spend: {spent:.9f} owned seconds; **{remaining:.2f} seconds remain**. '
        f'Conservatively inventoried new/changed payload: {charge:,} bytes; **{capacity-charge:,} bytes remain**. '
        'No resource increase was requested or inferred. No new layout or terrain attempt was used. '
        'The prior 40-layout overrun remains explicit. The GitHub PR/CI record supplies subsequent publication status; local validation is complete.\n')
    write(record, base + tail.encode())
    item = next(x for x in entries if x['path'] == record.relative_to(R).as_posix())
    item.update(bytes=record.stat().st_size, sha256=sha(record))
    summary.update(new_payload_bytes=charge, remaining_output_bytes=capacity-charge)
    raw = (json.dumps(summary, indent=2) + '\n').encode()
    total = sum(x['bytes'] for x in entries) + len(raw) + inventory_size
    save(ip, dict(written_utc=stamp, files=entries + [dict(path=sp.relative_to(R).as_posix(), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())],
        inventory_bytes=inventory_size, new_payload_bytes=total, active_owners_uncharged=[]))
    actual = ip.stat().st_size
    if actual == inventory_size and total == charge:
        break
    inventory_size = actual
    charge = sum(x['bytes'] for x in entries) + len(raw) + actual
else:
    raise AssertionError('Inventory did not stabilize')
write(sp, raw)
assert 0 < charge < ctl['reservation_output_bytes'] and charge < capacity
j['owners'].extend(owners)
j['new_owned_seconds'] += spent
j['new_execution_seconds_charged'] = j['new_owned_seconds'] + j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining'] = j['new_owned_seconds_cap'] - j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle'] += spent
fp['execution_remaining_seconds'] = j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle'] = round(cl['charged_seconds_receiving_join_cycle'] + spent, 2)
cl['owned_seconds_remaining'] = remaining
al['charged_since_approval_seconds'] = round(al['charged_since_approval_seconds'] + spent, 2)
al['owned_seconds_remaining_at_record'] = round(al['owned_seconds_remaining_at_record'] - spent, 2)
j['new_cycle_payload_bytes'] += charge
j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle'] += charge
cl['new_output_bytes_remaining'] -= charge
al['new_output_bytes_remaining_at_record'] -= charge
j['roster_qualification_20261113'] = dict(record=str(record), checkpoint=str(sp), inventory=str(ip), approval=str(D / 'APPROVAL.json'), next=summary['next'])
j['qualification_round_20261110']['next'] = summary['next']
j['status'] = fp['status'] = 'ROSTERS_APPROVED_SUPERVISOR_FIXED_SOURCE_QUALIFICATION_INCOMPLETE'
j['written_utc'] = stamp
free = shutil.disk_usage(R).free
assert free >= j['min_free_bytes'] and ret['new_payload_bytes_since_audit'] + charge < 50000000000
assert [sha(lp), sha(rp)] == before
save(lp, j)
ret.update(new_payload_bytes_since_audit=ret['new_payload_bytes_since_audit'] + charge, current_free_disk_bytes=free, written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip), sha256=sha(ip), new_payload_bytes=charge,
    new_file_count=len(entries)+2, written_utc=stamp))
save(rp, ret)
print(json.dumps(summary, indent=2))
