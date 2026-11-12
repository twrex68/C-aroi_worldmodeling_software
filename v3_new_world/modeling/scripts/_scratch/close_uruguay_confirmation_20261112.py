"""Close exact-mask confirmation with receipts and immutable before-ledgers.
REUSE CHECK: existing owner ledger and fixed-point retention accounting.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil

R = Path(__file__).resolve().parents[4]
E = R / 'ChatGPT/world_model/evidence'
B = E / 'LP_R04_20261025'
S = Path(__file__).parent
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def publish(p, raw):
    temp = p.with_name(p.name + '.uruguay-close.tmp')
    with temp.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, p)

def save(p, obj):
    old = p.read_bytes() if p.exists() else b''
    text = json.dumps(obj, indent=2, ensure_ascii=False) + '\n'
    if b'\r\n' in old:
        text = text.replace('\n', '\r\n')
    publish(p, (b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'') + text.encode())

def ident(p):
    return dict(path=p.relative_to(R).as_posix(), sha256=sha(p))

lp = B / 'repair25_approved_cycle_20261101.json'
rp = R / 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j, ret = read(lp), read(rp)
fp = j['production_focused_plan_20261106']
al = fp['allowance_replacement_20261108']
cl = al['close_20261109']
start_seconds, start_bytes = 2352.88, 5132750671
assert len(j['owners']) == 782
assert cl['owned_seconds_remaining'] == start_seconds
assert cl['new_output_bytes_remaining'] == start_bytes
assert cl['comparison_layouts_remaining'] == 0
assert al['comparison_layouts_cumulative_ceiling'] == 123
names = ['uruguay_confirmation_integration_20261112',
         'uruguay_confirmation_verify_20261112',
         'uruguay_confirmation_tests_20261112']
files, owners = set(), []
for name in names:
    p = E / (name + '_owner.result.json')
    result = read(p)
    assert result['accounting']['active_processes'] == 0
    assert (result['state'], result['exit_code']) == ('WORKER_EXITED', 0)
    assert not any(x['result'] == str(p) for x in j['owners'])
    owners.append(dict(result=str(p), seconds=result['elapsed_seconds'],
                       state=result['state'], active_processes=0,
                       peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes']))
    start = read(E / (name + '_owner.start.json'))
    parent = Path(start['work']).parent
    assert parent.is_relative_to(B)
    files.update(parent.rglob('*'))
    files.update(E.glob(name + '_owner.*'))
assert read(E / (names[-1] + '_owner.start.json'))['limits']['wall_seconds'] == 300
tests = read(B / 'uct12/out/TESTS.json')
assert tests['passed'] and tests['tests_run'] == 322 and not tests['skipped']
for source in tests['test_sources']:
    assert sha(R / 'ChatGPT/world_model' / source['path']) == source['sha256']
verified = read(B / 'ucv12/out/REPORT.json')
report = read(B / 'uci12/out/REPORT.json')
assert verified['passed'] and verified['uruguay_counted_once']
assert verified['producer_report_sha256'] == sha(B / 'uci12/out/REPORT.json')
for item in report.values():
    if isinstance(item, dict) and 'path' in item:
        assert sha(R / item['path']) == item['sha256']
assert sha(R / 'ChatGPT/world_model/profiles/lp_production_manifest_v5.json') == report['manifest']['sha256']
approval = read(R / report['approval']['path'])
assert approval['author_verbatim'] == 'Confirm Uruguay reference mask'
assert approval['area_km2'] == 1225.993125
assert not any(approval[k] for k in ('calibrated_weights', 'terrain_execution', 'full_bank_qualification', 'new_resources'))
assert report['screened_examples'] == 8 and report['screened_area_km2'] == 12322.325625
assert owners[0]['seconds'] < 60 and owners[1]['seconds'] < 60 and owners[2]['seconds'] < 300
owned = sum(x['seconds'] for x in owners)
remaining = round(start_seconds - owned, 2)
stamp = datetime.now(timezone.utc).isoformat()
O = B / 'uruguay_confirmation_checkpoint_20261112'
O.mkdir()
for index, p in enumerate((lp, rp)):
    shutil.copy2(p, O / f'before_{index}_{p.name}')
record = R / 'ChatGPT/world_model/URUGUAY_REFERENCE_CONFIRMATION_2026-11-12.md'
pointer = (
    '**12 November - Uruguay reference mask confirmed and integrated.** '
    'Author: "Confirm Uruguay reference mask". Manifest v5 binds the exact 1,225.993125 km2 landscape, exclusions, dated-data limitations and accepted plate. '
    'It replaces the historical undersized Uruguay sample in current accounting, without changing its saved evidence or counting recovered tiles as examples. '
    'A1 now has eight size-screened regional examples, 12,322.325625 km2, four continents and USGS 54.95 percent. '
    'The Spanish shared-parent sensitivity still leaves seven examples, 11,226.239375 km2 and four continents. '
    'US/Spanish context checks are carried forward; mixed neighboring terrain is not automatically district core. '
    f'All three owners closed; {remaining:.2f} owned seconds remain. Full local suite: 322 tests, zero skips, under the 300-second cap. '
    'Layouts remain 123/123, zero available; attempts 7/14. Exact approval, source identities and independent readback: '
    'ChatGPT/world_model/URUGUAY_REFERENCE_CONFIRMATION_2026-11-12.md. No repeat mask approval or additional resource approval is needed. '
    'Consumer uncertainty/use binding and full bank qualification remain open; no calibrated weights, fitting or terrain generation released.')
docs = ['AGENTS.md', 'AUTHOR_DECISION_QUEUE.md', 'CEAROI_CURRENT_STATE_MANIFEST.md',
        'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p = R / rel
    raw = p.read_bytes()
    bom = b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    newline = b'\r\n' if b'\r\n' in raw else b'\n'
    publish(p, bom + pointer.encode() + newline * 2 + raw[len(bom):])
base = record.read_bytes() + ('\n## Closed checkpoint\n\n' + pointer + '\n').encode()
publish(record, base)
(O / 'PR_BODY.md').write_text(
    'Integrates the author-confirmed Uruguay reference landscape into manifest v5. The 1,225.993125 km2 accepted mask replaces Uruguay\'s earlier undersized sample accounting, bringing A1 to eight size-screened regional examples totaling 12,322.325625 km2 across four continents. USGS supplies 54.95 percent. The exact source package, exclusions, dated-data limits and approval are bound by hashes.\n\n'
    'Carries forward the completed US context and Spanish regional-independence checks, with their permitted uses and remaining consumer-uncertainty requirements. Mixed neighboring terrain remains separate from district core. README, test guidance and CI now use manifest v5; historical terrain/runner pins and production gates stay intact. No new downloads or layouts, and no full-bank qualification or terrain generation is inferred.\n\n'
    'Validation: independent saved-mask cell counts, 19 evidence hashes, Uruguay counted once, unchanged other source frames and non-reference manifest fields; complete local suite 322 tests with zero skips under the approved 300-second cap. All three owned jobs are closed and charged.\n\nGenerated with Codex.\n', encoding='utf-8')
paths = docs + ['README.md', 'ChatGPT/world_model/TESTING.md',
                'ChatGPT/world_model/tests/test_production_readiness.py',
                'ChatGPT/world_model/profiles/lp_production_manifest_v5.json',
                '.github/workflows/production-tests.yml']
files.update(R / x for x in paths)
files.add(record)
files.update(S / (name + '.py') for name in (
    'integrate_uruguay_confirmation_20261112', 'verify_uruguay_confirmation_20261112',
    'close_uruguay_confirmation_20261112'))
files.update(O.rglob('*'))
assert all(p.exists() for p in files)
entries = [dict(path=str(p), bytes=p.stat().st_size, sha256=sha(p))
           for p in sorted(files) if p.is_file()]
ip, sp = O / 'RETENTION.json', O / 'CHECKPOINT.json'
size = charge = 0
summary = dict(written_utc=stamp, owners_charged=3, owned_seconds=owned,
               total_charged_seconds=owned, remaining_seconds=remaining,
               tests=322, skips=0, local_test_wall_cap_seconds=300,
               layouts_used=0, layouts_remaining=0, terrain_attempts_used=0,
               new_downloads=0, newly_qualified_examples=0, newly_qualified_banks=0,
               screened_examples=8, screened_area_km2=12322.325625,
               screened_continents=4, author_mask_confirmation_pending=False,
               approval=report['approval'], manifest=report['manifest'],
               verification=ident(B / 'ucv12/out/REPORT.json'))
for _ in range(16):
    tail = (f'\nWall-clock spent: three exact owned start/result receipts; editing, review and Git/CI are separate.\n'
            f'Compute and disk consumed: {owned:.6f} charged seconds; {charge:,} new bytes. Remaining: {remaining:.2f} seconds and {start_bytes-charge:,} bytes.\n'
            f'Files added/accounted: {len(entries)+2} paths or versions; zero layouts and zero terrain attempts.\n'
            'Product value: the confirmed eighth landscape and fourth continent are bound into the reusable inventory with exact approval and no duplicate area accounting.\n')
    publish(record, base + tail.encode())
    entry = next(x for x in entries if x['path'] == str(record))
    entry.update(bytes=record.stat().st_size, sha256=sha(record))
    summary.update(new_bytes=charge, remaining_bytes=start_bytes-charge)
    sr = (json.dumps(summary, indent=2) + '\n').encode()
    se = dict(path=str(sp), bytes=len(sr), sha256=hashlib.sha256(sr).hexdigest())
    total = sum(x['bytes'] for x in entries) + len(sr) + size
    save(ip, dict(written_utc=stamp, kind='uruguay-confirmed-reference-integration',
                  files=entries + [se], inventory_bytes=size, new_payload_bytes=total,
                  inventoried_path_count=len(entries)+2, active_owners_uncharged=[]))
    actual = ip.stat().st_size
    if actual == size and total == charge:
        break
    size = actual
    charge = sum(x['bytes'] for x in entries) + len(sr) + actual
else:
    raise AssertionError('Inventory did not stabilize')
publish(sp, sr)
assert charge < 30000000
j['owners'].extend(owners)
j['new_owned_seconds'] += owned
j['new_execution_seconds_charged'] = j['new_owned_seconds'] + j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining'] = j['new_owned_seconds_cap'] - j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle'] += owned
fp['execution_remaining_seconds'] = j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle'] = round(cl['charged_seconds_receiving_join_cycle'] + owned, 2)
cl['owned_seconds_remaining'] = remaining
al['charged_since_approval_seconds'] = round(al['charged_since_approval_seconds'] + owned, 2)
al['owned_seconds_remaining_at_record'] = round(al['owned_seconds_remaining_at_record'] - owned, 2)
j['new_cycle_payload_bytes'] += charge
j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle'] += charge
cl['new_output_bytes_remaining'] -= charge
al['new_output_bytes_remaining_at_record'] -= charge
j['qualification_round_20261110']['next'] = 'Bind source-consumer permitted uses and uncertainty, then complete scientific bank qualification before generation. Uruguay mask is confirmed; no repeat plate approval needed.'
j['uruguay_confirmation_checkpoint_20261112'] = dict(
    record=str(record), summary=str(sp), inventory=str(ip), approval=report['approval'],
    manifest=report['manifest'], verification=ident(B / 'ucv12/out/REPORT.json'),
    author_mask_confirmation_pending=False, terrain_execution=False)
j['status'] = 'URUGUAY_CONFIRMED_EIGHT_SIZE_SCREENED_EXAMPLES_CONSUMER_QUALIFICATION_OPEN'
fp['status'] = j['status']
j['written_utc'] = stamp
free = shutil.disk_usage(R).free
assert free >= j['min_free_bytes']
save(lp, j)
ret['new_payload_bytes_since_audit'] += charge
ret['current_free_disk_bytes'] = free
ret['written_utc'] = stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip), sha256=sha(ip),
    new_payload_bytes=charge, new_file_count=len(entries)+2, written_utc=stamp))
assert ret['new_payload_bytes_since_audit'] < 50000000000
save(rp, ret)
print(json.dumps(summary, indent=2))
