"""Account the authorized support repair once, without terrain credits.

REUSE CHECK: adapt ri16/close_round.py's owner rows, ledger fields, retention
inventory, before copies, guarded atomic writes and BOM/newline-preserving JSON.
Reuse ri16/tests.py's complete source snapshot for test applicability. Differences:
no release/attestation claim, only sm17 jobs; charge newly retained files plus
positive growth of this task's tracked files, including actual ledger/registry
growth. Iterate metadata byte totals to stability instead of hiding growth.
Prior audit accounting is explicitly pending and is not charged a second way.
This is local administrative bookkeeping, not a terrain or scientific worker.
"""
from datetime import datetime, timezone
import copy
import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess

D = Path(__file__).resolve().parent
R = D.parents[3]
O = D/'checkpoint'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def encode(data, previous=b''):
    raw = (json.dumps(data, indent=2, ensure_ascii=False)+'\n').encode('utf-8')
    if b'\r\n' in previous:
        raw = raw.replace(b'\n', b'\r\n')
    return (b'\xef\xbb\xbf' if previous.startswith(b'\xef\xbb\xbf') else b'') + raw


def write(path, raw):
    temporary = path.with_name(path.name+'.sm17.tmp')
    with temporary.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


assert not O.exists(), 'Fresh close required; inspect any partial publication before retrying'
ledger_path = D.parent/'LP_R04_20261025/repair25_approved_cycle_20261101.json'
retention_path = R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
old_ledger, old_retention = ledger_path.read_bytes(), retention_path.read_bytes()
ledger, retention = read(ledger_path), read(retention_path)
assert encode(ledger, old_ledger) == old_ledger and encode(retention, old_retention) == old_retention
assert 'shape_support_repair_20261117' not in ledger
tests = read(D/'tests_r3/out/TESTS.json')
assert tests['passed'] and tests['whole_suite'] and tests['tests'] == 478 and tests['skipped'] == 0
snapshot = runpy.run_path(str(D.parent/'ri16/tests.py'))['snapshot']
assert snapshot(R) == tests['snapshot_after'] == tests['snapshot_before']
measurement = read(D/'probe_r2/out/REPORT.json')
assert measurement['passed'] and measurement['all_poison_checks_passed'] and measurement['inputs_unchanged']
for name, info in read(D/'probe_r2/out/INPUTS.json')['files'].items():
    assert sha(R/name) == info['sha256'], name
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
        source='codex_shape_support_repair', authority='standing_short_test_20261114'))
assert len(owners) == 4 and all(row['exit_code'] == 0 for row in owners)
owned = sum(row['seconds'] for row in owners)
plan = ledger['production_focused_plan_20261106']
allowance = plan['allowance_replacement_20261108']
balance = allowance['close_20261109']
assert balance['owned_seconds_remaining'] == .83
assert ledger['candidate_attempts_used'] == ledger['candidate_attempts_max'] == 22
assert balance['comparison_layouts_used_cumulative'] == 198 and allowance['comparison_layouts_cumulative_ceiling'] == 158
free = shutil.disk_usage(R).free
assert free >= ledger['min_free_bytes']
stamp = datetime.now(timezone.utc).isoformat()
O.mkdir()
(O/'before_ledger.json').write_bytes(old_ledger)
(O/'before_retention.json').write_bytes(old_retention)
paths = sorted(p for p in D.rglob('*') if p.is_file())
paths.append(R/'ChatGPT/world_model/SHAPE_MEASUREMENT_REPAIR_2026-11-17.md')
entries = [dict(path=p.relative_to(R).as_posix(), bytes=p.stat().st_size, sha256=sha(p)) for p in paths]
tracked = ['AGENTS.md', 'CEAROI_CURRENT_STATE_MANIFEST.md', 'README.md',
    'CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-16.md', 'ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md',
    'ChatGPT/world_model/NETWORK_FIRST_CONSTRUCTOR_2026-11-15.md', 'ChatGPT/world_model/PATH_ASSESSMENT_2026-11-15.md',
    'ChatGPT/world_model/TESTING.md', 'ChatGPT/world_model/reference_use.py',
    'ChatGPT/world_model/tests/test_reference_use.py']
growth = []
for name in tracked:
    old = subprocess.check_output(['git', 'show', 'HEAD:'+name], cwd=R)
    path = R/name
    growth.append(dict(path=name, before_bytes=len(old), bytes=path.stat().st_size,
        charged_growth=max(0, path.stat().st_size-len(old)), sha256=sha(path)))
inventory_path, summary_path = O/'RETENTION.json', O/'CHECKPOINT.json'
inventory_raw = encode(dict(written_utc=stamp, files=entries, tracked_growth=growth,
    note='New retained files including recovery copies, plus positive task-file growth; no historical terrain recharged.'))
base_charge = sum(v['bytes'] for v in entries)+sum(v['charged_growth'] for v in growth)+len(inventory_raw)
summary = dict(written_utc=stamp, state='CLOSED', owners=len(owners), owned_test_seconds=owned,
    tests=478, skips=0, base_revision=tests['revision'], tested_source_snapshot=tests['snapshot_after'],
    source_changes_uncommitted=True, publication_attestation=False,
    retained_superseded_measurement='probe_r1 (window orientation); probe_r2 is applicable',
    preowner_failed_launch_tool_wall_seconds=.3317449, administrative_summary_parse_failure_tool_wall_seconds=.2529716,
    nonowner_reading_editing_time='Unmeasured; disclosed, not charged as numerical execution',
    audit_20261116='Separate prior audit receipt/payload remains uncharged; not included in this repair close',
    measurement_support='Zero complete floor footprints in all five retained source frames',
    no_new_terrain_attempts=True, no_new_review_layouts=True, no_new_sources=True,
    attempts_used=22, attempts_allowed=22, layouts_used=198, layouts_allowed=158,
    ordinary_non_test_seconds_remaining=.83, new_payload_bytes=0, remaining_output_bytes=0)
next_work = 'Define and justify an observable shape comparator on retained eligible data; keep v151 and registered ranges fixed. Full LP and further real attempts remain held.'
ledger['owners'].extend(owners)
ledger['new_owned_seconds'] += owned
ledger['new_execution_seconds_charged'] = ledger['new_owned_seconds']+ledger['unowned_failed_launch_seconds']+ledger['non_owner_advisory_seconds_charged']
ledger['new_execution_seconds_remaining'] = ledger['new_owned_seconds_cap']-ledger['new_execution_seconds_charged']
plan['charged_seconds_this_cycle'] += owned
plan['execution_remaining_seconds'] = ledger['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle'] = round(balance['charged_seconds_receiving_join_cycle']+owned, 2)
allowance['charged_since_approval_seconds'] = round(allowance['charged_since_approval_seconds']+owned, 2)
ledger['standing_short_test_policy_20261114']['actual_usage_seconds'] += owned
ledger['standing_short_test_policy_20261114']['latest_checkpoint'] = str(summary_path)
ledger['new_payload_inventories'].append(str(inventory_path))
ledger['shape_support_repair_20261117'] = dict(checkpoint=str(summary_path), inventory=str(inventory_path),
    record=str(R/'ChatGPT/world_model/SHAPE_MEASUREMENT_REPAIR_2026-11-17.md'), authority='Author D-35 and explicit bounded host-execution approval', next=next_work)
ledger['status'] = plan['status'] = 'SHAPE_SUPPORT_REPAIRED_SHAPE_CALIBRATION_HELD'
ledger['qualification_round_20261110']['next'] = next_work
ledger['written_utc'] = stamp
retention.update(current_free_disk_bytes=free, written_utc=stamp)
retention['reconciled_run_records'].append(dict(inventory=str(inventory_path),
    sha256=hashlib.sha256(inventory_raw).hexdigest(), new_payload_bytes=0,
    new_file_count=len(entries)+2, written_utc=stamp, included_in_audit_closing_baseline=False))
charge = base_charge
for _ in range(12):
    final_ledger, final_retention = copy.deepcopy(ledger), copy.deepcopy(retention)
    fb = final_ledger['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
    fa = final_ledger['production_focused_plan_20261106']['allowance_replacement_20261108']
    final_ledger['new_cycle_payload_bytes'] += charge
    fb['new_output_bytes_this_cycle'] += charge
    fb['new_output_bytes_remaining'] -= charge
    fa['new_output_bytes_remaining_at_record'] -= charge
    final_retention['new_payload_bytes_since_audit'] += charge
    final_retention['reconciled_run_records'][-1]['new_payload_bytes'] = charge
    summary.update(new_payload_bytes=charge, remaining_output_bytes=fb['new_output_bytes_remaining'])
    ledger_raw, retention_raw = encode(final_ledger, old_ledger), encode(final_retention, old_retention)
    summary_raw = encode(summary)
    actual = base_charge+len(summary_raw)+max(0, len(ledger_raw)-len(old_ledger))+max(0, len(retention_raw)-len(old_retention))
    if actual == charge:
        break
    charge = actual
else:
    raise AssertionError('Accounting metadata bytes did not converge')
assert summary['remaining_output_bytes'] > 0
assert ledger_path.read_bytes() == old_ledger and retention_path.read_bytes() == old_retention
write(inventory_path, inventory_raw)
write(ledger_path, ledger_raw)
write(retention_path, retention_raw)
write(summary_path, summary_raw)
print(json.dumps(summary, indent=2))
