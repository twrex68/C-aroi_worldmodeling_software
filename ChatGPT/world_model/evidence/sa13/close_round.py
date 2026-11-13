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
    temp = p.with_name(p.name + '.sa13.tmp')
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
assert len(j['owners']) == 926
assert cl['owned_seconds_remaining'] == 880.07 and cl['new_output_bytes_remaining'] == 4015744170
assert j['candidate_attempts_used'] == 15 and cl['comparison_layouts_used_cumulative'] == 191
assert al['comparison_layouts_cumulative_ceiling'] == 151
tests = read(D / 'checks_r1/out/TESTS.json')
assert tests['passed'] and tests['tests_run'] == 395 and tests['skipped'] == []
for source in tests['test_sources']:
    assert sha(R / 'ChatGPT/world_model' / source['path']) == source['sha256']
verify = read(D / 'verify_r1/out/VERIFY.json')
roles = read(D / 'roles_r2/out/REPORT.json')
assert verify['passed'] and len(verify['request_failures']) == 5
assert roles['qualified_examples'] == roles['qualified_banks'] == roles['admitted_area_km2'] == 0
assert verify['canterbury_metadata_verified'] == 112 and verify['canterbury_raster_tiles_read'] == 46
assert len(verify['sources']) == 2 and len(verify['corrected_failures']) == 2
owners = []
for p in sorted(D.glob('*_owner.result.json')):
    v = read(p)
    assert v['accounting']['active_processes'] == 0 and v['exit_code'] == 0
    assert not any(old.get('result') == str(p) for old in j['owners'])
    owners.append(dict(result=str(p), seconds=v['elapsed_seconds'], state=v['state'], exit_code=v['exit_code'],
        active_processes=0, peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],
        source='codex_source_role_qualification'))
assert len(owners) == len(ctl['jobs']) == 12
owned_spent = sum(x['seconds'] for x in owners)
preowner_spent = ctl['unowned_failed_launch_seconds']
assert preowner_spent == 0
spent = owned_spent + preowner_spent
remaining = round(cl['owned_seconds_remaining'] - spent, 2)
assert spent < ctl['reservation_owned_seconds'] == 840 and remaining >= 300
stamp = datetime.now(timezone.utc).isoformat()
O.mkdir()
for i, p in enumerate((lp, rp)):
    shutil.copy2(p, O / f'before_{i}_{p.name}')
for job in ctl['jobs']:
    v = read(D / (job['id'] + '_owner.result.json'))
    assert sha(R / job['worker']) == job['sha256']
    job.update(status=v['state'], elapsed_seconds=v['elapsed_seconds'])
ctl.update(status='MAPPED_ROLES_VERIFIED_QUALIFICATION_INCOMPLETE', closed_utc=stamp,
    owned_seconds_charged=owned_spent, execution_seconds_charged=spent, owned_seconds_remaining=remaining,
    new_layouts=0, new_terrain_attempts=0, tests_passed=395, tests_skipped=0,
    retained_http_failures=5, rejected_provisional_passes=2, source_admissions=0)
save(D / 'CONTROL.json', ctl)
record = R / 'ChatGPT/world_model/SOURCE_ROLE_QUALIFICATION_2026-11-13.md'
pointer = ('**13 November - mapped source roles verified; qualification remains open.** '
    'The approved +600-second pass recovers complete bounded geology queries: Western Cascades 1,093 features and Canterbury 490. '
    'Provisional 50 m masks separate older Western Cascade volcanic candidates (1,285.9175 projected km2) and Canterbury mapped fans (106.5375 km2) from other roles and holds; these are not admitted areas. '
    'Independent readback checks both source grids, masks, counts and 4,096 geographic points. '
    'Flat Tops imagery covers 61.201549 percent of its overview pixels. Direct Canterbury 2024 imagery reads 46 tiles from 112 verified metadata records, covering 12.264225 percent of its bounding image. '
    'Partial image acquisition is not occlusion or eligible area. Western Cascades exports time out; Flat Tops local boundaries and all source-specific uncertainty remain open. '
    'Five HTTP failures and two corrected provisional passes remain retained and charged. '
    f'All 12 owners are closed; 395 local tests pass, zero skips; {remaining:.2f} owned seconds remain. '
    'No new qualified example, bank, terrain attempt or layout; manifest v6 is unchanged. Attempts remain 15/15; layouts 191 against allowance 151 preserve the historical 40 overrun. '
    'Full 50 m LP remains held. No further approval of the eleven accepted rosters is needed. Record: ChatGPT/world_model/SOURCE_ROLE_QUALIFICATION_2026-11-13.md.')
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
next_work = ('Continue approved source qualification: resume direct LINZ imagery from verified metadata with explicit remaining-tile accounting; '
    'review a materially different bounded US imagery route and acquire Flat Tops role boundaries; resolve uncertainty and permitted uses before admission. '
    'Reserve the full 300-second test cap before any new owned pass. No automatic repeat of failed full-window US exports or the twice-failed original GNS endpoint. '
    'No new resource, terrain or layout approval requested at this checkpoint.')
summary = dict(written_utc=stamp, owners_reconciled=12, retained_failed_owners=0, retained_http_failures=5,
    rejected_provisional_passes=2, owned_seconds_charged=owned_spent, unowned_failed_launch_seconds=preowner_spent,
    execution_seconds_charged=spent, remaining_seconds=remaining, tests=395, tests_passed=395, skips=0,
    full_suite_passed=True, provisional_role_masks=2, geology_features=1583, independent_geographic_points=4096,
    verified_canterbury_metadata=112, canterbury_raster_tiles_read=46,
    newly_qualified_examples=0, qualified_new_banks=0, source_admissions=0,
    new_layouts=0, cumulative_layouts=191, recorded_layout_ceiling=151, historical_overrun=40,
    new_terrain_attempts=0, production_manifest_unchanged=True, full_lp_plate_held=True, next=next_work)
capacity = cl['new_output_bytes_remaining']
for _ in range(16):
    tail = (f'\n## Closed resource checkpoint\n\nAll 12 owners are closed. Five failed HTTP requests and both rejected provisional passes are included in their elapsed charges. '
        f'Exact spend: {owned_spent:.9f} owned seconds; no pre-owner launch charge. **{remaining:.2f} seconds remain**. '
        f'Conservatively inventoried new/changed payload: {charge:,} bytes; **{capacity-charge:,} bytes remain**. '
        'All 395 local tests pass with zero skips under the existing 300-second cap. No terrain attempt or review layout was used. '
        'No additional resource approval is requested at this checkpoint. Publication status is supplied by the subsequent GitHub PR and exact-head CI checks.\n')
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
j['source_role_qualification_20261113'] = dict(record=str(record), checkpoint=str(sp), inventory=str(ip), next=next_work)
j['qualification_round_20261110']['next'] = next_work
j['status'] = fp['status'] = 'MAPPED_ROLES_VERIFIED_QUALIFICATION_INCOMPLETE'
j['written_utc'] = stamp
free = shutil.disk_usage(R).free
assert free >= j['min_free_bytes'] and ret['new_payload_bytes_since_audit'] + charge < 50000000000
assert [sha(lp), sha(rp)] == before
save(lp, j)
ret.update(new_payload_bytes_since_audit=ret['new_payload_bytes_since_audit'] + charge, current_free_disk_bytes=free, written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip), sha256=sha(ip), new_payload_bytes=charge, new_file_count=len(entries)+2, written_utc=stamp))
save(rp, ret)
print(json.dumps(summary, indent=2))
