"""Approved isolated Landlab installation with pinned plan and import readback."""
import importlib.metadata,json,os,subprocess,sys,time
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    env=os.environ.copy();env.update(PIP_DISABLE_PIP_VERSION_CHECK='1',PIP_NO_INPUT='1',
        PIP_CACHE_DIR=str(a.work/'pip-cache'),TEMP=str(a.work/'tmp'),TMP=str(a.work/'tmp'))
    (a.work/'tmp').mkdir()
    runtime=a.out/'environment'
    with (a.out/'INSTALL.txt').open('w',encoding='utf-8') as log:
        def run(command):
            log.write('COMMAND '+repr(command)+'\n');log.flush()
            subprocess.run(command,check=True,stdout=log,stderr=log,env=env)
        run([sys.executable,'-m','venv','--system-site-packages',str(runtime)])
        python=runtime/'Scripts/python.exe';plan=a.out/'PLAN.json'
        run([str(python),'-m','pip','install','--dry-run','--only-binary=:all:','--report',str(plan),'landlab==2.11.0'])
        data=json.loads(plan.read_bytes())
        pins=['%s==%s'%(r['metadata']['name'],r['metadata']['version']) for r in data['install']]
        (a.out/'requirements-pinned.txt').write_text('\n'.join(pins)+'\n',encoding='utf-8')
        run([str(python),'-m','pip','install','--only-binary=:all:','--report',str(a.out/'INSTALL-REPORT.json'),
            '-r',str(a.out/'requirements-pinned.txt')])
        run([str(python),'-m','pip','check'])
        probe='''import json,sys,importlib.metadata as m
import landlab,numpy,scipy
from landlab import RasterModelGrid
from landlab.components import FlowAccumulator,Space,SpaceLargeScaleEroder,ExponentialWeatherer,DepthDependentTaylorDiffuser,DepressionFinderAndRouter
from pathlib import Path
Path(sys.argv[1]).write_text(json.dumps(dict(python=sys.version,landlab=m.version('landlab'),numpy=numpy.__version__,scipy=scipy.__version__,components=['FlowAccumulator','Space','SpaceLargeScaleEroder','ExponentialWeatherer','DepthDependentTaylorDiffuser','DepressionFinderAndRouter'],all_imported=True),indent=2)+'\\n')
'''
        run([str(python),'-B','-c',probe,str(a.out/'IMPORTS.json')])
        with (a.out/'FREEZE.txt').open('w',encoding='utf-8') as f:
            subprocess.run([str(python),'-m','pip','freeze'],stdout=f,stderr=log,check=True,env=env)
    before=sum(p.stat().st_size for p in runtime.rglob('*') if p.is_file())
    (a.out/'ENVIRONMENT.json').write_text(json.dumps(dict(authority='Author: landlab installation is approved',
        interpreter=str(python),runtime_bytes=before,system_site_packages=True,
        base_interpreter=sys.executable,version='2.11.0',plan=file_identity(plan),
        installed_report=file_identity(a.out/'INSTALL-REPORT.json'),imports=file_identity(a.out/'IMPORTS.json'),
        original_environment_modified=False),indent=2)+'\n',encoding='utf-8')
    print('Approved Landlab2.11.0 isolated environment installed and imports verified.',flush=True)


if __name__=='__main__':dispatch(main)
