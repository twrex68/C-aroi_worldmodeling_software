"""Serial checkpoint continuation at the new author time cap; no retries.

HOLD_<token>.json and RELEASE_<token>.json in this chain root provide cooperative
between-step holds. Each hold names the controller PID. Never suspend a worker.
"""
import argparse
from datetime import datetime, timezone
import json
import os
import shutil
import subprocess
import sys
import time
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save
from prepare_carrand_northern_segment_v2 import prepare
from launch_carrand_scoped_worker_v5 import bound, validate_policy

CHAIN = E+'carrand_northern_growth_chain_v2/'


def now(): return datetime.now(timezone.utc).isoformat()


def terminal(path, step):
    receipt = read(path)
    if not receipt['passed'] or receipt['accounting']['active_processes'] != 0 or receipt['changed']:
        raise ValueError('Unsuccessful or active preceding step')
    control = read(bound(receipt['result']['control']).relative_to(ROOT).as_posix())
    if not control['passed'] or not control['full_growth_step_verified'] or control['completed_steps'] != step:
        raise ValueError('Preceding numerical step is not complete')
    for key in ('checkpoint', 'commit', 'parent_link'): bound(control[key])
    return receipt, control


def boundary_hold(step):
    while True:
        pending = []
        for path in sorted((ROOT/CHAIN).glob('HOLD_*.json')):
            hold = read(path.relative_to(ROOT).as_posix())
            if hold.get('controller_pid') != os.getpid() or not hold.get('reason'):
                raise ValueError('Invalid cooperative hold')
            release_path = path.with_name(path.name.replace('HOLD_', 'RELEASE_', 1))
            if release_path.exists():
                release = read(release_path.relative_to(ROOT).as_posix())
                if release.get('hold') != ref(path.relative_to(ROOT).as_posix()):
                    raise ValueError('Release does not bind the exact hold')
                continue
            ack_path = CHAIN+path.name.replace('HOLD_', 'ACK_', 1)
            if not (ROOT/ack_path).exists():
                save(ack_path, dict(controller_pid=os.getpid(), acknowledged_utc=now(),
                    hold=ref(path.relative_to(ROOT).as_posix()), next_step=step,
                    worker_active=False, numerical_job_interrupted=False))
            pending.append(path)
        if not pending: return
        time.sleep(2)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--parent-receipt', required=True)
    args = ap.parse_args(); parent_path = args.parent_receipt
    if parent_path != E+'carrand_northern_segment_024_v2.json':
        raise ValueError('This continuation starts at verified step 24 only')
    root = ROOT/CHAIN; root.mkdir(exist_ok=False)
    step = 25; last_completed = 24
    try:
        parent, _ = terminal(parent_path, 24)
        cfg = read(P+'carrand_northern_segment_024_v2.json'); validate_policy(cfg)
        handoff_path = E+'carrand_time_policy_controller_handoff_v1.json'
        handoff = read(handoff_path)
        if not handoff['passed'] or not handoff['old_controller_stopped'] or handoff['last_verified_step'] != 24:
            raise ValueError('Prior controller has not been safely retired')
        deps = read(cfg['inputs']['provenance_dependencies']['path'])
        sources = {r['path']: r for r in [*deps['sources'], *cfg['inputs'].values()]}
        for path in (P+'carrand_northern_execution_policy_v4.json',
                     T+'run_carrand_northern_growth_chain_v2.py',
                     T+'prepare_carrand_northern_segment_v2.py',
                     T+'prepare_carrand_region143_context_v3.py', handoff_path):
            sources[path] = ref(path)
        pins = [sources[k] for k in sorted(sources)]
        for r in pins: bound(r)
        save(CHAIN+'START.json', dict(schema='carrand-northern-growth-chain-v2', started_utc=now(),
            controller_pid=os.getpid(), first_step=25, last_step=300, parent_receipt=ref(parent_path),
            policy=cfg['execution']['policy'], sources=pins, prior_controller_handoff=ref(handoff_path),
            serial_jobs=True, automatic_retry=False, stop_on_failure=True,
            cooperative_boundary_holds=True, fits_or_hydrology_launched=False))
        for step in range(25, 301):
            boundary_hold(step)
            for r in pins: bound(r)
            reserve = (301-step)*268435456+1073741824
            free = shutil.disk_usage(ROOT).free
            if free < reserve: raise ValueError('Insufficient disk for all remaining preserved outputs')
            save(CHAIN+'STEP_%03d_START.json'%step, dict(step=step, started_utc=now(),
                parent_receipt=ref(parent_path), free_bytes=free, reserved_maximum_bytes=reserve))
            receipt_path = prepare(step, parent_path)
            code = subprocess.call([sys.executable, '-X', 'faulthandler', '-B',
                str(ROOT/T/'launch_carrand_scoped_worker_v5.py'), '--report', receipt_path], cwd=ROOT)
            if code != 0: raise ValueError('Bounded step failed: %d; exit %d'%(step, code))
            receipt, control = terminal(receipt_path, step)
            save(CHAIN+'STEP_%03d_RESULT.json'%step, dict(passed=True, step=step, finished_utc=now(),
                receipt=ref(receipt_path), control=receipt['result']['control'],
                checkpoint=control['checkpoint'], commit=control['commit'], parent_link=control['parent_link'],
                seconds=receipt['seconds'], peak_memory_bytes=receipt['accounting']['reported_peak_job_memory_bytes'],
                output_bytes=receipt['final_output_bytes'], native_floor_margin_min_m=control['native_floor_margin_min_m']))
            last_completed = step; parent_path = receipt_path
        save(CHAIN+'COMPLETE.json', dict(passed=True, finished_utc=now(), completed_steps=last_completed,
            final_receipt=ref(parent_path), raw_growth_complete=True, terrain_complete=False, hydrology_complete=False))
    except BaseException as error:
        save(CHAIN+'STOPPED.json', dict(passed=False, stopped_utc=now(), attempted_step=step,
            last_completed_step=last_completed, parent_receipt=parent_path, error=repr(error), automatic_retry=False))
        raise


if __name__ == '__main__': main()
