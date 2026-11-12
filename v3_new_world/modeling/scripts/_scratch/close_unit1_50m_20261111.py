"""Close the bounded 50 m support round using the established ledger recipe."""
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
    tmp = p.with_name(p.name+'.unit50-close-'+uuid.uuid4().hex+'.tmp')
    with tmp.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    for attempt in range(8):
        try:
            os.replace(tmp, p)
            break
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
assert len(j['owners']) == 640 and cl['owned_seconds_remaining'] == 269.17
assert cl['new_output_bytes_remaining'] == 100269437
proof = read(B/'unit1_50m_verify_20261111/out/REPORT.json')
support = read(B/'unit1_50m_support_20261111/out/READBACK.json')
tests = read(B/'unit1_50m_tests_tail_r3_20261111/out/TESTS.json')
assert proof['passed'] and proof['cells_verified'] == 11864181
assert proof['maximum_baseline_error_m'] == 0 and proof['native_basin_cells_verified'] == 1978
assert tests['passed'] and tests['covered_tests'] == tests['tests_discovered'] == 309 and not tests['skipped']
stems = ['unit1_50m_plan_20261111', 'unit1_50m_support_20261111',
         'unit1_50m_verify_20261111', 'unit1_50m_tests_20261111', 'unit1_50m_tests_r2_20261111',
         'unit1_50m_tests_tail_20261111', 'unit1_50m_tests_tail_r2_20261111', 'unit1_50m_tests_tail_r3_20261111']
owners = []
for stem in stems:
    p = E/(stem+'_owner.result.json')
    r = read(p)
    assert r['accounting']['active_processes'] == 0
    assert r['state'] in ('WORKER_EXITED', 'TIME_LIMIT', 'WORKER_FAILURE')
    assert not any(o['result'] == str(p) for o in j['owners'])
    owners.append(dict(result=str(p), seconds=r['elapsed_seconds'], state=r['state'],
                       active_processes=0, peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
used = sum(o['seconds'] for o in owners)
remaining = round(269.17-used, 2)
assert 0 < remaining and used < 269.17
O = B/'unit1_50m_checkpoint_20261111'
O.mkdir()
stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
first = min(datetime.datetime.fromisoformat(read(E/(stem+'_owner.start.json'))['written_utc']) for stem in stems)
wall = (datetime.datetime.fromisoformat(stamp)-first).total_seconds()
docs = ['AGENTS.md', 'CEAROI_CURRENT_STATE_MANIFEST.md', 'AUTHOR_DECISION_QUEUE.md',
        'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md',
        'ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md',
        'ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md',
        'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md',
        'ChatGPT/world_model/LP_UNIT1_COMPLETE_SUPPORT_PLAN_2026-11-09.md']
for i, p in enumerate([lp, rp]+[R/d for d in docs]):
    shutil.copy2(p, O/f'before_{i}_{p.name}')
pointer = (f'**11 November - complete unit-1 controls verified at 50 m.** The author continued toward the Lishan/Palantine plate. '
           'The same native footprint now has a 4,179 by 2,839 control grid: 11,864,181 cells, all 1,978 native basin cells, '
           'exact physical anchor and unchanged source/pilot identities. Independent direct arithmetic matches every saved height exactly; '
           'this is coarse control support, not generated fine terrain. Plains v128 repairs all nine legacy bank-count guards to 7-15; '
           'shared-band placement is bit-exact and the pinned v127 chain remains unchanged pending deliberate new-unit binding. '
           f'Local coverage: all 309 tests passed across two parts, zero skips; no single full run completed within its cap. All eight owners are closed, including two suite timeouts and two selector failures; {remaining:.2f} owned seconds remain, '
           'one layout (106/107), attempts 7/14. A1 remains 6,920.196875 km2, short by 853.803125 km2; USGS 92.72 percent. '
           'Record, measured costs and next gates: ChatGPT/world_model/UNIT1_50M_CONTROL_SUPPORT_2026-11-11.md. '
           'No source admission, whole-unit composition/fitting, applied DSM weights or stereo production.')
for rel in docs:
    p = R/rel
    raw = p.read_bytes()
    assert b'complete unit-1 controls verified at 50 m' not in raw
    bom = b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    if bom:
        raw = raw[len(bom):]
    sep = b'\r\n\r\n' if b'\r\n' in raw else b'\n\n'
    publish(p, bom+pointer.encode()+sep+raw)
record = R/'ChatGPT/world_model/UNIT1_50M_CONTROL_SUPPORT_2026-11-11.md'
base = record.read_bytes()
base += ('\n\n## Verified close\n\n'+pointer+'\n\n'
         f'The saved payload is {support["payload_bytes"]:,} bytes compressed and {support["saved_uncompressed_bytes"]:,} bytes uncompressed. '
         'It has 25.0118 percent of the old frame\'s cell count. Cardinal spacing is 49.1815 to 49.99995 m, reflecting longitude convergence. '
         'The physical anchor remains 39.84171070008533 N, 83.89446464284964 E at 308.0863342285156 m. '
         'Baseline and floor are coarse control interpolations. No held/editable mask is published. '
         'The source/geometry producers and prior receipts are hash-bound.\n\n'
         'Evidence: `evidence/LP_R04_20261025/unit1_50m_support_20261111/out/READBACK.json` and '
         '`unit1_50m_verify_20261111/out/REPORT.json`. Payload SHA-256: '
         f'`{support["payload_sha256"]}`. All 11,864,181 saved heights agree exactly with the independent arithmetic; '
         'all masks/floors, full footprint, native-basin coverage, anchor and immutable inputs pass. '
         'Preparation used 44.80 owned seconds and 379 MB peak job memory; independent verification used 17.50 seconds and 298 MB.\n\n'
         'Plains v128 has the current 7-15 count guards and no terrain algorithm change. Manufactured actual-placement tests accept every count '
         'from 7 through 15 at a 50 m target with 25 m source data, refuse six/sixteen/duplicate identities, and exactly reproduce v127 for shared-band cases. '
         'The traced run completed 283 tests successfully before its cap. A separate run completed all remaining 26 exact IDs, including the test '
         'interrupted by the cap. The aggregate report inventories all 309 discovered tests, the credited live-log hash, current test-source hashes, '
         'required solver import and the remainder results, with zero skips. No single full local run completed within its cap. '
         'Both timeouts remain charged; the broader slowdown cause is not established. Two short selector failures are also retained and charged: '
         'Windows CRLF prevented line-end matches, then Python 3.13 fully qualified test labels required avoiding a duplicated method suffix. '
         'Their source snapshots and tracebacks are preserved. These fixes change evidence parsing only, with no skipped or weakened tests.\n\n'
         'The next terrain step remains qualification of enough single-use source area, followed by explicit v128/50 m profile binding and the '
         'unit course/receiving constraints. Native-shore registration and actual geomorphic banks are still open. The 7,774 km2 source-area requirement '
         'does not shrink with cell count. Do not scale the old constrained-solver time or memory forecast linearly and claim it measured. '
         'One whole-frame float32 field alone is 47,456,724 bytes; multiple saved generations, guidance and routing arrays require a revised output '
         'allowance before a full fit. No new resource approval is implied by this checkpoint. The last layout remains reserved for a useful author review.\n').encode()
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
files = set(O.rglob('*'))
for stem in stems:
    files.update((B/stem).rglob('*'))
    files.update(E.glob(stem+'_owner.*'))
files.update(S.glob('*unit1_50m*20261111.py'))
source = ['README.md', 'ChatGPT/world_model/TESTING.md', 'ChatGPT/world_model/tests/test_district_bank_producer.py',
          'v3_new_world/modeling/scripts/l3_plains_stage_v128.py',
          'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v128.py']
files.update(R/p for p in source+docs)
files.update([Path(__file__), record])
entries = [dict(path=str(p.resolve()), bytes=p.stat().st_size, sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip, sp = O/'RETENTION.json', O/'CHECKPOINT.json'
se = dict(path=str(sp), bytes=0, sha256='0'*64)
payload = sum(x['bytes'] for x in entries)
inv = dict(written_utc=stamp, kind='unit1-50m-control-checkpoint', files=entries+[se],
           inventoried_path_count=len(entries)+2, inventory_bytes=0, new_payload_bytes=payload,
           active_owners_uncharged=[], external_bytes=0, raw_physical_copies_added=0,
           accounting_note='Saved control raster, receipts, tests including timed-out owner, full changed code/guidance and pre-close snapshots charged. Existing native source and pilot were read only.')
for _ in range(12):
    charge = payload+inv['inventory_bytes']+se['bytes']
    tail = (f'\nWall-clock spent: {wall:.2f} seconds from first owner to close; later Git/CI excluded.\n'
            f'Compute and disk consumed: {used:.6f} owned seconds and {charge:,} newly charged bytes; no allowance increase.\n'
            f'Files retained/accounted: {len(entries)+2} paths. Remaining: {remaining:.2f} owned seconds, '
            f'{cl["new_output_bytes_remaining"]-charge:,} output bytes, one layout; no terrain attempt used.\n'
            f'Retention since audit: {ret["new_payload_bytes_since_audit"]+charge:,.0f} bytes, below 50 GB.\n'
            'Product value: complete 50 m unit control support with independent all-cell proof, measured preparation cost, '
            'and a tested 7-15 producer successor. Qualified area, a bound production profile and full terrain acceptance remain open.\n')
    publish(record, base+tail.encode())
    entry = next(x for x in entries if x['path'] == str(record))
    entry.update(bytes=record.stat().st_size, sha256=sha(record))
    payload = sum(x['bytes'] for x in entries)
    summary = dict(owners_charged=len(owners), owned_seconds=used, remaining_seconds=remaining,
                   new_bytes=charge, remaining_bytes=cl['new_output_bytes_remaining']-charge,
                   allowance_increase=False, active_owners_uncharged=[], global_land_goal_m=50,
                   shape=[4179, 2839], verified_cells=11864181, native_basin_cells=1978,
                   payload_sha256=support['payload_sha256'], independent_readback_passed=True,
                   local_tests=309, local_skips=0, local_test_mode='complete_partitioned_coverage',
                   single_full_local_run_passed=False, timed_out_test_runs=2, test_selector_failures=2,
                   candidate_producer='l3_plains_stage_v128.py', candidate_bound_to_historical_chain=False,
                   layouts_remaining=1, terrain_attempts_used=0, newly_admitted_area_km2=0,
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
assert 0 < cl['new_output_bytes_remaining']-charge and charge < 70_000_000
j['new_cycle_payload_bytes'] += charge
j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle'] += charge
cl['new_output_bytes_remaining'] -= charge
al['new_output_bytes_remaining_at_record'] -= charge
j['status'] = 'COMPLETE_50M_UNIT_CONTROLS_VERIFIED_TERRAIN_GATED'
j['written_utc'] = stamp
j['unit1_50m_checkpoint_20261111'] = dict(inventory=str(ip), summary=str(sp), owners=owners,
                                       control_receipt=str(B/'unit1_50m_support_20261111/out/READBACK.json'),
                                       producer_candidate='l3_plains_stage_v128.py', qualified_new_sources=0,
                                       source_area_requirement_km2=7774, source_area_deficit_km2=853.803125)
j['qualification_round_20261110']['next'] = 'Resolve enough qualified single-use A1 area; bind the verified 50 m control support and v128 successor to a new explicit unit profile; then course/receiving constraints and measured resource forecast. Existing v127 manifests remain preserved proofs. See UNIT1_50M_CONTROL_SUPPORT_2026-11-11.md.'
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
