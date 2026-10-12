"""Versioned bounded continuation with a pinned source list, no startup AST walk."""
import faulthandler
faulthandler.enable(all_threads=True)
import argparse
import importlib
from pathlib import Path
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,run


if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args()
    stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');assert stem.startswith('carrand_fjord_numeric_') and stem.endswith('_v2')
    cfg=load_json(profile);mode=cfg['worker_kind'];assert mode in ('build','verify')
    binding=cfg['inputs']['provenance_dependencies'];assert file_identity(ROOT/binding['path'])['sha256']==binding['sha256']
    manifest=load_json(ROOT/binding['path']);assert manifest['worker_kind']==mode
    probe=cfg['inputs']['runtime_probe'];assert file_identity(ROOT/probe['path'])['sha256']==probe['sha256'] and load_json(ROOT/probe['path'])['passed']
    source=[]
    for row in manifest['sources']:
        p=ROOT/row['path'];assert file_identity(p)['sha256']==row['sha256'];source.append(p)
    module_name=('build' if mode=='build' else 'verify')+'_carrand_fjord_numeric_v1'
    original=importlib.import_module(module_name)
    assert Path(original.__file__).resolve() in [p.resolve() for p in source]
    raise SystemExit(run(__file__,profile,lambda report:original.worker(report,profile),extra_sources=tuple(source)))
