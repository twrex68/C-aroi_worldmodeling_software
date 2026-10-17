"""Launch v6 behind an initial gate after v5's profile-builder fault.

No numerical work starts here; the exact northern step97 release is separate.
"""
import subprocess
import sys
import time

from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import require_quiescent, process_identity


observation = require_quiescent()
prior = E + 'carrand_continuation_chain_v5/'
stopped = read(prior + 'STOPPED.json')
assert not stopped['passed'] and stopped['completed_jobs'] == 580
assert stopped['attempted_task']['region'] == 'northern'
assert stopped['attempted_task']['step'] == 97
terminal, terminal_ref = passed('carrand_northern_segment_096_v2')
control = read(terminal['result']['control']['path'])
assert control['passed'] and control['completed_steps'] == 96
assert not control['raw_growth_complete']
plan = read(P + 'carrand_continuation_plan_v6.json')
assert plan['prior_stop'] == ref(prior + 'STOPPED.json')
assert plan['terminal_northern_step96'] == dict(
    receipt=terminal_ref, control=terminal['result']['control'])
assert plan['remaining_jobs'] == 502
assert plan['prebuilt_step97_profile'] == ref(P + 'carrand_northern_segment_097_v2.json')
assert plan['prebuilt_step97_dependencies'] == ref(P + 'carrand_northern_segment_097_v2_dependencies.json')
assert plan['preservation'] == ref(E + 'carrand_data_preservation_v99.json')
chain = E + 'carrand_continuation_chain_v6/'
assert not (ROOT / chain).exists()
stdout = E + 'carrand_continuation_chain_v6_stdout.log'
stderr = E + 'carrand_continuation_chain_v6_stderr.log'
with (ROOT / stdout).open('xb') as out, (ROOT / stderr).open('xb') as err:
    child = subprocess.Popen(
        [sys.executable, '-X', 'faulthandler', '-B',
         str(ROOT / T / 'run_carrand_continuation_chain_v6.py')],
        cwd=ROOT, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
        close_fds=True,
        creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP)
    identity = process_identity(child.pid)
    save(E + 'carrand_continuation_chain_v6_launch.json', dict(
        schema='carrand-controller-launch-v6', controller_pid=child.pid,
        creation_filetime=identity['creation_filetime'], process=identity,
        prior_quiescent_observation=observation,
        prior_stop=plan['prior_stop'],
        terminal_northern_step96=plan['terminal_northern_step96'],
        prebuilt_step97_profile=plan['prebuilt_step97_profile'],
        preservation=plan['preservation'],
        source=ref(T + 'run_carrand_continuation_chain_v6.py'),
        launcher=ref(T + 'launch_carrand_continuation_chain_v6.py'),
        plan=ref(P + 'carrand_continuation_plan_v6.json'), hidden=True,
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
               next_region='northern', next_step=97,
               remaining_jobs=start['total_remaining_jobs']))
