"""Relocate approved numerical dependencies into an isolated project venv.
REUSE CHECK: clarabel_restore_20261109_r2 supplies the three verified wheels;
requirements-ci.txt supplies numerical pins. Standard venv/pip and owner v3
are reused. The user-site restore cannot isolate imports, so this task uses
the standard project venv instead. No production kernel or version changes.
"""
from pathlib import Path
import hashlib, json, os, subprocess, sys, traceback, venv

root=Path(__file__).resolve().parents[4]; package=root/'ChatGPT/world_model'
work=package/'.venv_install_20261110'; target=package/'.venv'; work.mkdir()
assert not target.exists()
temp=work/'temp';temp.mkdir();wheels=work/'wheels';wheels.mkdir()
env=dict(os.environ,TEMP=str(temp),TMP=str(temp),PIP_DISABLE_PIP_VERSION_CHECK='1',PYTHONNOUSERSITE='1')
env.pop('PYTHONPATH',None)
def save(name,obj):
    with (work/name).open('x',encoding='utf-8') as f:
        json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
def failure(k,v,t):
    with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=failure
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(name,args):
    with (work/name).open('x',encoding='utf-8') as log:
        subprocess.run(args,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
src=package/'evidence/LP_R04_20261025/clarabel_install_20261031'
approved={'clarabel':'557d5148a4377ae1980b65d00605ae870a8f34f95f0f6a41e04aa6d3edf67148',
 'cffi':'1aa5645c30469b09530c4ebca77ebf8f17618293c58f8549cb1a543a50236e7d',
 'pycparser':'a076f3f489b39b43ed13563a1dafe42447445bec2e294154ec5c57fcdda4c85e'}
retained=sorted(src.glob('*.whl'));assert len(retained)==3
for p in retained:assert sha(p)==approved[p.name.split('-')[0]]
requirements=[s.strip() for s in (package/'requirements-ci.txt').read_text(encoding='utf-8').splitlines()
              if s.strip() and not s.startswith('#') and not s.startswith('clarabel==')]
save('BEFORE.json',dict(authorization='10 November user instruction: move solver into project-local environment',
    target=str(target),system_site_packages=False,retained_wheels=[dict(path=str(p),sha256=sha(p)) for p in retained],
    other_requirements=requirements,source_requirements_sha256=sha(package/'requirements-ci.txt')))
venv.EnvBuilder(with_pip=True,system_site_packages=False,symlinks=False).create(target)
py=target/'Scripts/python.exe'
run('download.log',[str(py),'-I','-B','-m','pip','--disable-pip-version-check','download','--only-binary=:all:',
    '--no-deps','--no-cache-dir','--timeout','30','--retries','1','--index-url','https://pypi.org/simple',
    '--dest',str(wheels),*requirements])
packages=retained+sorted(wheels.glob('*.whl'));assert len(packages)==9
save('WHEELS.json',dict(files=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in packages]))
run('install.log',[str(py),'-I','-B','-m','pip','--disable-pip-version-check','install','--no-index','--no-deps',
    '--no-compile','--no-cache-dir','--report',str(work/'pip_install_report.json'),*map(str,packages)])
run('pip_check.log',[str(py),'-I','-B','-m','pip','check'])
probe="""import importlib,json,site,sys
from pathlib import Path
names=['numpy','scipy','numba','llvmlite','PIL','pyamg','clarabel','cffi','pycparser']
modules={n:importlib.import_module(n) for n in names}
prefix=Path(sys.prefix).resolve();assert not site.ENABLE_USER_SITE
assert all(Path(m.__file__).resolve().is_relative_to(prefix) for m in modules.values())
assert all('AppData/Roaming/Python' not in p.replace('\\\\','/') for p in sys.path)
print(json.dumps(dict(prefix=str(prefix),base_prefix=sys.base_prefix,user_site_enabled=site.ENABLE_USER_SITE,
 packages={n:dict(version=m.__version__,path=m.__file__) for n,m in modules.items()},sys_path=sys.path)))
"""
result=subprocess.run([str(py),'-I','-B','-c',probe],env=env,capture_output=True,text=True,check=True)
observation=json.loads(result.stdout)
expected=dict(numpy='2.5.3',scipy='1.18.1',numba='0.67.0',llvmlite='0.49.0',PIL='12.3.0',
              pyamg='5.3.0',clarabel='0.11.1',cffi='2.1.1',pycparser='3.12')
assert {n:d['version'] for n,d in observation['packages'].items()}==expected
save('INSTALLATION.json',dict(status='ISOLATED_PROJECT_ENVIRONMENT_INSTALLED',probe=observation,
    user_site_modified=False,existing_global_packages_modified=False,tests_pending=True))
print('Project environment installed; every numerical package resolves inside .venv',flush=True)
