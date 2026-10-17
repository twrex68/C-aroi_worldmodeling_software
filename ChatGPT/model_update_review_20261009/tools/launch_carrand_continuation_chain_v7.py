"""Launch v7 behind an initial gate after v6's host reboot.

No numerical work starts here; the exact northern step102 release is separate.
"""
import subprocess
import sys
import time

from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import require_quiescent, process_identity


observation = require_quiescent()
prior = E + 'carrand_continuation_chain_v6/'
assert not (ROOT / prior / 'STOPPED.json').exists()
assert not (ROOT / prior / 'COMPLETE.json').exists()
old_launch = read(E + 'carrand_continuation_chain_v6_launch.json')
old_identity = process_identity(old_launch['controller_pid'])
assert not (old_identity.get('live') and
            old_identity.get('creation_filetime') == old_launch['creation_filetime'])
assert not (ROOT / prior / 'JOB_0006_RESULT.json').exists()
terminal, terminal_ref = passed('carrand_northern_segment_101_v2')
control = read(terminal['result']['control']['path'])
assert control['passed'] and control['completed_steps'] == 101
assert not control['raw_growth_complete']
plan = read(P + 'carrand_continuation_plan_v7.json')
assert plan['prior_launch'] == ref(E + 'carrand_continuation_chain_v6_launch.json')
assert plan['prior_last_result'] == ref(prior + 'JOB_0005_RESULT.json')
assert plan['interrupted_start'] == ref(prior + 'JOB_0006_START.json')
assert plan['terminal_northern_step101'] == dict(
    receipt=terminal_ref, control=terminal['result']['control'])
assert plan['remaining_jobs'] == 497
assert plan['preservation'] == ref(E + 'carrand_data_preservation_v100.json')
chain = E + 'carrand_continuation_chain_v7/'
assert not (ROOT / chain).exists()
stdout = E + 'carrand_continuation_chain_v7_stdout.log'
stderr = E + 'carrand_continuation_chain_v7_stderr.log'
with (ROOT / stdout).open('xb') as out, (ROOT / stderr).open('xb') as err:
    child = subprocess.Popen(
        [sys.executable, '-X', 'faulthandler', '-B',
         str(ROOT / T / 'run_carrand_continuation_chain_v7.py')],
        cwd=ROOT, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
        close_fds=True,
        creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP)
    identity = process_identity(child.pid)
    save(E + 'carrand_continuation_chain_v7_launch.json', dict(
        schema='carrand-controller-launch-v7', controller_pid=child.pid,
        creation_filetime=identity['creation_filetime'], process=identity,
        prior_quiescent_observation=observation,
        prior_interruption=plan['incident'],
        terminal_northern_step101=plan['terminal_northern_step101'],
        interrupted_start=plan['interrupted_start'],
        preservation=plan['preservation'],
        source=ref(T + 'run_carrand_continuation_chain_v7.py'),
        launcher=ref(T + 'launch_carrand_continuation_chain_v7.py'),
        plan=ref(P + 'carrand_continuation_plan_v7.json'), hidden=True,
        stdout=stdout, stderr=stderr, initial_release_required=True,
        numerical_work_released=False))
    deadline = time.monotonic() + 20
    while not (ROOT / chain / 'START.json').exists():
        assert child.poll() is None, 'Controller exited before START'
        assert time.monotonic() < deadline, 'Inspect existing process; do not relaunch'
        time.sleep(.2)
    start = read(chain + 'START.json')
    assert start['controller_pid'] == child.pid
    assert start['prior_last_result'] == plan['prior_last_result']
    assert not (ROOT / chain / 'RUN_RELEASE.json').exists()
    print(dict(controller_pid=child.pid,
               creation_filetime=identity['creation_filetime'],
               initial_gate_held=True,
               next_region='northern', next_step=102,
               remaining_jobs=start['total_remaining_jobs']))
