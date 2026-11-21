"""Close the lf20 level-form variant round once.

Standing short-test authority only (D-51): no release to consume, no attempt,
no layout. Charges actual retained bytes once, folding in the D-50
registration files (the registered profile and lb19/register.py, written after
the lb19 close and so far uncharged). Reuses the lb19 close mechanics.
"""
from datetime import datetime, timezone
import copy, hashlib, json, os, shutil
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
    temp = path.with_name(path.name + '.lf20.tmp')
    with temp.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    os.replace(temp, path)

assert not O.exists(), 'Fresh close required'
lp = D.parent / 'LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp = R / 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
oldl, oldr = lp.read_bytes(), rp.read_bytes(); ledger, retention = read(lp), read(rp)
assert encode(ledger, oldl) == oldl and encode(retention, oldr) == oldr
assert 'level_form_variant_20261120' not in ledger

verify = read(D / 'verify_r2/out/VERIFY.json'); suite = read(D / 'tests_r3/out/TESTS.json')
probe1 = read(D / 'probe_r1/out/REPORT.json'); probe2 = read(D / 'probe_r2/out/REPORT.json')
assert verify['passed'] and suite['passed'] and suite['skipped'] == []
assert probe1['null_equals_lb19'] and probe2['cases_passed'] == 5
ctl = read(D / 'CONTROL.json')
assert ctl['attempts_started'] == 0 and ctl['layouts_started'] == 0

owners = []
for start in sorted(D.glob('*_owner.start.json')):
    result_path = start.with_name(start.name.replace('.start.', '.result.'))
    result = read(result_path)
    assert result['accounting']['active_processes'] == 0 and result['elapsed_seconds'] <= 600
    assert result['accounting']['applied_memory_limit_bytes'] == 4294967296
    assert not any(row.get('result') == str(result_path) for row in ledger['owners'])
    owners.append(dict(result=str(result_path), seconds=result['elapsed_seconds'], state=result['state'],
                       exit_code=result['exit_code'], active_processes=0,
                       peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],
                       source='claude_level_form_variant', authority='standing_short_test_20261114'))
assert len(owners) == 7, len(owners)
failures = sum(row['exit_code'] != 0 for row in owners)
owned = sum(row['seconds'] for row in owners)

plan = ledger['production_focused_plan_20261106']; allowance = plan['allowance_replacement_20261108']; balance = allowance['close_20261109']
assert balance['owned_seconds_remaining'] == .83
assert ledger['candidate_attempts_used'] == ledger['candidate_attempts_max'] == 23
assert balance['comparison_layouts_used_cumulative'] == 202 and allowance['comparison_layouts_cumulative_ceiling'] == 162
assert balance['new_output_bytes_remaining'] == 2198182834 and balance['comparison_layouts_remaining'] == 0
free = shutil.disk_usage(R).free; assert free >= ledger['min_free_bytes']

stamp = datetime.now(timezone.utc).isoformat(); O.mkdir()
(O / 'before_ledger.json').write_bytes(oldl); (O / 'before_retention.json').write_bytes(oldr)
extras = [R / 'ChatGPT/world_model/profiles/level_plain_registered_ranges_v1.json',
          D.parent / 'lb19/register.py',
          R / 'ChatGPT/world_model/LEVEL_FORM_VARIANT_2026-11-20.md']
paths = sorted(p for p in D.rglob('*') if p.is_file() and 'checkpoint' not in p.parts) + [p for p in extras if p.exists()]
assert len([p for p in extras if p.exists()]) == 3
entries = [dict(path=p.relative_to(R).as_posix(), bytes=p.stat().st_size, sha256=sha(p)) for p in paths]
ip, sp = O / 'RETENTION.json', O / 'CHECKPOINT.json'
inventory_raw = encode(dict(written_utc=stamp, files=entries,
                            note='Level-form variant probes, focused and full-suite receipts, the D-50 registration files written after the lb19 close, and the work record. No source payload.'))
base_charge = sum(v['bytes'] for v in entries) + len(inventory_raw)

summary = dict(written_utc=stamp, state='CLOSED', owners=len(owners), owned_seconds=owned,
               owned_test_seconds=owned, authority='standing_short_test_20261114 under D-51',
               retained_failures=['tests_r2: the full suite failed one test because the D-50 registered profile '
                                  'was unclassified in profiles/INDEX.json; the rule was added and tests_r3 passes',
                                  'verify_r1: the verifier read a suite failure entry as a string where the report '
                                  'stores a name-and-traceback pair; verifier fixed, verify_r2 passes'],
               retained_failure_count=failures,
               form='plains_level_interior_v1 (producer v152): the level-channel form plus texture_share 0.2',
               window_tests='Two settings (the stop limit): 0.2 passes all four REGISTERED ranges on the frozen fixture (four seeds) and the 509x509 plane; 0.35 pushes 1 km relief above its ceiling. Null path bit-exact against the unchanged v151 wrapper and the lb19 referee.',
               producer_route='v152 wrapper referees identical to the direct constructor on all five cases.',
               full_suite_tests=suite['tests_run'], full_suite_passed=True, zero_skips=True,
               focused_tests=read(D / 'tests_r1/out/REPORT.json')['tests'],
               verify_checks=verify['checks_total'], verify_passed=True,
               new_attempts=0, new_layouts=0, automatic_retries=0,
               production_code_changed=True,
               changed_production_files=['ChatGPT/world_model/network_first.py (opt-in texture_share)',
                                         'ChatGPT/world_model/district_carver.py (binds v152)',
                                         'v3_new_world/modeling/scripts/l3_plains_stage_v152.py (new, v151 plus one table entry)'],
               source_admission=False, scientific_acceptance=False, range_movement=False,
               attempts_used=23, attempts_allowed=23, layouts_used=202, layouts_allowed=162,
               historical_layout_overrun=40, ordinary_non_test_seconds_remaining=.83,
               nonowner_reading_editing_time='Unmeasured; disclosed, not charged as numerical execution',
               new_payload_bytes=0, remaining_output_bytes=0)
next_work = ('Open decision 28 items: release of a wider execution scope for a 50 to 100 km plane before producer '
             'integration or any real attempt; three more bare-earth examples to reach the seven-core minimum of '
             'condition_targets. Also open: the C-supplement rivers (27 c), the high-block module, decision 7. '
             'district_carver.py changed, so profiles binding its hash need fresh identities. No attempt or layout is released.')
ledger['owners'].extend(owners); ledger['new_owned_seconds'] += owned
ledger['new_execution_seconds_charged'] = ledger['new_owned_seconds'] + ledger['unowned_failed_launch_seconds'] + ledger['non_owner_advisory_seconds_charged']
ledger['new_execution_seconds_remaining'] = ledger['new_owned_seconds_cap'] - ledger['new_execution_seconds_charged']
plan['charged_seconds_this_cycle'] += owned; plan['execution_remaining_seconds'] = ledger['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle'] = round(balance['charged_seconds_receiving_join_cycle'] + owned, 2)
allowance['charged_since_approval_seconds'] = round(allowance['charged_since_approval_seconds'] + owned, 2)
ledger['standing_short_test_policy_20261114']['actual_usage_seconds'] += owned
ledger['standing_short_test_policy_20261114']['latest_checkpoint'] = str(sp)
ledger['new_payload_inventories'].append(str(ip))
ledger['level_form_variant_20261120'] = dict(checkpoint=str(sp), inventory=str(ip),
    registered_ranges='ChatGPT/world_model/profiles/level_plain_registered_ranges_v1.json',
    producer='v3_new_world/modeling/scripts/l3_plains_stage_v152.py',
    record='ChatGPT/world_model/LEVEL_FORM_VARIANT_2026-11-20.md',
    authority='Author D-50 (registration), D-51 (build variant)', next=next_work)
ledger['status'] = plan['status'] = 'LEVEL_PLAIN_RANGES_REGISTERED_VARIANT_CALIBRATED_AWAITING_SCOPE_AND_EXAMPLES'
ledger['qualification_round_20261110']['next'] = next_work; ledger['written_utc'] = stamp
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
assert lp.read_bytes() == oldl and rp.read_bytes() == oldr
write(ip, inventory_raw); write(lp, lr); write(rp, rr); write(sp, sr)
print(json.dumps(dict(owners=len(owners), owned_seconds=owned, failures=failures, charge=charge,
                      remaining_output_bytes=summary['remaining_output_bytes'])))
