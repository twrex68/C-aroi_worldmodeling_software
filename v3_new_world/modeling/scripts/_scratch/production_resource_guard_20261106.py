"""Existing supervisor tests; retain their work under the approved owner."""
from pathlib import Path
import os,sys,json,unittest,contextlib,uuid
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_resource_guard_20261106';work=ev/'_w_prg_20261106';out.mkdir();work.mkdir();sys.path.insert(0,str(root/'ChatGPT'))
from world_model.tests import test_supervisor as T
class RetainedTemporary:
 def __init__(self,**kwargs):
  p=work/('fixture_'+uuid.uuid4().hex);p.mkdir();self.name=str(p)
 def cleanup(self):pass
T.tempfile.TemporaryDirectory=RetainedTemporary
names=['test_file_counts_are_audit_only_and_bad_byte_limits_refused','test_kernel_memory_limit_applies_to_root_and_child','test_below_limit_allocation_succeeds_and_does_not_fake_model_completion','test_wall_timeout_terminates_every_owned_process','test_disk_and_process_caps_stop_owned_workers','test_persistent_attempt_cap_and_exclusive_launch_lock']
with (work/'tests.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 suite=unittest.TestSuite(T.SupervisorTests(n) for n in names);result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
 with (out/'READBACK.json').open('x') as f:json.dump(dict(status='PASS' if result.wasSuccessful() else 'FAIL',tests=names,run=result.testsRun,failures=result.failures,errors=result.errors,observations=T.OBSERVATIONS,retained_fixture_root=str(work),terrain_attempts=0,layouts=0),f,indent=2,default=str);f.flush();os.fsync(f.fileno())
 if not result.wasSuccessful():raise SystemExit(1)
