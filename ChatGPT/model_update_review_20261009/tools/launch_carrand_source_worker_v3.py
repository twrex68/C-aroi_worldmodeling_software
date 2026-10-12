"""Lazy numerical imports inside the existing bounded job, with fresh caches."""
import faulthandler
faulthandler.enable(all_threads=True)
import argparse
import importlib
import json
from pathlib import Path
import sys
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run


def worker(report,profile):
    cfg=load_json(profile);prefix=(report.parent/'empty_bytecode_cache').resolve();assert not prefix.exists()
    assert not any(k=='numpy' or k.startswith('scipy') for k in sys.modules)
    sys.pycache_prefix=str(prefix);sys.dont_write_bytecode=True
    with (report.parent/'import_stages.jsonl').open('x',encoding='utf-8') as log,(report.parent/'import_fault.log').open('x') as faults:
        previous_stderr=sys.stderr;sys.stderr=faults;faulthandler.enable(file=faults,all_threads=True)
        try:
            log.write(json.dumps(dict(stage='before_numerical_import',worker=cfg['worker_module'],prefix=str(prefix),cache_writes=False))+'\n');log.flush()
            module=importlib.import_module(cfg['worker_module']);faulthandler.enable(file=faults,all_threads=True)
            assert file_identity(Path(module.__file__))['sha256']==cfg['worker_source']['sha256']
            selected=[]
            for name in ('numpy','scipy','scipy.ndimage','scipy.special','scipy._lib._docscrape'):
                m=importlib.import_module(name);cache=Path(m.__cached__);assert cache.is_relative_to(prefix) and not cache.exists();selected.append(dict(module=name,cache_path=str(cache),cache_exists=False))
            log.write(json.dumps(dict(stage='after_numerical_import',modules=selected))+'\n');log.flush()
            if cfg['worker_api']=='profile':module.worker(report,profile)
            elif cfg['worker_api']=='fixed':module.PROFILE=profile;module.worker(report)
            else:raise ValueError('Unknown worker API')
            assert not prefix.exists() and sys.dont_write_bytecode
            write_new_json(report.parent/'import_policy.json',dict(passed=True,heavy_imports_inside_owned_worker=True,parent_imported_numerical_modules=False,pycache_prefix=str(prefix),bytecode_writes_disabled=True,cache_prefix_created=False,worker_source=cfg['worker_source'],modules=selected,
                scope='Per-process source-import isolation only. Installed runtime unchanged; no cache corruption or native-crash root cause established.'))
            log.write(json.dumps(dict(stage='worker_complete'))+'\n');log.flush()
        finally:
            faulthandler.disable();sys.stderr=previous_stderr


if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args();stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');cfg=load_json(profile);r=cfg['inputs']['provenance_dependencies'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];extra=[]
    probe=cfg['inputs']['runtime_probe'];assert file_identity(ROOT/probe['path'])['sha256']==probe['sha256'] and load_json(ROOT/probe['path'])['passed']
    for row in load_json(ROOT/r['path'])['sources']:
        p=ROOT/row['path'];assert file_identity(p)['sha256']==row['sha256'];extra.append(p)
    source=cfg['worker_source'];assert file_identity(ROOT/source['path'])['sha256']==source['sha256'];extra.append(ROOT/source['path'])
    assert not any(k=='numpy' or k.startswith('scipy') for k in sys.modules)
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(extra)))
