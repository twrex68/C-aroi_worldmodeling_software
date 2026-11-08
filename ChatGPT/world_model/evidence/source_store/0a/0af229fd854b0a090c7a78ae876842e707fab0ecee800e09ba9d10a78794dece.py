"""Launch v5 behind an initial gate after v4 rejected its malformed release.

No numerical work starts here; the exact Region143 step86 release is separate.
"""
import subprocess
import sys
import time

from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import require_quiescent, process_identity


observation = require_quiescent()
prior = E + 'carrand_continuation_chain_v4/'
stopped = read(prior + 'STOPPED.json')
assert not stopped['passed'] and stopped['completed_jobs'] == 28
assert stopped['attempted_task']['region'] == 143
assert stopped['attempted_task']['step'] == 86
assert read(prior + 'RELEASE_whole_fit_source_plan_v2.json') is None
terminal, terminal_ref = passed('carrand_fit_region_143_segment_085_v2')
control = read(terminal['result']['control']['path'])
assert control['passed'] and control['completed_steps'] == 85
assert not control['raw_growth_complete']
plan = read(P + 'carrand_continuation_plan_v5.json')
assert plan['prior_stop'] == ref(prior + 'STOPPED.json')
assert plan['terminal_143_step85'] == dict(
    receipt=terminal_ref, control=terminal['result']['control'])
assert plan['remaining_jobs'] == 1082
chain = E + 'carrand_continuation_chain_v5/'
assert not (ROOT / chain).exists()
stdout = E + 'carrand_continuation_chain_v5_stdout.log'
stderr = E + 'carrand_continuation_chain_v5_stderr.log'
with (ROOT / stdout).open('xb') as out, (ROOT / stderr).open('xb') as err:
    child = subprocess.Popen(
        [sys.executable, '-X', 'faulthandler', '-B',
         str(ROOT / T / 'run_carrand_continuation_chain_v5.py')],
        cwd=ROOT, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
        close_fds=True,
        creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP)
    identity = process_identity(child.pid)
    save(E + 'carrand_continuation_chain_v5_launch.json', dict(
        schema='carrand-controller-launch-v5', controller_pid=child.pid,
        creation_filetime=identity['creation_filetime'], process=identity,
        prior_quiescent_observation=observation,
        prior_stop=plan['prior_stop'],
        terminal_143_step85=plan['terminal_143_step85'],
        source=ref(T + 'run_carrand_continuation_chain_v5.py'),
        launcher=ref(T + 'launch_carrand_continuation_chain_v5.py'),
        plan=ref(P + 'carrand_continuation_plan_v5.json'), hidden=True,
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
               next_region=143, next_step=86,
               remaining_jobs=start['total_remaining_jobs']))
