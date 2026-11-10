"""Restore the author-approved 31 Oct three-wheel installation after host loss.
REUSE CHECK: approved_solver_install_20261031 (the author's exact approved
installation, executed 2026-10-31, receipt clarabel_install_20261031). The
host's Python user-site directory (AppData/Roaming/Python) vanished between
the successful 8 Nov r5 fit and 9 Nov; the three retained wheels are
hash-verified against the approval record and reinstalled with the same pip
invocation. This re-executes a recorded approval; it is not a new
installation decision. No other package, index access or version change.
"""
import hashlib,json,os,site,subprocess,sys,time,traceback
from pathlib import Path
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
work=ev/'_w_clarabel_restore_20261109_r2';out=ev/'clarabel_restore_20261109_r2'
work.mkdir();out.mkdir();temp=work/'temp';temp.mkdir()
def save(name,obj):
 with (out/name).open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
target=Path(site.getusersitepackages());assert site.ENABLE_USER_SITE
assert str(target).replace('\\','/').endswith('AppData/Roaming/Python/Python313/site-packages')
src=ev/'clarabel_install_20261031'
expected={'clarabel':'557d5148a4377ae1980b65d00605ae870a8f34f95f0f6a41e04aa6d3edf67148',
 'cffi':'1aa5645c30469b09530c4ebca77ebf8f17618293c58f8549cb1a543a50236e7d',
 'pycparser':'a076f3f489b39b43ed13563a1dafe42447445bec2e294154ec5c57fcdda4c85e'}
files=[]
for w in sorted(src.glob('*.whl')):
 pkg=w.name.split('-')[0]
 with w.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
 assert digest==expected[pkg],(w.name,digest)
 files.append(str(w))
assert len(files)==3
def snapshot(p):return {str(x):(x.stat().st_size if x.is_file() else None) for x in p.rglob('*')} if p.exists() else {}
before=snapshot(target)
assert not any(str(target/n) in before for n in expected),'packages already present; nothing to restore'
save('BEFORE.json',dict(status='RESTORE_STARTED',target=str(target),target_existed=target.exists(),before_count=len(before),approval_record=str(src/'INSTALLATION.json'),host_loss='AppData/Roaming/Python absent on 2026-11-09 although the 8 Nov r5 fit used clarabel 0.11.1 from it',wheels=[dict(path=f,sha256=expected[Path(f).name.split('-')[0]]) for f in files]))
environment=dict(os.environ,TEMP=str(temp),TMP=str(temp),PIP_DISABLE_PIP_VERSION_CHECK='1')
command=[sys.executable,'-B','-m','pip','--log',str(work/'pip.log'),'install','--user','--no-deps','--no-compile','--no-cache-dir','--no-index','--no-clean',*files]
started=time.perf_counter()
with (work/'install.log').open('x',encoding='utf-8') as log:
 code=subprocess.run(command,env=environment,stdout=log,stderr=subprocess.STDOUT).returncode
assert code==0,'pip failed; see install.log'
after=snapshot(target);changed=sorted(p for p in after if p not in before)
probe=subprocess.run([sys.executable,'-B','-c','import clarabel,importlib.metadata;print(importlib.metadata.version("clarabel"))'],capture_output=True,text=True)
assert probe.returncode==0 and probe.stdout.strip()=='0.11.1',(probe.stdout,probe.stderr)
save('RESTORE.json',dict(status='APPROVED_INSTALLATION_RESTORED',seconds=time.perf_counter()-started,pip_exit=code,new_paths=len(changed),clarabel_version='0.11.1',import_verified=True,note='Re-execution of the recorded 2026-10-31 approved installation from the retained hash-verified wheels after host loss of the user-site directory; no new package, version or index access.'))
print(json.dumps(dict(status='APPROVED_INSTALLATION_RESTORED',new_paths=len(changed),version='0.11.1')))
