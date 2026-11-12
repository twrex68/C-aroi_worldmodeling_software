"""Close the authorized Uruguay round with the existing atomic ledger recipe."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import shutil
import time
import uuid

R = Path(__file__).resolve().parents[4]
E = R/'ChatGPT/world_model/evidence'
B = E/'LP_R04_20261025'
S = R/'v3_new_world/modeling/scripts/_scratch'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def publish(p, raw):
    tmp = p.with_name(p.name+'.uruguay-close-'+uuid.uuid4().hex+'.tmp')
    with tmp.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    for attempt in range(8):
        try:
            os.replace(tmp, p)
            return
        except PermissionError:
            if attempt == 7:
                raise
            time.sleep(.15)

def save(p, doc):
    old = p.read_bytes() if p.exists() else b''
    nl = '\r\n' if b'\r\n' in old else '\n'
    raw = (json.dumps(doc, indent=2, ensure_ascii=False)+'\n').replace('\n', nl).encode()
    publish(p, (b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)

lp = B/'repair25_approved_cycle_20261101.json'
rp = R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j, ret = read(lp), read(rp)
fp = j['production_focused_plan_20261106']
al = fp['allowance_replacement_20261108']
cl = al['close_20261109']
assert len(j['owners']) == 648 and cl['owned_seconds_remaining'] == 1203.06
assert cl['new_output_bytes_remaining'] == 568240020 and cl['comparison_layouts_remaining'] == 3
proof = read(B/'uruguay_final_verify_20261111/out/REPORT.json')
receipt = read(B/'uruguay_final_receipts_20261111/out/REPORT.json')
proposal = read(B/'uruguay_final_mask_r2_20261111/out/REPORT.json')
tests = read(B/'uruguay_final_tests_20261111/out/TESTS.json')
plates = read(B/'uruguay_final_plates_r2_20261111/out/PLATES.json')
assert proof['passed'] and receipt['passed'] and proposal['proposed_addition_km2'] == 334.6
assert tests['passed'] and tests['tests_run'] == 309 and not tests['skipped']
assert plates['layouts_this_round'] == 3
owners = []
starts = sorted(E.glob('uruguay_final*_owner.start.json'))
for start in starts:
    p = start.with_name(start.name.replace('.start.json', '.result.json'))
    assert p.exists() and not any(o['result'] == str(p) for o in j['owners'])
    result = read(p)
    assert result['accounting']['active_processes'] == 0
    assert result['state'] in ('WORKER_EXITED', 'WORKER_FAILURE')
    owners.append(dict(result=str(p), seconds=result['elapsed_seconds'], state=result['state'],
                       active_processes=0, peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes']))
assert len(owners) == 15, len(owners)
used = sum(o['seconds'] for o in owners)
remaining = round(1203.06-used, 2)
assert remaining > 0
O = B/'uruguay_final_checkpoint_20261111'
O.mkdir()
stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
first = min(datetime.datetime.fromisoformat(read(p)['written_utc']) for p in starts)
wall = (datetime.datetime.fromisoformat(stamp)-first).total_seconds()
docs = ['AGENTS.md', 'AUTHOR_DECISION_QUEUE.md', 'CEAROI_CURRENT_STATE_MANIFEST.md',
        'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md',
        'ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md',
        'ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md',
        'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md']
for i, path in enumerate([lp, rp, R/'README.md']+[R/d for d in docs]):
    shutil.copy2(path, O/f'before_{i}_{path.name}')
pointer = (f'**11 November - Uruguay final exclusion proposal awaits confirmation.** The approved qualification round produced a '
           '334.600000 km2 proposed addition, reduced from the exact 578.805625 km2 held candidate. All 25 aerial tiles were inspected; '
           'mapped features, conservative ambiguity cuts and independent mask/raw-image registration checks pass. '
           'All eight accepted masks and source heights are unchanged. A1 admission stays 6,920.196875 km2, deficit 853.803125 km2; '
           'if the two final plates are confirmed, total area becomes 7,254.796875 km2, deficit 519.203125 km2, USGS 88.44 percent '
           '(currently 92.72 percent). This adds no distinct example. Spanish MDT25 viability probes succeed at both approved centres; '
           'native-grid phase, range-unit metadata, datum/release and broader qualification remain open. '
           f'All 15 owners are closed, including the first plate manifest failure; {remaining:.2f} owned seconds remain. '
           'Three layouts charged including one replacement: 109/109, zero remain; attempts 7/14. '
           'Full local suite: 309 tests, zero skips. Final plates, exclusions, remaining bytes and next steps: '
           'ChatGPT/world_model/URUGUAY_FINAL_QUALIFICATION_2026-11-11.md. '
           'No new admission, composition, fitting, footprint move, applied DSM weights or stereo production.')
for rel in docs:
    path = R/rel
    raw = path.read_bytes()
    assert b'Uruguay final exclusion proposal awaits confirmation' not in raw
    bom = b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    if bom:
        raw = raw[len(bom):]
    sep = b'\r\n\r\n' if b'\r\n' in raw else b'\n\n'
    publish(path, bom+pointer.encode()+sep+raw)
readme = R/'README.md'
raw = readme.read_bytes()
marker = b'## Repository organization'
assert raw.count(marker) == 1
note = ('Current source-support checkpoint: the [Uruguay exclusion proposal](ChatGPT/world_model/URUGUAY_FINAL_QUALIFICATION_2026-11-11.md) '
        'offers 334.600000 km2 for author confirmation. A1 admission remains 6,920.196875 km2; even confirmation would leave '
        '519.203125 km2 short before selection losses. This is source-bank review, not the generated 50 m Lishan/Palantine plate.\n\n')
if b'\r\n' in raw:
    note = note.replace('\n', '\r\n')
publish(readme, raw.replace(marker, note.encode()+marker))
record = R/'ChatGPT/world_model/URUGUAY_FINAL_QUALIFICATION_2026-11-11.md'
base = record.read_bytes()+('\n\n## Resource close\n\n'+pointer+'\n').encode()
review = dict(status='AWAITING_AUTHOR_CONFIRMATION_NO_NEW_ADMISSION',
              approval=str(B/'uruguay_final_approval_20261111/APPROVAL.json'),
              proposed_mask_path=str(B/'uruguay_final_mask_r2_20261111/out/proposal_masks.npz'),
              proposed_mask_sha256=proposal['masks_sha256'], proposed_addition_km2=334.6,
              current_admitted_km2=6920.196875, hypothetical_shortfall_km2=519.203125,
              plates=plates['plates'], layouts_charged=3, current_provider_areas_km2=proof['current_provider_areas_km2'],
              hypothetical_provider_areas_km2=proof['hypothetical_provider_areas_km2'],
              source_count=8, newly_admitted_area_km2=0, next_author_decision='Confirm or revise both exact exclusion plates.')
save(O/'REVIEW.json', review)
publish(record, base)
j['owners'].extend(owners)
j['new_owned_seconds'] += used
j['new_execution_seconds_charged'] = j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining'] = j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle'] += used
fp['execution_remaining_seconds'] = j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle'] = round(cl['charged_seconds_receiving_join_cycle']+used, 2)
cl['owned_seconds_remaining'] = remaining
al['charged_since_approval_seconds'] = round(al['charged_since_approval_seconds']+used, 2)
al['owned_seconds_remaining_at_record'] = round(al['owned_seconds_remaining_at_record']-used, 2)
cl['comparison_layouts_used_cumulative'] += 3
cl['comparison_layouts_remaining'] = 0
cl['layout_note'] += ' | 11 Nov final Uruguay: two first layouts plus one clarified overview, three charged; two final plates, zero layouts remain.'
files = set()
for campaign in B.glob('uruguay_final*20261111'):
    files.update(campaign.rglob('*'))
files.update(E.glob('uruguay_final*_owner.*'))
files.update(S.glob('*uruguay_final*20261111*.py'))
files.update(R/p for p in docs+['README.md'])
files.add(record)
entries = [dict(path=str(p.resolve()), bytes=p.stat().st_size, sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip, sp = O/'RETENTION.json', O/'CHECKPOINT.json'
se = dict(path=str(sp), bytes=0, sha256='0'*64)
payload = sum(x['bytes'] for x in entries)
inv = dict(written_utc=stamp, kind='uruguay-final-qualification', files=entries+[se],
           inventoried_path_count=len(entries)+2, inventory_bytes=0, new_payload_bytes=payload,
           active_owners_uncharged=[], external_bytes=0,
           accounting_note='All new raw features/images, partial failures, rejected masks, three layouts, scripts, receipts, changed guidance and pre-close snapshots charged. Existing source heights read only.')
for _ in range(12):
    charge = payload+inv['inventory_bytes']+se['bytes']
    tail = (f'\nWall-clock spent: {wall:.2f} seconds from the first owner to close; later Git/CI excluded.\n'
            f'Compute and retained output: {used:.6f} owned seconds, {charge:,} newly charged bytes. '
            'All 15 owners are closed; failures and the rejected screening method are charged.\n'
            f'Remaining: {remaining:.2f} owned seconds, {cl["new_output_bytes_remaining"]-charge:,} output bytes, '
            'zero review layouts (109/109), terrain attempts 7/14. No further review rendering is released by this close.\n'
            f'Retention since audit: {ret["new_payload_bytes_since_audit"]+charge:,} bytes, below the 50 GB checkpoint. '
            f'{len(entries)+2} paths are inventoried; file count is audit information only.\n'
            'The remaining time/storage can support bounded approved-source checks. Further source-confirmation layouts need author allowance. '
            'Canonical GitHub integration and exact-head CI follow this scientific close and do not admit terrain.\n')
    publish(record, base+tail.encode())
    entry = next(x for x in entries if x['path'] == str(record))
    entry.update(bytes=record.stat().st_size, sha256=sha(record))
    payload = sum(x['bytes'] for x in entries)
    summary = dict(owners_charged=len(owners), owned_seconds=used, remaining_seconds=remaining,
                   new_bytes=charge, remaining_bytes=cl['new_output_bytes_remaining']-charge,
                   active_owners_uncharged=[], layouts_used=3, layouts_remaining=0, terrain_attempts_used=0,
                   tests=309, skips=0, single_full_local_run_passed=True,
                   proposed_addition_km2=334.6, newly_admitted_area_km2=0,
                   current_admission_km2=6920.196875, hypothetical_shortfall_km2=519.203125,
                   retention_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge)
    raw = (json.dumps(summary, indent=2, ensure_ascii=False)+'\n').encode()
    se.update(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    inv['new_payload_bytes'] = payload+inv['inventory_bytes']+len(raw)
    save(ip, inv)
    size = ip.stat().st_size
    if size == inv['inventory_bytes'] and charge == inv['new_payload_bytes']:
        break
    inv['inventory_bytes'] = size
else:
    raise AssertionError('Inventory did not stabilize')
publish(sp, raw)
charge = inv['new_payload_bytes']
assert 0 < charge < cl['new_output_bytes_remaining']
j['new_cycle_payload_bytes'] += charge
j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle'] += charge
cl['new_output_bytes_remaining'] -= charge
al['new_output_bytes_remaining_at_record'] -= charge
j['status'] = 'URUGUAY_EXCLUSIONS_AWAIT_AUTHOR_CONFIRMATION'
j['written_utc'] = stamp
j['uruguay_final_checkpoint_20261111'] = dict(inventory=str(ip), summary=str(sp), owners=owners,
                                            review=str(O/'REVIEW.json'), qualified_new_sources=0,
                                            proposed_addition_km2=334.6, layouts_used=3)
j['qualification_round_20261110']['next'] = 'Author confirmation of the exact Uruguay exclusion plates; bounded native-aligned checks and qualification at existing Spanish centres for the remaining measured deficit. No composition or fitting; see URUGUAY_FINAL_QUALIFICATION_2026-11-11.md.'
free = shutil.disk_usage(R).free
assert free >= j['min_free_bytes']
save(lp, j)
ret['new_payload_bytes_since_audit'] += charge
ret['current_free_disk_bytes'] = free
ret['written_utc'] = stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip), sha256=sha(ip), new_payload_bytes=charge,
                                         new_file_count=inv['inventoried_path_count'], written_utc=stamp))
save(rp, ret)
print(json.dumps(summary, indent=2))
