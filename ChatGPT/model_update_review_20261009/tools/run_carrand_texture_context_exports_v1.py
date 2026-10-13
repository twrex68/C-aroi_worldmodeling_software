"""One-pass serial exports through the approved supervisor, without PowerShell."""
import datetime
import subprocess
import sys
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v1 import held

identity=held('texture_context_v1')
recovery,recovery_ref=passed('carrand_texture_context_recovery_v1')
plan,plan_ref=passed('carrand_texture_raw_context_plan_v1')
doc=read(plan['result']['control']['path'])
for part in doc['parts']:
    stem='carrand_texture_raw_context_part_%02d_v1'%part['part']
    assert not any((ROOT/p).exists() for p in (P+stem+'.json',P+stem+'_dependencies.json',E+stem+'.json',E+stem+'.work'))
save(E+'carrand_texture_context_exports_v1_START.json',dict(controller=identity,recovery=recovery_ref,plan=plan_ref,
    started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),parts=len(doc['parts']),automatic_retry=False,serial=True))
completed=[]
try:
    for part in doc['parts']:
        stem='carrand_texture_raw_context_part_%02d_v1'%part['part']
        subprocess.run([sys.executable,'-B',T+'prepare_carrand_texture_raw_context_v1.py','part','--part',str(part['part'])],cwd=ROOT,check=True)
        subprocess.run([sys.executable,'-X','faulthandler','-B',T+'launch_carrand_scoped_worker_v5.py','--report',E+stem+'.json'],cwd=ROOT,check=True)
        receipt,r=passed(stem);completed.append(dict(part=part['part'],receipt=r,control=receipt['result']['control']))
except BaseException as exc:
    save(E+'carrand_texture_context_exports_v1_FAILED.json',dict(passed=False,completed=completed,error=repr(exc),automatic_retry=False))
    raise
save(E+'carrand_texture_context_exports_v1_DONE.json',dict(passed=True,completed=completed,
    finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),plan=plan_ref,serial=True))
print(dict(passed=True,exported_parts=len(completed)),flush=True)
