"""Run the required existing manifest validator and complete local suite."""
from pathlib import Path
import argparse,subprocess,sys,os,json

ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
os.environ['NUMBA_CACHE_DIR']=str(a.work/'n')
v=subprocess.run([sys.executable,'-B','-m','world_model.production_readiness',str(a.root/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')],capture_output=True,text=True,cwd=a.root)
(a.out/'VALIDATOR.txt').write_text(v.stdout+'\n'+v.stderr,encoding='utf-8')
assert v.returncode==0
with (a.out/'TEST_LOG.txt').open('w',encoding='utf-8') as log:
    p=subprocess.run([sys.executable,'-B',str(a.root/'ChatGPT/world_model/tools/run_contract_tests_v5.py'),'--report',str(a.out/'TESTS.json')],stdout=log,stderr=subprocess.STDOUT,cwd=a.root)
assert p.returncode==0
j=json.loads((a.out/'TESTS.json').read_text(encoding='utf-8'));assert j['passed'] and j['skipped']==[]
