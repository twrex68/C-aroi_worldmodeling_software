"""Start a hidden controller at its initial gate; never release numerical work here."""
import os
import subprocess
import sys
import time
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import require_quiescent,process_identity

observation=require_quiescent()
receipt,rr=passed('carrand_boundary_recovery_v1')
control=read(receipt['result']['control']['path']);assert control['ready_to_continue']
assert control['inputs']['plan']==ref(P+'carrand_continuation_plan_v3.json')
chain=E+'carrand_continuation_chain_v3/'
assert not (ROOT/chain).exists()
stdout=E+'carrand_continuation_chain_v3_stdout.log';stderr=E+'carrand_continuation_chain_v3_stderr.log'
with (ROOT/stdout).open('xb') as out,(ROOT/stderr).open('xb') as err:
    child=subprocess.Popen([sys.executable,'-X','faulthandler','-B',str(ROOT/T/'run_carrand_continuation_chain_v3.py')],
        cwd=ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,close_fds=True,
        creationflags=subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP)
    identity=process_identity(child.pid)
    save(E+'carrand_continuation_chain_v3_launch.json',dict(schema='carrand-controller-launch-v3',
        controller_pid=child.pid,creation_filetime=identity['creation_filetime'],process=identity,
        prior_quiescent_observation=observation,source=ref(T+'run_carrand_continuation_chain_v3.py'),
        launcher=ref(T+'launch_carrand_continuation_chain_v3.py'),plan=ref(P+'carrand_continuation_plan_v3.json'),
        preflight=rr,hidden=True,stdout=stdout,stderr=stderr,initial_release_required=True,numerical_work_released=False))
    deadline=time.monotonic()+20
    while not (ROOT/chain/'START.json').exists():
        assert child.poll() is None,'Controller exited before START'
        assert time.monotonic()<deadline,'START observation timed out; inspect the existing process, do not relaunch'
        time.sleep(.2)
    start=read(chain+'START.json');assert start['controller_pid']==child.pid
    assert not (ROOT/chain/'RUN_RELEASE.json').exists()
    print(dict(controller_pid=child.pid,creation_filetime=identity['creation_filetime'],initial_gate_held=True,remaining_jobs=start['total_remaining_jobs']))
