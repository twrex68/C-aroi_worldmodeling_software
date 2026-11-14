"""Run the existing v5 suite with a durable copy of its normal progress text.

REUSE CHECK: nq13 in-process validator/main entry, same discovery, dependency
checks and assertions. Only the runner's StringIO output gets a flushed tee;
the global io/unittest modules and tests are unchanged. No extra subprocess.
Prepared for the next authorized pass, not executed in si14.
"""
import argparse,contextlib,io,json,os
from pathlib import Path
from types import SimpleNamespace
from world_model.production_readiness import audit_manifest
from world_model.tools import run_contract_tests_v5 as runner

p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
os.environ['NUMBA_CACHE_DIR']=str(a.work/'n')
manifest=a.root/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json'
result=audit_manifest(json.loads(manifest.read_text(encoding='utf-8')),a.root)
(a.out/'VALIDATOR.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
assert result['manifest_valid'] and not result['production_ready']
with (a.out/'TEST_PROGRESS.txt').open('x',encoding='utf-8') as progress:
    class Tee(io.StringIO):
        def write(self,value):
            progress.write(value);progress.flush()
            return super().write(value)
    previous=runner.io
    runner.io=SimpleNamespace(StringIO=Tee)
    try:
        with (a.out/'TEST_LOG.txt').open('x',encoding='utf-8') as log:
            with contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
                code=runner.main(['--report',str(a.out/'TESTS.json')])
    finally:runner.io=previous
report=json.loads((a.out/'TESTS.json').read_text(encoding='utf-8'))
assert report['skipped']==[]
raise SystemExit(code)
