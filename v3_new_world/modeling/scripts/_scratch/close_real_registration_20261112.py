"""Close the approved read-only registration with exact owner accounting.

REUSE CHECK: close_local_headroom_20261112 supplies immutable ledger backups,
CAS publication and fixed-point payload accounting. No counter cap changes.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import shutil

R = Path(__file__).resolve().parents[4]
B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
D = B/'rur12'; O = B/'real_unit_registration_checkpoint_20261112'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
ident = lambda p: dict(path=p.relative_to(R).as_posix(), sha256=sha(p))


def write(p, raw):
    tmp = p.with_name(p.name+'.registration-close.tmp')
    with tmp.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, p)


def save(p, value):
    old = p.read_bytes() if p.exists() else b''
    text = json.dumps(value, indent=2, ensure_ascii=False)+'\n'
    if b'\r\n' in old:
        text = text.replace('\n', '\r\n')
    write(p, (b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+text.encode())


lp = B/'repair25_approved_cycle_20261101.json'
rp = R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before = [sha(lp), sha(rp)]; j, ret = read(lp), read(rp)
fp = j['production_focused_plan_20261106']; al = fp['allowance_replacement_20261108']; cl = al['close_20261109']
start_seconds, start_bytes = 1164.05, 5067071362
assert len(j['owners']) == 849 and cl['owned_seconds_remaining'] == start_seconds and cl['new_output_bytes_remaining'] == start_bytes
assert j['candidate_attempts_used'] == 14 and cl['comparison_layouts_used_cumulative'] == 126
assert cl['terrain_attempts_remaining'] == cl['comparison_layouts_remaining'] == 0
owners = []; files = set()
paths = sorted(D.glob('*_owner.result.json')); assert len(paths) == 4
for p in paths:
    d = read(p); assert d['accounting']['active_processes'] == 0 and (d['state'], d['exit_code']) == ('WORKER_EXITED', 0)
    st = read(Path(d['start_record'])); assert d['elapsed_seconds'] <= st['limits']['wall_seconds']+1
    owners.append(dict(result=str(p), seconds=d['elapsed_seconds'], state=d['state'], active_processes=0,
        peak_memory_bytes=d['accounting']['reported_peak_job_memory_bytes']))
charged = sum(x['seconds'] for x in owners); assert charged < 540
remaining = round(start_seconds-charged, 2)
tests = read(D/'tests_r1/out/TESTS.json'); assert tests['passed'] and tests['tests_run'] == 371 and not tests['skipped']
for source in tests['test_sources']:
    assert sha(R/'ChatGPT/world_model'/source['path']) == source['sha256']
regpath = D/'register_r1/out/REGISTRATION.json'; verification = D/'verify_r1/out/VERIFICATION.json'; costpath = D/'cost_r1/out/COST.json'
r, v, c = read(regpath), read(verification), read(costpath)
assert v['verification_passed'] and v['registration_sha256'] == c['registration_sha256'] == sha(regpath)
assert c['input_heights_unchanged'] and not r['real_unit_generated'] and not r['receiving']['shore_in_support']
for item in r['inputs'].values():
    assert sha(R/item['path']) == item['sha256']
O.mkdir(exist_ok=False)
for i, p in enumerate((lp, rp)):
    shutil.copy2(p, O/f'before_{i}_{p.name}')
stamp = datetime.now(timezone.utc).isoformat()
record = R/'ChatGPT/world_model/REAL_UNIT_CONTROL_REGISTRATION_2026-11-12.md'
pointer = ('**12 November - real-unit control authority and geometry checked.** '
    'Independent registration separates the accepted 308.086 m pilot outlet from the parent-basin cut 147.727 km away and the Palan Sea endpoint 1037.766 km away, outside the fine frame. '
    'Historical Earth-source trees and coarse receiver paths are not authored fixed rivers. All 7,885 conservative native support nodes are LP-E024 plain; recorded protection/water flags are empty, with four optional partition fields unavailable. '
    'All 118,580 retained fjord centerlines are outside a diagnostic 50 km collar; the rim is disjoint. Full-frame variable-metric/raw-routing checks preserve all heights and peak at 1.08 GB. '
    'This is control evidence, not an executable edit-domain, complete shore/course binding or generated terrain. '
    f'All four owners closed; 371 local tests pass, zero skips; {remaining:.2f} seconds remain. Attempts stay 14/14, layouts 126/126, both exhausted. '
    'Next: integrate the real metric and operational edit/receiving interfaces before a concrete generation request. No further A1 acquisition or repeated source approval is indicated. '
    'Record: ChatGPT/world_model/REAL_UNIT_CONTROL_REGISTRATION_2026-11-12.md.')
docs = ['AGENTS.md', 'AUTHOR_DECISION_QUEUE.md', 'CEAROI_CURRENT_STATE_MANIFEST.md', 'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p = R/rel; raw = p.read_bytes(); bom = b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    nl = b'\r\n' if b'\r\n' in raw else b'\n'
    write(p, bom+pointer.encode()+nl*2+raw[len(bom):])
base = record.read_bytes()+('\n## Closed checkpoint\n\n'+pointer+'\n').encode()
body = ('The inland 50 m control support was being described as if its source-course proposal were an authored river and its pilot outlet were the complete basin outlet. '
    'This read-only registration separates those controls and corrects the old plan. The accepted pilot outlet is 147.727 km from the parent-basin cut; the Palan Sea endpoint lies outside the fine frame, 1,037.766 km from the pilot outlet on Cëaroi. '
    'Proxy receiver paths are not promoted to authored geography.\n\n'
    'The registration verifies source identities, all native support fields, district assignment and separation from retained fjord/rim controls. Independent forward-coordinate, source-census and full-control-file readback checks agree. '
    'A complete-frame cost witness processes 11.86 million unchanged control cells using existing variable-metric/raw-routing kernels in 4.648 owned seconds, with a 1.08 GB peak. This does not benchmark or authorize the full carver.\n\n'
    'Validation: 371 local tests passed, zero skips, with Clarabel required and the 300-second cap. Four owners are closed and reconciled. No production kernel, terrain, source bank, attempt cap or layout cap changed. '
    'README and current handoffs identify metric/edit-domain/receiving-interface integration as the next step. No new acquisition is indicated.\n')
(O/'PR_BODY.md').write_text(body, encoding='utf-8')
extras = ['README.md', 'ChatGPT/world_model/LP_UNIT1_COMPLETE_SUPPORT_PLAN_2026-11-09.md']+[
    'v3_new_world/modeling/scripts/_scratch/'+name for name in ('register_real_unit_20261112.py',
    'verify_real_registration_20261112.py', 'measure_real_control_cost_20261112.py',
    'run_real_registration_20261112.ps1', 'close_real_registration_20261112.py')]
files.update(R/p for p in docs+extras); files.add(record)
write(record, base)
for folder in (D, O):
    files.update(p for p in folder.rglob('*') if p.is_file())
entries = [dict(path=str(p), bytes=p.stat().st_size, sha256=sha(p)) for p in sorted(files)]
ip, sp = O/'RETENTION.json', O/'CHECKPOINT.json'; size = charge = 0
summary = dict(written_utc=stamp, owners_charged=4, charged_seconds=charged, remaining_seconds=remaining,
    tests=371, skips=0, terrain_attempts_used=0, terrain_attempts_cumulative=14, terrain_attempts_remaining=0,
    layouts_used=0, layouts_cumulative=126, layouts_remaining=0, registration=ident(regpath),
    verification=ident(verification), cost=ident(costpath), real_unit_generated=False, scientific_acceptance=False)
for _ in range(16):
    write(record, base+(f'\nCharged {charged:.6f} owned seconds and {charge:,} output bytes. Remaining: {remaining:.2f} seconds and {start_bytes-charge:,} bytes. Four owners closed successfully; no pre-owner failures. The complete local suite passed 371 tests with zero skips. No attempt, layout or new source was consumed.\n').encode())
    entry = next(e for e in entries if e['path'] == str(record)); entry.update(bytes=record.stat().st_size, sha256=sha(record))
    summary.update(new_bytes=charge, remaining_bytes=start_bytes-charge); sr = (json.dumps(summary, indent=2)+'\n').encode()
    total = sum(e['bytes'] for e in entries)+len(sr)+size
    save(ip, dict(written_utc=stamp, files=entries+[dict(path=str(sp), bytes=len(sr), sha256=hashlib.sha256(sr).hexdigest())],
        inventory_bytes=size, new_payload_bytes=total, inventoried_path_count=len(entries)+2, active_owners_uncharged=[]))
    actual = ip.stat().st_size
    if actual == size and total == charge:
        break
    size = actual; charge = sum(e['bytes'] for e in entries)+len(sr)+actual
else:
    raise AssertionError('Inventory did not stabilize')
write(sp, sr); assert charge < 30000000
j['owners'].extend(owners); j['new_owned_seconds'] += charged
j['new_execution_seconds_charged'] = j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining'] = j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle'] += charged; fp['execution_remaining_seconds'] = j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle'] = round(cl['charged_seconds_receiving_join_cycle']+charged, 2); cl['owned_seconds_remaining'] = remaining
al['charged_since_approval_seconds'] = round(al['charged_since_approval_seconds']+charged, 2)
al['owned_seconds_remaining_at_record'] = round(al['owned_seconds_remaining_at_record']-charged, 2)
j['new_cycle_payload_bytes'] += charge; j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle'] += charge; cl['new_output_bytes_remaining'] -= charge; al['new_output_bytes_remaining_at_record'] -= charge
j['real_unit_registration_checkpoint_20261112'] = dict(record=str(record), summary=str(sp), inventory=str(ip),
    author_reply='Approve', scope='Read-only registration and next-run planning; no numeric allowance increase',
    next='Integrate variable metric and operational edit/context/receiving interfaces; measure carver cost before requesting one real attempt and one layout.')
j['qualification_round_20261110']['next'] = j['real_unit_registration_checkpoint_20261112']['next']
j['status'] = 'REAL_UNIT_CONTROL_EVIDENCE_REGISTERED_EXECUTION_PROFILE_PENDING'; fp['status'] = j['status']; j['written_utc'] = stamp
free = shutil.disk_usage(R).free; assert free >= j['min_free_bytes']
assert [sha(lp), sha(rp)] == before, 'Concurrent ledger change'
save(lp, j); ret['new_payload_bytes_since_audit'] += charge; ret['current_free_disk_bytes'] = free; ret['written_utc'] = stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip), sha256=sha(ip), new_payload_bytes=charge, new_file_count=len(entries)+2, written_utc=stamp))
assert ret['new_payload_bytes_since_audit'] < 50000000000
save(rp, ret); print(json.dumps(summary, indent=2))
