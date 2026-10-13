"""Prepare and serially run Region 143's actual fine-grid input proofs."""
import argparse
import ast
from datetime import datetime,timezone
import subprocess
import sys
from prepare_carrand_region143_context_v3 import ROOT,read,ref,save,passed,P,E,T
from launch_carrand_scoped_worker_v5 import validate_policy

STAGES=('start','k','d','u','acc','rounding','verify')


def prepare(stage):
    suffix={'start':'fine_start','rounding':'return_rounding','verify':'fine_verified'}.get(stage,'fine_'+stage)
    module={'start':'build_carrand_fit_region_fine_start_v2','rounding':'verify_carrand_fit_region_return_rounding_v2','verify':'verify_carrand_fit_region_fine_grid_v2'}.get(stage,'build_carrand_fit_region_fine_parameters_v1')
    cfg=read(P+'carrand_fit_region_012_'+suffix+'_v1.json')
    prep,pr=passed('carrand_fit_region_143_preparation_verified_v2');source,sr=passed('carrand_fit_region_143_source_verified_v1');geo,gr=passed('carrand_fit_region_143_geometry_v1')
    cfg['inputs'].update(preparation=prep['result']['control'],regional_source=source['result']['control'],source=source['result']['control'],geometry=geo['result']['control'])
    cfg['execution']=read(P+'carrand_fit_region_143_geometry_v1.json')['execution']
    cfg['execution']['prerequisites']=[dict(stage='native_source',receipt=sr,control=source['result']['control']),
        dict(stage='driver_preparation',receipt=pr,control=prep['result']['control']),dict(stage='geometry',receipt=gr,control=geo['result']['control'])]
    if stage!='start':
        r,rr=passed('carrand_fit_region_143_fine_start_v3');cfg['inputs']['fine_start']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='fine_start',receipt=rr,control=r['result']['control']))
    if stage=='verify':
        r,rr=passed('carrand_fit_region_143_return_rounding_v3');cfg['inputs']['return_rounding']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='rounded_return',receipt=rr,control=r['result']['control']))
        cfg['parameters']=[]
        for key in ('k','d','u','acc'):
            r,rr=passed('carrand_fit_region_143_fine_'+key+'_v3');cfg['parameters'].append(dict(receipt=rr,control=r['result']['control']))
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for name in (module+'.py','carrand_fit_region_native_source_v2.py','launch_carrand_scoped_worker_v5.py'):
        ast.parse((ROOT/T/name).read_text(encoding='utf-8-sig'));sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    stem='carrand_fit_region_143_'+suffix+'_v3';save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');validate_policy(cfg);save(P+stem+'.json',cfg)
    return E+stem+'.json'


def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=[*STAGES,'run']);args=ap.parse_args()
    if args.stage!='run':print(prepare(args.stage));return
    chain=E+'carrand_fit_region_143_fine_chain_v3/';(ROOT/chain).mkdir(exist_ok=False)
    hold=E+'carrand_northern_growth_chain_v2/HOLD_carrand_region143_fine_v1.json';ack=read(hold.replace('HOLD_','ACK_'))
    assert ack['hold']==ref(hold) and not ack['worker_active'] and not (ROOT/hold.replace('HOLD_','RELEASE_')).exists()
    save(chain+'START.json',dict(started_utc=datetime.now(timezone.utc).isoformat(),hold=ref(hold),serial=True,automatic_retry=False))
    completed=[]
    for stage in STAGES:
        try:receipt=prepare(stage)
        except Exception as exc:
            save(chain+'STOPPED.json',dict(stage=stage,error=str(exc),completed=completed,numerical_job_launched=False,automatic_retry=False));raise
        save(chain+stage+'_START.json',dict(receipt_path=receipt,started_utc=datetime.now(timezone.utc).isoformat()))
        p=subprocess.run([sys.executable,'-X','faulthandler','-B',str(ROOT/T/'launch_carrand_scoped_worker_v5.py'),'--report',receipt],cwd=ROOT)
        if p.returncode:
            save(chain+'STOPPED.json',dict(stage=stage,returncode=p.returncode,completed=completed,automatic_retry=False));raise SystemExit(p.returncode)
        r,rr=passed((ROOT/receipt).stem);save(chain+stage+'_RESULT.json',dict(receipt=rr,control=r['result']['control'],seconds=r['seconds']))
        completed.append(stage);print('Completed '+stage,flush=True)
    save(chain+'COMPLETE.json',dict(passed=True,completed=completed,finished_utc=datetime.now(timezone.utc).isoformat(),terrain_grown=False))


if __name__=='__main__':main()
