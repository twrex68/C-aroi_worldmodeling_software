"""Post the three S0 owner receipts and the previously rendered D09 layout once."""
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROUND = Path(__file__).resolve().parent
ROOT = ROUND.parents[3]
BASE = '8b45b69d280f6813bdc91da2990d227a07b0ac66'
LEDGER = ROUND.parent / 'LP_R04_20261025/repair25_approved_cycle_20261101.json'
RETENTION = ROOT / 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
CHECKPOINT = ROUND / 'checkpoint/CHECKPOINT.json'
INVENTORY = CHECKPOINT.with_name('RETENTION.json')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def read(path):
    return json.loads(path.read_bytes())


def encode(data, original=b''):
    raw = (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode()
    if b'\r\n' in original:
        raw = raw.replace(b'\n', b'\r\n')
    return (b'\xef\xbb\xbf' if original.startswith(b'\xef\xbb\xbf') else b'') + raw


def original(path):
    return git('show', BASE + ':' + path.relative_to(ROOT).as_posix())


def main():
    if CHECKPOINT.exists():
        raise SystemExit('S0 already closed')
    receipt = read(ROOT / 'ChatGPT/world_model/obligations/records/out/LAYOUT_USE.json')
    assert receipt['author_release_verbatim'] == 'Yes, one layout'
    assert receipt['layouts_rendered'] == receipt['layouts_released'] == 1 and receipt['replacements'] == 0
    main_root = Path(os.fsdecode(git('rev-parse', '--path-format=absolute', '--git-common-dir')).strip()).parent
    plate = main_root / 'ChatGPT/lp_instance_ledger_20261123/out' / receipt['file']
    assert hashlib.sha256(plate.read_bytes()).hexdigest() == receipt['sha256']
    old_l, old_r = original(LEDGER), original(RETENTION)
    ledger, retention = json.loads(old_l), json.loads(old_r)
    assert encode(ledger, old_l) == old_l and encode(retention, old_r) == old_r
    policy = ledger['production_focused_plan_20261106']['allowance_replacement_20261108']
    balance = policy['close_20261109']
    assert (balance['comparison_layouts_used_cumulative'], policy['comparison_layouts_cumulative_ceiling'],
            balance['comparison_layouts_remaining']) == (205, 165, 0)
    assert not any(receipt['sha256'] in str(row) for row in ledger.values())
    policy['comparison_layouts_cumulative_ceiling'] += 1
    balance['comparison_layouts_used_cumulative'] += 1
    ledger['d09_subtype_review_layout_20261123'] = dict(authority=receipt['author_release_verbatim'],
        sha256=receipt['sha256'], layout_date=receipt['date'], charged=1, remaining=0,
        receipt='ChatGPT/world_model/obligations/records/out/LAYOUT_USE.json')
    control = read(ROUND / 'CONTROL.json')
    assert control['attempts_started'] == control['layouts_started'] == 0
    jobs = control['jobs']
    assert [j['id'] for j in jobs] == ['tests_r1', 'tests_r2', 'tests_r3']
    seconds = 0.0
    for job in jobs:
        stem = job['id'] + '_owner'
        result_path = ROUND / (stem + '.result.json')
        result = read(result_path)
        assert read(ROUND / (stem + '.obligations.json'))['allowed'] is True
        assert hashlib.sha256((ROOT / job['worker']).read_bytes()).hexdigest() == job['sha256']
        assert result['accounting']['active_processes'] == 0 and result['elapsed_seconds'] <= job['wall_seconds'] <= 600
        assert result['exit_code'] == (1 if job['id'] == 'tests_r1' else 0)
        seconds += result['elapsed_seconds']
        ledger['owners'].append(dict(result=str(result_path), seconds=result['elapsed_seconds'], state=result['state'],
            exit_code=result['exit_code'], active_processes=0, peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],
            source='codex_s025', authority='standing_short_test_20261114'))
    suite = read(ROUND / jobs[-1]['id'] / 'out/TESTS.json')
    assert suite['passed'] and not suite['skipped'] and suite['tests_run'] == 542
    stamp = result['written_utc']
    ledger['new_owned_seconds'] += seconds
    ledger['new_execution_seconds_charged'] += seconds
    ledger['new_execution_seconds_remaining'] -= seconds
    plan = ledger['production_focused_plan_20261106']
    plan['charged_seconds_this_cycle'] += seconds
    plan['execution_remaining_seconds'] = ledger['new_execution_seconds_remaining']
    balance['charged_seconds_receiving_join_cycle'] = round(balance['charged_seconds_receiving_join_cycle'] + seconds, 2)
    policy['charged_since_approval_seconds'] = round(policy['charged_since_approval_seconds'] + seconds, 2)
    short = ledger['standing_short_test_policy_20261114']
    short['actual_usage_seconds'] += seconds
    short['latest_checkpoint'] = str(CHECKPOINT)
    ledger['new_payload_inventories'].append(str(INVENTORY))
    ledger['written_utc'] = retention['written_utc'] = stamp

    # Count input projections, working-tree document growth and retained owner caches once.
    tracked = set(git('diff', '--name-only', '-z', BASE).decode().split('\0')) - {''}
    new = set(git('ls-files', '--others', '--exclude-standard', '-z').decode().split('\0')) - {''}
    paths = {ROOT / p for p in tracked | new} | {p for p in ROUND.rglob('*') if p.is_file()}
    entries = []
    for path in sorted(paths - {LEDGER, RETENTION, INVENTORY, CHECKPOINT}):
        rel = path.relative_to(ROOT).as_posix()
        body = path.read_bytes()
        before = len(original(path)) if rel in tracked else 0
        entries.append(dict(path=rel, bytes=len(body), growth=max(0, len(body)-before), sha256=hashlib.sha256(body).hexdigest()))
    inventory_raw = encode(dict(written_utc=stamp, files=entries))
    fixed = sum(e['growth'] for e in entries) + len(inventory_raw)
    retention['reconciled_run_records'].append(dict(inventory=str(INVENTORY), sha256=hashlib.sha256(inventory_raw).hexdigest(),
        new_file_count=sum(e['path'] not in tracked for e in entries)+2, written_utc=stamp,
        included_in_audit_closing_baseline=False))
    summary = dict(state='CLOSED', written_utc=stamp, tests_run=542, skipped=0, owners=len(jobs),
        owned_seconds=seconds, retained_failure='tests_r1', attempts_used=26, attempts_allowed=26,
        layouts_used=206, layouts_allowed=166, new_layouts_rendered=0, previously_rendered_layouts_charged=1,
        new_storage_credit_bytes=0, publication_attestation=False)
    charge = fixed
    for _ in range(12):
        updated, retained = copy.deepcopy(ledger), copy.deepcopy(retention)
        allowance = updated['production_focused_plan_20261106']['allowance_replacement_20261108']
        close = allowance['close_20261109']
        updated['new_cycle_payload_bytes'] += charge
        close['new_output_bytes_this_cycle'] += charge
        close['new_output_bytes_remaining'] -= charge
        allowance['new_output_bytes_remaining_at_record'] -= charge
        retained['new_payload_bytes_since_audit'] += charge
        retained['reconciled_run_records'][-1]['new_payload_bytes'] = charge
        summary.update(new_payload_bytes=charge, remaining_output_bytes=close['new_output_bytes_remaining'])
        lr, rr, sr = encode(updated, old_l), encode(retained, old_r), encode(summary)
        actual = fixed + len(sr) + max(0, len(lr)-len(old_l)) + max(0, len(rr)-len(old_r))
        if actual == charge:
            break
        charge = actual
    else:
        raise RuntimeError('Byte charge did not converge')
    assert summary['remaining_output_bytes'] >= 0
    outputs = ((INVENTORY, None, inventory_raw), (LEDGER, old_l, lr), (RETENTION, old_r, rr), (CHECKPOINT, None, sr))
    CHECKPOINT.parent.mkdir(exist_ok=True)
    for path, before, after in outputs:
        assert (path.read_bytes() if path.exists() else None) in (before, after), path
    for path, before, after in outputs:
        if path.exists() and path.read_bytes() == after:
            continue
        assert (path.read_bytes() if path.exists() else None) == before
        temp = path.with_suffix('.s025.tmp')
        with temp.open('xb') as stream:
            stream.write(after)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    assert all(path.read_bytes() == after for path, _, after in outputs)
    print(sr.decode())


if __name__ == '__main__':
    main()
