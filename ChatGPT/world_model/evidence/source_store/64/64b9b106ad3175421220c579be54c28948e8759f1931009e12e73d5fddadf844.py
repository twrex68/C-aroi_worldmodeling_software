"""One explicit bounded import/JIT/profile/AST probe after fjord startup fault."""
import ast
import faulthandler
import json
from pathlib import Path
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import diagnose_carrand_runtime_v2 as previous_probe
PROFILE=PKG/'profiles/carrand_runtime_probe_v3.json'


def worker(report):
    cfg=load_json(PROFILE);previous_probe.PROFILE=PROFILE
    sub=report.with_name('profile_worker.json');previous_probe.worker(sub);prior=load_json(sub)
    assert prior['passed'];checks=dict(prior['checks']);sources={}
    for key in ('verifier_receipt','producer_receipt'):
        receipt=load_json(ROOT/cfg['inputs'][key]['path']);assert receipt['passed']
        for row in receipt['identities']:
            if row['path'].endswith('.py'):sources[row['path']]=row
    with (report.parent/'ast_stages.jsonl').open('x',encoding='utf-8') as log,(report.parent/'ast_fault.log').open('x') as faults:
        faulthandler.enable(file=faults,all_threads=True);nodes=0
        for path,row in sorted(sources.items()):
            assert file_identity(ROOT/path)['sha256']==row['sha256']
            log.write(json.dumps(dict(stage='before_ast',path=path))+'\n');log.flush()
            tree=ast.parse((ROOT/path).read_text(encoding='utf-8'));count=0
            for node in ast.walk(tree):
                names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
                count+=1
            assert file_identity(ROOT/path)['sha256']==row['sha256'];nodes+=count
            log.write(json.dumps(dict(stage='after_ast',path=path,nodes=count))+'\n');log.flush()
        checks['every_frozen_dependency_parsed_and_walked_once']=len(sources)>0
        checks['all_source_identities_unchanged']=True
        faulthandler.disable()
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],runtime=prior['runtime'],source_files=len(sources),ast_nodes=nodes,
        scope='One explicit bounded pinned-runtime diagnostic: earlier 357-cell profile oracle, import/JIT tests, and one logged parse/walk over the exact dependencies of passing fjord jobs. No failed batch verification is rerun, model array changed, root cause established, runtime repaired or heavy-run stability certified.'))


if __name__=='__main__':
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(Path(previous_probe.__file__),)))
