"""Close D-109's single annotated block-binding layout using the established ap25 fixed-point accounting."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[4]
LEDGER = 'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
RETENTION = 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def encode(value, source=b''):
    data = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()
    if b'\r\n' in source:
        data = data.replace(b'\n', b'\r\n')
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('round')
    parser.add_argument('base')
    parser.add_argument('--extra', nargs='*', default=[])
    parser.add_argument('--attestation', action='store_true')
    args = parser.parse_args()
    folder = ROOT / 'ChatGPT/world_model/evidence' / args.round
    checkpoint = folder / 'checkpoint/CHECKPOINT.json'
    inventory = checkpoint.with_name('RETENTION.json')
    if checkpoint.exists():
        raise SystemExit('Round is already closed')
    control = json.loads((folder / 'CONTROL.json').read_bytes())
    assert args.round == 'bp27' and control['attempts_started'] == 0
    assert control['layouts_started'] == control['layouts_authorized'] == 1
    receipt = json.loads((folder / 'LAYOUT_USE.json').read_bytes())
    assert receipt['decision'] == 'D-109' and receipt['inspected_at_final_size']
    assert receipt['layouts_released'] == receipt['layouts_rendered'] == 1
    plate = folder / receipt['file']
    original = json.loads((folder / receipt['original_plate_receipt']).read_bytes())
    annotation = json.loads((folder / receipt['same_layout_annotation_readback']).read_bytes())
    assert original['decision'] == 'D-109' and annotation['layout_changes'] == receipt['annotation_layouts_added'] == 0
    first = folder / original['file']
    images = set(folder.glob('*/out/LP_TERRAIN_BINDINGS.png'))
    assert images == {first, plate}
    assert sha256(first.read_bytes()).hexdigest() == original['sha256'] == annotation['original_sha256']
    assert sha256(plate.read_bytes()).hexdigest() == receipt['sha256'] == annotation['plate_sha256']
    read_base = lambda rel: git('show', args.base+':'+rel)
    old_l, old_r = read_base(LEDGER), read_base(RETENTION)
    ledger, retention = json.loads(old_l), json.loads(old_r)
    assert encode(ledger, old_l) == old_l and encode(retention, old_r) == old_r
    assert {p.name for p in folder.glob('*_owner.result.json')} == {
        j['id']+'_owner.result.json' for j in control['jobs']}
    seconds = 0
    for job in control['jobs']:
        stem = folder / (job['id']+'_owner')
        result_path = stem.with_suffix('.result.json')
        result = json.loads(result_path.read_bytes())
        start = json.loads(stem.with_suffix('.start.json').read_bytes())
        assert json.loads(stem.with_suffix('.obligations.json').read_bytes())['allowed'] is True
        assert result['accounting']['active_processes'] == 0 and start['limits']['wall_seconds'] <= 600
        assert not any(row.get('result') == str(result_path) for row in ledger['owners'])
        seconds += result['elapsed_seconds']
        ledger['owners'].append(dict(result=str(result_path), seconds=result['elapsed_seconds'], state=result['state'],
            exit_code=result['exit_code'], active_processes=0, peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],
            source='codex_'+args.round, authority='D-109 read-only cartography'))
    stamp = result['written_utc']
    ledger['new_owned_seconds'] += seconds
    ledger['new_execution_seconds_charged'] += seconds
    ledger['new_execution_seconds_remaining'] -= seconds
    plan = ledger['production_focused_plan_20261106']
    plan['charged_seconds_this_cycle'] += seconds
    plan['execution_remaining_seconds'] = ledger['new_execution_seconds_remaining']
    policy = plan['allowance_replacement_20261108']
    balance = policy['close_20261109']
    assert 'd109_lp_block_binding_review' not in ledger
    policy['comparison_layouts_cumulative_ceiling'] += 1
    balance['comparison_layouts_used_cumulative'] += 1
    ledger['d109_lp_block_binding_review'] = dict(decision='D-109', released=1, rendered=1, remaining=0,
        receipt=(folder/'LAYOUT_USE.json').relative_to(ROOT).as_posix(), sha256=receipt['sha256'])
    balance['charged_seconds_receiving_join_cycle'] = round(balance['charged_seconds_receiving_join_cycle']+seconds, 2)
    policy['charged_since_approval_seconds'] = round(policy['charged_since_approval_seconds']+seconds, 2)
    ledger['standing_short_test_policy_20261114']['actual_usage_seconds'] += seconds
    ledger['standing_short_test_policy_20261114']['latest_checkpoint'] = str(checkpoint)
    ledger['new_payload_inventories'].append(str(inventory))
    ledger['written_utc'] = retention['written_utc'] = stamp
    entries = []
    paths = {p for p in folder.rglob('*') if p.is_file()} | {ROOT / rel for rel in args.extra}
    for p in sorted(paths - {checkpoint, inventory}):
        rel = p.relative_to(ROOT).as_posix()
        tree = git('ls-tree', '-l', args.base, '--', rel)
        before = int(tree.split(b'\t', 1)[0].split()[-1]) if tree else 0
        data = p.read_bytes()
        entries.append(dict(path=rel, sha256=sha256(data).hexdigest(), bytes=len(data),
                            growth=max(0, len(data)-before), new=not tree))
    iv = encode(dict(base=args.base, written_utc=stamp, files=entries))
    minimum = sum(e['growth'] for e in entries)+len(iv)
    retention['reconciled_run_records'].append(dict(inventory=str(inventory), sha256=sha256(iv).hexdigest(),
        written_utc=stamp, new_file_count=sum(e['new'] for e in entries)+2, included_in_audit_closing_baseline=False))
    summary = dict(state='CLOSED', written_utc=stamp, owners=len(control['jobs']), owned_seconds=seconds,
        attempts_used=ledger['candidate_attempts_used'], new_attempts=0, new_layouts=1,
        layouts_used=balance['comparison_layouts_used_cumulative'], layouts_allowed=policy['comparison_layouts_cumulative_ceiling'],
        publication_attestation=args.attestation, new_storage_credit_bytes=0)
    used, free = balance['new_output_bytes_this_cycle'], balance['new_output_bytes_remaining']
    remaining_at_record = policy['new_output_bytes_remaining_at_record']
    total, retained = ledger['new_cycle_payload_bytes'], retention['new_payload_bytes_since_audit']
    charge = minimum
    for _ in range(12):
        balance.update(new_output_bytes_remaining=free-charge, new_output_bytes_this_cycle=used+charge)
        policy['new_output_bytes_remaining_at_record'] = remaining_at_record-charge
        ledger['new_cycle_payload_bytes'] = total+charge
        retention['new_payload_bytes_since_audit'] = retained+charge
        retention['reconciled_run_records'][-1]['new_payload_bytes'] = charge
        summary.update(new_payload_bytes=charge, remaining_output_bytes=free-charge)
        lr, rr, cp = encode(ledger, old_l), encode(retention, old_r), encode(summary)
        actual = minimum+len(cp)+max(0,len(lr)-len(old_l))+max(0,len(rr)-len(old_r))
        if actual == charge:
            break
        charge = actual
    else:
        raise ValueError('Storage charge did not converge')
    assert charge <= free
    checkpoint.parent.mkdir(exist_ok=True)
    outputs = [(inventory, None, iv), (ROOT/LEDGER, old_l, lr), (ROOT/RETENTION, old_r, rr), (checkpoint, None, cp)]
    for path, before, after in outputs:
        assert (path.read_bytes() if path.exists() else None) in (before, after), path
    for path, before, after in outputs:
        if path.exists() and path.read_bytes() == after:
            continue
        assert (path.read_bytes() if path.exists() else None) == before, path
        temp = path.with_name(path.name+'.'+args.round+'.tmp')
        with temp.open('xb') as stream:
            stream.write(after)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    assert all(path.read_bytes() == after for path, _, after in outputs)
    print(cp.decode())


if __name__ == '__main__':
    main()
