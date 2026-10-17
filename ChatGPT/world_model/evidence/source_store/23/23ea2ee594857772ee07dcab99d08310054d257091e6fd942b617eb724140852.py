"""Launch the repaired controller after the v3 terminal-metadata stop.

This only starts a hidden controller behind its initial release gate. It does
not retry Region121 step600 or launch numerical work.
"""
import subprocess
import sys
import time

from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import require_quiescent, process_identity


observation = require_quiescent()
prior = E + 'carrand_continuation_chain_v3/'
stopped = read(prior + 'STOPPED.json')
assert not stopped['passed'] and stopped['completed_jobs'] == 455
assert stopped['attempted_task']['region'] == 121
assert stopped['attempted_task']['step'] == 600
terminal, terminal_ref = passed('carrand_fit_region_121_segment_600_v1')
control = read(terminal['result']['control']['path'])
assert control['raw_growth_complete'] and control['completed_steps'] == 600
plan = read(P + 'carrand_continuation_plan_v4.json')
assert plan['prior_stop'] == ref(prior + 'STOPPED.json')
assert plan['terminal_121'] == dict(receipt=terminal_ref,
                                    control=terminal['result']['control'])
chain = E + 'carrand_continuation_chain_v4/'
assert not (ROOT / chain).exists()
stdout = E + 'carrand_continuation_chain_v4_stdout.log'
stderr = E + 'carrand_continuation_chain_v4_stderr.log'
with (ROOT / stdout).open('xb') as out, (ROOT / stderr).open('xb') as err:
    child = subprocess.Popen(
        [sys.executable, '-X', 'faulthandler', '-B',
         str(ROOT / T / 'run_carrand_continuation_chain_v4.py')],
        cwd=ROOT, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
        close_fds=True,
        creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP)
    identity = process_identity(child.pid)
    save(E + 'carrand_continuation_chain_v4_launch.json', dict(
        schema='carrand-controller-launch-v4', controller_pid=child.pid,
        creation_filetime=identity['creation_filetime'], process=identity,
        prior_quiescent_observation=observation,
        prior_stop=plan['prior_stop'], terminal_121=plan['terminal_121'],
        source=ref(T + 'run_carrand_continuation_chain_v4.py'),
        launcher=ref(T + 'launch_carrand_continuation_chain_v4.py'),
        plan=ref(P + 'carrand_continuation_plan_v4.json'), hidden=True,
        stdout=stdout, stderr=stderr, initial_release_required=True,
        numerical_work_released=False))
    deadline = time.monotonic() + 20
    while not (ROOT / chain / 'START.json').exists():
        assert child.poll() is None, 'Controller exited before START'
        assert time.monotonic() < deadline, 'Inspect existing process; do not relaunch'
        time.sleep(.2)
    start = read(chain + 'START.json')
    assert start['controller_pid'] == child.pid
    assert not (ROOT / chain / 'RUN_RELEASE.json').exists()
    print(dict(controller_pid=child.pid,
               creation_filetime=identity['creation_filetime'],
               initial_gate_held=True,
               remaining_jobs=start['total_remaining_jobs']))
