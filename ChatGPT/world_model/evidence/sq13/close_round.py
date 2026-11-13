"""Administrative CAS closure using the established ledger and inventory path."""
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
    temp = p.with_name(p.name + '.sq13.tmp')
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
assert len(j['owners']) == 921
assert cl['owned_seconds_remaining'] == 489.77 and cl['new_output_bytes_remaining'] == 4025548253
assert j['candidate_attempts_used'] == 15 and cl['comparison_layouts_used_cumulative'] == 191
assert al['comparison_layouts_cumulative_ceiling'] == 151
tests = read(D / 'checks_r1/out/TESTS.json')
assert tests['passed'] and tests['tests_run'] == 395 and tests['skipped'] == []
for source in tests['test_sources']:
    assert sha(R / 'ChatGPT/world_model' / source['path']) == source['sha256']
verify = read(D / 'verify_r1/out/VERIFY.json')
assert verify['passed'] and len(verify['failed_responses']) == 4
assert verify['qualified_examples'] == verify['qualified_banks'] == verify['admitted_area_km2'] == 0
owners = []
for p in sorted(D.glob('*_owner.result.json')):
    v = read(p)
    assert v['accounting']['active_processes'] == 0 and v['exit_code'] == 0
    assert not any(old.get('result') == str(p) for old in j['owners'])
    owners.append(dict(result=str(p), seconds=v['elapsed_seconds'], state=v['state'], exit_code=v['exit_code'],
        active_processes=0, peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],
        source='codex_retained_source_imagery_qualification'))
assert len(owners) == 5
owned_spent = sum(x['seconds'] for x in owners)
preowner_spent = ctl['unowned_failed_launch_seconds']
assert preowner_spent == 1
spent = owned_spent + preowner_spent
remaining = round(cl['owned_seconds_remaining'] - spent, 2)
assert spent < ctl['reservation_owned_seconds'] and remaining > 0
plan = read(D / 'NEXT_ROUND_PLAN.json')
assert sum(s['wall_seconds'] for s in plan['stages']) == plan['owned_seconds_reservation'] == 840
assert remaining + plan['requested_additional_owned_seconds'] >= 840
stamp = datetime.now(timezone.utc).isoformat()
O.mkdir()
for i,p in enumerate((lp,rp)):
    shutil.copy2(p, O / f'before_{i}_{p.name}')
for job in ctl['jobs']:
    v = read(D / (job['id'] + '_owner.result.json'))
    assert sha(R / job['worker']) == job['sha256']
    job.update(status=v['state'], elapsed_seconds=v['elapsed_seconds'])
ctl.update(status='RETAINED_SOURCE_SCREEN_COMPLETE_QUALIFICATION_INCOMPLETE', closed_utc=stamp,
    owned_seconds_charged=owned_spent, execution_seconds_charged=spent, owned_seconds_remaining=remaining, new_layouts=0, new_terrain_attempts=0,
    tests_passed=395, tests_skipped=0, retained_http_failures=4, source_admissions=0)
save(D / 'CONTROL.json',ctl)
record = R / 'ChatGPT/world_model/RETAINED_SOURCE_SCREENING_2026-11-13.md'
pointer = ('**13 November - retained-source imagery checked; qualification still open.** '
    'All eleven rosters remain approved. Western Cascades, Flat Tops and Canterbury source hashes and date/resolution lineage are unchanged. '
    'The inspected Flat Tops provider overview uses 22 September 2019 imagery and covers 50.505781 percent of its pixels; the northern gap is missing batch coverage, not an exclusion mask. '
    'The checksum-verified simplified Canterbury 2024 capture boundary covers all 997,209 complete 50 m numeric study cells (2,493.0225 projected km2); actual imagery pixels and exact coverage remain unverified. '
    'Four HTTP timeouts are retained, including the Canterbury geology query and one reduced follow-up. No geology polygons, role masks, source admission or new qualified bank. '
    f'All five owners and one pre-owner launch-refusal second are charged; 395 local tests pass, zero skips; {remaining:.2f} owned seconds remain. '
    'Attempts remain 15/15; layouts remain 191 against allowance 151, preserving the historical 40 overrun. '
    'A concrete 840-second next source pass proposes +600 seconds and 150 MB from existing output allowance, with no terrain or layout; that increase is not yet approved. '
    'Full 50 m LP remains held. Record: ChatGPT/world_model/RETAINED_SOURCE_SCREENING_2026-11-13.md.')
docs = ['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p = R / rel
    raw = p.read_bytes()
    bom = b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    nl = b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
base = record.read_bytes()
paths = {p for p in D.rglob('*') if p.is_file()} | {record} | {R/x for x in docs+['README.md']}
entries = [dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
ip,sp = O/'RETENTION.json',O/'CHECKPOINT.json'
charge = inventory_size = 0
summary = dict(written_utc=stamp, owners_reconciled=5, retained_failed_owners=0, retained_http_failures=4,
    owned_seconds_charged=owned_spent, unowned_failed_launch_seconds=preowner_spent, execution_seconds_charged=spent,
    remaining_seconds=remaining, tests=395, tests_passed=395, skips=0,
    full_suite_passed=True, source_grids_checked=3, newly_qualified_examples=0, qualified_new_banks=0,
    source_admissions=0, new_layouts=0, cumulative_layouts=191, recorded_layout_ceiling=151,
    historical_overrun=40, new_terrain_attempts=0, production_manifest_unchanged=True, full_lp_plate_held=True,
    next='Prepared 840-second imagery/role/uncertainty pass requires +600 owned seconds. No additional storage, terrain attempt or layout is requested. No further automatic query to the twice-failed GNS endpoint.')
capacity = cl['new_output_bytes_remaining']
for _ in range(16):
    tail = (f'\n## Closed resource checkpoint\n\nAll five owners are closed. Four failed HTTP requests remain in the successful bounded workers and are included in their elapsed charges. '
        f'Exact spend: {owned_spent:.9f} owned seconds plus one pre-owner sandbox launch-refusal second; **{remaining:.2f} seconds remain**. '
        f'Conservatively inventoried new/changed payload: {charge:,} bytes; **{capacity-charge:,} bytes remain**. '
        'All 395 local tests pass with zero skips. No terrain attempt or review layout was used. '
        'The next plan requests +600 seconds; no increase is assumed. Publication status is supplied by the subsequent GitHub PR and exact-head CI checks.\n')
    write(record,base+tail.encode())
    item = next(x for x in entries if x['path'] == record.relative_to(R).as_posix())
    item.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
    raw = (json.dumps(summary,indent=2)+'\n').encode()
    total = sum(x['bytes'] for x in entries)+len(raw)+inventory_size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],
        inventory_bytes=inventory_size,new_payload_bytes=total,active_owners_uncharged=[]))
    actual = ip.stat().st_size
    if actual == inventory_size and total == charge:
        break
    inventory_size=actual
    charge=sum(x['bytes'] for x in entries)+len(raw)+actual
else:
    raise AssertionError('Inventory did not stabilize')
write(sp,raw)
assert 0 < charge < ctl['reservation_output_bytes'] and charge < capacity
j['owners'].extend(owners)
j['new_owned_seconds']+=owned_spent
j['unowned_failed_launch_seconds']+=preowner_spent
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=spent
fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+spent,2)
cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+spent,2)
al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-spent,2)
j['new_cycle_payload_bytes']+=charge
j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge
al['new_output_bytes_remaining_at_record']-=charge
j['retained_source_screening_20261113']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),
    next_plan=str(D/'NEXT_ROUND_PLAN.json'),next=summary['next'])
j['qualification_round_20261110']['next']=summary['next']
j['status']=fp['status']='RETAINED_SOURCE_SCREEN_COMPLETE_QUALIFICATION_INCOMPLETE'
j['written_utc']=stamp
free=shutil.disk_usage(R).free
assert free>=j['min_free_bytes'] and ret['new_payload_bytes_since_audit']+charge<50000000000
assert [sha(lp),sha(rp)]==before
save(lp,j)
ret.update(new_payload_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge,current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp))
save(rp,ret)
print(json.dumps(summary,indent=2))
