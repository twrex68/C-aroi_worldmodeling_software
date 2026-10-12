"""Bounded source-import probe after the preserved interpreter cache abort."""
import faulthandler
faulthandler.enable(all_threads=True)
import importlib
import json
from pathlib import Path
import sys
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
PROFILE=PKG/'profiles/carrand_runtime_probe_v4.json'


def worker(report):
    cfg=load_json(PROFILE)
    for key,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],key
    prefix=(report.parent/'empty_bytecode_cache').resolve();assert not prefix.exists();sys.pycache_prefix=str(prefix);sys.dont_write_bytecode=True
    with (report.parent/'source_import_stages.jsonl').open('x',encoding='utf-8') as log,(report.parent/'source_import_fault.log').open('x') as faults:
        faulthandler.enable(file=faults,all_threads=True)
        def stage(name,**values):log.write(json.dumps(dict(stage=name,**values))+'\n');log.flush()
        stage('before_numerical_import',pycache_prefix=sys.pycache_prefix,bytecode_writes_disabled=sys.dont_write_bytecode)
        assert not any(k=='numpy' or k.startswith('scipy') for k in sys.modules)
        previous=importlib.import_module('diagnose_carrand_runtime_v2');previous.PROFILE=PROFILE;sub=report.parent/'profile_worker.json';previous.worker(sub);prior=load_json(sub);assert prior['passed']
        faulthandler.enable(file=faults,all_threads=True);checks=dict(prior['checks']);records=[]
        for name in ('numpy','scipy','scipy.ndimage','scipy.special','scipy._lib._docscrape','scipy._lib._array_api'):
            module=importlib.import_module(name);cache=Path(module.__cached__);source=Path(module.__file__);assert cache.is_relative_to(prefix) and not cache.exists();records.append(dict(module=name,source=str(source),source_identity=file_identity(source),cache_path=str(cache),cache_exists=False))
        # Exercise the faulting documentation parser on a small deterministic
        # fixture without invoking any failed terrain batch.
        from scipy._lib._docscrape import NumpyDocString
        parsed=NumpyDocString('A diagnostic summary.\n\nParameters\n----------\nx : int\n    Input value.\n')
        checks['documentation_parser_fixture']=parsed['Summary']==['A diagnostic summary.'] and parsed['Parameters'][0].name=='x'
        checks['numerical_imports_use_new_empty_cache_prefix']=all(not r['cache_exists'] for r in records)
        checks['bytecode_writes_disabled_and_prefix_absent']=sys.dont_write_bytecode and not prefix.exists()
        stage('source_import_and_parser_passed',modules=len(records),checks=checks);assert all(checks.values())
        write_new_json(report,dict(passed=True,inputs=cfg['inputs'],checks=checks,runtime=prior['runtime'],module_sources=records,cache_prefix=str(prefix),
            scope='One explicit bounded source-import diagnostic, fault-site parser fixture and prior JIT/357-cell physical-profile oracle. Numerical imports occur only inside the owned worker, bypassing existing bytecode caches with writes disabled. No numerical batch rerun, installed files changed, cache corruption established, root cause diagnosed or host stability certified.'))
        faulthandler.disable()


if __name__=='__main__':
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(Path(__file__).with_name('diagnose_carrand_runtime_v2.py'),)))
