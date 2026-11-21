"""Close the lb19 referee-binding and calibration round once.

Standing short-test authority only (D-49): no release to consume, no attempt,
no layout. Charges actual retained bytes once and records all owners,
including the five retained failures. Reuses the lt18/lq18 close mechanics.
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
    temp = path.with_name(path.name + '.lb19.tmp')
    with temp.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    os.replace(temp, path)

assert not O.exists(), 'Fresh close required'
lp = D.parent / 'LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp = R / 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
oldl, oldr = lp.read_bytes(), rp.read_bytes(); ledger, retention = read(lp), read(rp)
assert encode(ledger, oldl) == oldl and encode(retention, oldr) == oldr
assert 'level_plain_referee_binding_20261119' not in ledger

bank = read(D / 'measure_r2/out/LEVEL_BANK.json'); verify = read(D / 'verify_r1/out/VERIFY.json')
probe = read(D / 'probe_r6/out/REPORT.json')
assert verify['passed'] and len(bank['examples']) == 4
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
                       source='claude_level_plain_referee_binding', authority='standing_short_test_20261114'))
assert len(owners) == 10, len(owners)
assert sum(row['exit_code'] != 0 for row in owners) == 5
owned = sum(row['seconds'] for row in owners)

plan = ledger['production_focused_plan_20261106']; allowance = plan['allowance_replacement_20261108']; balance = allowance['close_20261109']
assert balance['owned_seconds_remaining'] == .83
assert ledger['candidate_attempts_used'] == ledger['candidate_attempts_max'] == 23
assert balance['comparison_layouts_used_cumulative'] == 202 and allowance['comparison_layouts_cumulative_ceiling'] == 162
assert balance['new_output_bytes_remaining'] == 2423720114 and balance['comparison_layouts_remaining'] == 0
free = shutil.disk_usage(R).free; assert free >= ledger['min_free_bytes']

stamp = datetime.now(timezone.utc).isoformat(); O.mkdir()
(O / 'before_ledger.json').write_bytes(oldl); (O / 'before_retention.json').write_bytes(oldr)
record = R / 'ChatGPT/world_model/LEVEL_PLAIN_REFEREE_BINDING_2026-11-19.md'
paths = sorted(p for p in D.rglob('*') if p.is_file())
if record.exists():
    paths.append(record)
entries = [dict(path=p.relative_to(R).as_posix(), bytes=p.stat().st_size, sha256=sha(p)) for p in paths]
ip, sp = O / 'RETENTION.json', O / 'CHECKPOINT.json'
inventory_raw = encode(dict(written_utc=stamp, files=entries,
                            note='Referee-binding frames, measurements, calibration probes and receipts; no source payload beyond the four projected frames.'))
base_charge = sum(v['bytes'] for v in entries) + len(inventory_raw)

env = {k: v['observed_range'] for k, v in bank['class_envelope_proposal'].items()}
summary = dict(written_utc=stamp, state='CLOSED', owners=len(owners), owned_seconds=owned,
               owned_test_seconds=owned, authority='standing_short_test_20261114 under D-49',
               retained_failures=[
                   'measure_r1: envelope assembly asserted on relief_4km support before the per-key handling; measurement property, not a code defect',
                   'probe_r1, probe_r2: analytical-plane frame used Earth degree constants, then an Earth-recalibrated step; the planet is Cearoi’s, fixed from the fixture frame',
                   'probe_r4: ran against a half-edited worker after a failed source edit; rerun after the edit completed',
                   'probe_r5: report assembly referenced moved variables after the variant refactor'],
               referee_bound_examples=4, screen_grade_examples=3,
               class_envelope_proposal=env,
               calibration='Unchanged form, two target settings (the stop limit), two sizes: slope p50 and relief inside the envelope on all runs; slope p90 up to 0.01 degrees below its floor; Hurst up to 0.02 above its ceiling.',
               bank='ChatGPT/world_model/evidence/lb19/measure_r2/out/LEVEL_BANK.json',
               probes='ChatGPT/world_model/evidence/lb19/probe_r6/out/REPORT.json',
               verify_passed=True, new_attempts=0, new_layouts=0, automatic_retries=0,
               production_code_changed=False, source_admission=False, scientific_acceptance=False,
               attempts_used=23, attempts_allowed=23, layouts_used=202, layouts_allowed=162,
               historical_layout_overrun=40, ordinary_non_test_seconds_remaining=.83,
               nonowner_reading_editing_time='Unmeasured; disclosed, not charged as numerical execution',
               new_payload_bytes=0, remaining_output_bytes=0)
next_work = ('Author decisions (open decision 28): register the measured level-plain class ranges; whether the 0.01-degree '
             'slope-p90 and 0.02 Hurst margins need a form-level lever (a new named form) or the envelope stands as measured; '
             'release of a wider execution scope for a 50 to 100 km plane before producer integration; three more bare-earth '
             'examples to reach the seven-core minimum of condition_targets. No attempt or layout remains released.')
ledger['owners'].extend(owners); ledger['new_owned_seconds'] += owned
ledger['new_execution_seconds_charged'] = ledger['new_owned_seconds'] + ledger['unowned_failed_launch_seconds'] + ledger['non_owner_advisory_seconds_charged']
ledger['new_execution_seconds_remaining'] = ledger['new_owned_seconds_cap'] - ledger['new_execution_seconds_charged']
plan['charged_seconds_this_cycle'] += owned; plan['execution_remaining_seconds'] = ledger['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle'] = round(balance['charged_seconds_receiving_join_cycle'] + owned, 2)
allowance['charged_since_approval_seconds'] = round(allowance['charged_since_approval_seconds'] + owned, 2)
ledger['standing_short_test_policy_20261114']['actual_usage_seconds'] += owned
ledger['standing_short_test_policy_20261114']['latest_checkpoint'] = str(sp)
ledger['new_payload_inventories'].append(str(ip))
ledger['level_plain_referee_binding_20261119'] = dict(checkpoint=str(sp), inventory=str(ip),
    bank='ChatGPT/world_model/evidence/lb19/measure_r2/out/LEVEL_BANK.json',
    record=str(record), authority='Author D-49', next=next_work)
ledger['status'] = plan['status'] = 'LEVEL_PLAIN_REFEREE_BOUND_CALIBRATION_NEAR_PASS_AWAITING_RANGE_REGISTRATION'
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
print(json.dumps(dict(owners=len(owners), owned_seconds=owned, charge=charge,
                      remaining_output_bytes=summary['remaining_output_bytes'])))
