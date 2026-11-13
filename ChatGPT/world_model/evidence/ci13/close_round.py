"""Close the approved source pass with owner receipts and CAS ledger updates."""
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
    temp = p.with_name(p.name + '.ci13.tmp')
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
assert len(j['owners']) == 938
assert cl['owned_seconds_remaining'] == 532.09 and cl['new_output_bytes_remaining'] == 3952976051
assert j['candidate_attempts_used'] == 15 and cl['comparison_layouts_used_cumulative'] == 191
assert al['comparison_layouts_cumulative_ceiling'] == 151
tests = read(D / 'checks_r1/out/TESTS.json')
assert tests['passed'] and tests['tests_run'] == 395 and tests['skipped'] == []
for source in tests['test_sources']:
    assert sha(R / 'ChatGPT/world_model' / source['path']) == source['sha256']
verify = read(D / 'verify_r1/out/VERIFY.json')
lineage = read(D / 'lineage_r1/out/REPORT.json')
assert verify['passed'] and verify['complete_request_set']
assert verify['metadata_verified'] == verify['image_tiles_read'] == 345
assert verify['independently_checked_image_pixels'] == 4131056
assert verify['complete_overview_study_cells'] == verify['study_cells'] == 997209
assert verify['qualified_examples'] == verify['qualified_banks'] == verify['admitted_area_km2'] == 0
assert lineage['passed'] and lineage['retained_collections'] == 9
for collection in lineage['collections']:
    assert collection['status'] == 'RETAINED'
    assert sha(R / collection['path']) == collection['sha256']
assert sha(R / 'ChatGPT/world_model/profiles/lp_production_manifest_v6.json') == ctl['production_manifest_sha256']
plan = read(D / 'NEXT_ROUND_PLAN.json')
assert plan['status'] == 'PROPOSED_NOT_AUTHORIZED' and plan['requested_additional_owned_seconds'] == 600
assert sum(x['wall_seconds'] for x in plan['stages']) == plan['owned_seconds_reservation'] == 840
owners = []
for p in sorted(D.glob('*_owner.result.json')):
    v = read(p)
    assert v['accounting']['active_processes'] == 0 and v['exit_code'] == 0
    assert not any(old.get('result') == str(p) for old in j['owners'])
    owners.append(dict(result=str(p), seconds=v['elapsed_seconds'], state=v['state'], exit_code=v['exit_code'],
        active_processes=0, peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],
        source='codex_canterbury_imagery_completion'))
assert len(owners) == len(ctl['jobs']) == 4
owned_spent = sum(x['seconds'] for x in owners)
preowner_spent = ctl['unowned_failed_launch_seconds']
assert preowner_spent == 0
spent = owned_spent + preowner_spent
remaining = round(cl['owned_seconds_remaining'] - spent, 2)
assert spent < ctl['reservation_owned_seconds'] == 525 and remaining == plan['starting_balance_after_ci13_seconds'] == 257.79
assert remaining + plan['requested_additional_owned_seconds'] >= plan['owned_seconds_reservation']
stamp = datetime.now(timezone.utc).isoformat()
O.mkdir()
for i, p in enumerate((lp, rp)):
    shutil.copy2(p, O / f'before_{i}_{p.name}')
for job in ctl['jobs']:
    v = read(D / (job['id'] + '_owner.result.json'))
    assert sha(R / job['worker']) == job['sha256']
    job.update(status=v['state'], elapsed_seconds=v['elapsed_seconds'])
ctl.update(status='CANTERBURY_OVERVIEW_COMPLETE_QUALIFICATION_INCOMPLETE', closed_utc=stamp,
    owned_seconds_charged=owned_spent, execution_seconds_charged=spent, owned_seconds_remaining=remaining,
    new_layouts=0, new_terrain_attempts=0, tests_passed=395, tests_skipped=0,
    retained_http_failures=0, rejected_provisional_passes=0, source_admissions=0)
save(D / 'CONTROL.json', ctl)
record = R / 'ChatGPT/world_model/CANTERBURY_IMAGERY_COMPLETION_2026-11-13.md'
pointer = ('**13 November - Canterbury dated imagery complete; source qualification still open.** '
    'The continued pass verifies all 345 image metadata records and reads every tile, preserving previous observed pixels exactly. '
    'Independent verification checks all 4,131,056 image pixels and complete overview support for all 997,209 retained 50 m study cells (2,493.0225 projected km2). '
    'The image is inspected; agricultural works, settlements, water, glacial overprint and uncertain role contacts still need explicit screening. '
    'Nine survey collections in the national DEM parent lineage are retained; their 584 underlying item links are not yet attributed to study pixels. '
    f'All four owners are closed; 395 local tests pass, zero skips; {remaining:.2f} owned seconds remain. '
    'No new example or bank admission, terrain attempt or layout. Attempts remain 15/15; layouts 191 against allowance 151 preserve the historical 40 overrun. '
    'A concrete next pass proposes +600 seconds and one layout for Canterbury D02-front/D11 role, exclusion and source-use qualification; 100 MB comes from existing storage. '
    'That new request is not yet approved. The late confirmation of the earlier +600 was not credited twice. Full LP remains held. '
    'Record: ChatGPT/world_model/CANTERBURY_IMAGERY_COMPLETION_2026-11-13.md.')
docs = ['AGENTS.md', 'AUTHOR_DECISION_QUEUE.md', 'CEAROI_CURRENT_STATE_MANIFEST.md', 'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p = R / rel
    raw = p.read_bytes()
    bom = b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    nl = b'\r\n' if b'\r\n' in raw else b'\n'
    write(p, bom + pointer.encode() + nl * 2 + raw[len(bom):])
base = record.read_bytes()
paths = {p for p in D.rglob('*') if p.is_file()} | {record} | {R / x for x in docs + ['README.md']}
entries = [dict(path=p.relative_to(R).as_posix(), bytes=p.stat().st_size, sha256=sha(p)) for p in sorted(paths)]
ip, sp = O / 'RETENTION.json', O / 'CHECKPOINT.json'
charge = inventory_size = 0
next_work = ('Prepared 840-second Canterbury source-use and role/exclusion pass requests +600 processing seconds and one review layout, '
    'using 100 MB from existing storage. It includes 180 seconds survey attribution, 240 masks, 60 verification, 60 rendering and 300 tests. '
    'No new terrain attempt, elevation download or footprint expansion. This new request is not yet approved; do not double-credit the previous +600 approval.')
summary = dict(written_utc=stamp, owners_reconciled=4, retained_failed_owners=0, retained_http_failures=0,
    rejected_provisional_passes=0, owned_seconds_charged=owned_spent, unowned_failed_launch_seconds=preowner_spent,
    execution_seconds_charged=spent, remaining_seconds=remaining, tests=395, tests_passed=395, skips=0,
    full_suite_passed=True, verified_image_metadata=345, image_tiles_read=345,
    independently_checked_image_pixels=4131056, complete_overview_study_cells=997209,
    projected_overview_study_km2=2493.0225, survey_collections_retained=9,
    newly_qualified_examples=0, qualified_new_banks=0, source_admissions=0,
    new_layouts=0, cumulative_layouts=191, recorded_layout_ceiling=151, historical_overrun=40,
    new_terrain_attempts=0, production_manifest_unchanged=True, full_lp_plate_held=True,
    proposed_additional_seconds=600, proposed_additional_layouts=1, next=next_work)
capacity = cl['new_output_bytes_remaining']
for _ in range(16):
    tail = (f'\n## Closed resource checkpoint\n\nAll four owners are closed. No HTTP request, tile read or owned worker failed in this round. '
        f'Exact spend: {owned_spent:.9f} owned seconds; no pre-owner launch charge. **{remaining:.2f} seconds remain**. '
        f'Conservatively inventoried new/changed payload: {charge:,} bytes; **{capacity-charge:,} bytes remain**. '
        'All 395 local tests pass with zero skips under the existing 300-second cap. No terrain attempt or review layout was used. '
        'The next 840-second plan requests +600 seconds and one layout; no new allowance is assumed. Publication status is supplied by the subsequent GitHub PR and exact-head CI checks.\n')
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
j['new_owned_seconds'] += owned_spent
j['unowned_failed_launch_seconds'] += preowner_spent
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
j['canterbury_imagery_completion_20261113'] = dict(record=str(record), checkpoint=str(sp), inventory=str(ip), next_plan=str(D / 'NEXT_ROUND_PLAN.json'), next=next_work)
j['qualification_round_20261110']['next'] = next_work
j['status'] = fp['status'] = 'CANTERBURY_OVERVIEW_COMPLETE_QUALIFICATION_INCOMPLETE'
j['written_utc'] = stamp
free = shutil.disk_usage(R).free
assert free >= j['min_free_bytes'] and ret['new_payload_bytes_since_audit'] + charge < 50000000000
assert [sha(lp), sha(rp)] == before
save(lp, j)
ret.update(new_payload_bytes_since_audit=ret['new_payload_bytes_since_audit'] + charge, current_free_disk_bytes=free, written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip), sha256=sha(ip), new_payload_bytes=charge, new_file_count=len(entries)+2, written_utc=stamp))
save(rp, ret)
print(json.dumps(summary, indent=2))
