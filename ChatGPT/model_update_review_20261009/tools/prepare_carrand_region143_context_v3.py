"""Stdlib-only profile construction after the retained PowerShell setup fault."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
P='ChatGPT/world_model/profiles/';E='ChatGPT/world_model/evidence/';T='ChatGPT/model_update_review_20261009/tools/'


def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def ref(p):
    q=ROOT/p
    with q.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    return dict(path=p,bytes=q.stat().st_size,sha256=sha)
def save(p,value):
    with (ROOT/p).open('x',encoding='utf-8') as f:json.dump(value,f,ensure_ascii=False,indent=2)
def passed(stem):
    path=E+stem+'.json';r=read(path)
    assert r['passed'] and r['accounting']['active_processes']==0 and not r['changed'],stem
    assert ref(r['result']['control']['path'])==r['result']['control']
    return r,ref(path)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['parts','verify']);args=ap.parse_args()
    diagnostic,dr=passed('carrand_region143_setup_diagnostic_v1')
    source,sr=passed('carrand_fit_region_143_source_verified_v1');plan,pr=passed('carrand_fit_region_143_preparation_support_v2')
    plan_doc=read(plan['result']['control']['path']);assert plan_doc['initial_region']==143 and len(plan_doc['parts'])==5
    if args.stage=='parts':
        base=read(P+'carrand_fit_region_012_context_part_01_v1.json');module='export_carrand_preparation_context_v1'
        names=[('carrand_fit_region_143_context_part_%02d_v2'%i,i) for i in range(1,6)]
    else:
        base=read(P+'carrand_fit_region_012_context_verified_v1.json');module='verify_carrand_fit_region_context_v2'
        names=[('carrand_fit_region_143_context_verified_v1',None)]
    deps=read(base['inputs']['provenance_dependencies']['path']);extra=[T+module+'.py',T+'carrand_fit_region_context_reader_v2.py']
    sources={r['path']:r for r in deps['sources']}
    sources.update({p:ref(p) for p in extra});deps['sources']=[sources[k] for k in sorted(sources)]
    execution=read(P+'carrand_postgrowth_groups_v1.json')['execution']
    execution['prerequisites'] += [dict(stage='fit_region_source',receipt=sr,control=source['result']['control']),
        dict(stage='fit_region_context_plan',receipt=pr,control=plan['result']['control']),
        dict(stage='profile_setup_diagnostic',receipt=dr,control=diagnostic['result']['control'])]
    for name,part in names:
        cfg=copy.deepcopy(base);cfg['execution']=execution;cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
        save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
        cfg['inputs'].update(plan=plan['result']['control'],setup_diagnostic=diagnostic['result']['control'],
            setup_incident=ref(E+'carrand_region143_profile_setup_native_fault_v1.json'))
        if part is not None:cfg['part']=part
        else:
            cfg['inputs']['regional_source']=source['result']['control']
            cfg['inputs']['held_passes']=ref(E+'carrand_held_pass_support_v1.work/CARRAND_HELD_PASS_SUPPORT_v1.json')
            for key,suffix in [('saddle_application','saddles_applied'),('saddle_verified','saddles_verified'),('held_geometry','saddle_geometry')]:
                r,_=passed('carrand_fit_region_143_'+suffix+'_v1');cfg['inputs'][key]=r['result']['control']
            cfg['parts']=[]
            for i in range(1,6):
                r,rr=passed('carrand_fit_region_143_context_part_%02d_v2'%i)
                cfg['parts'].append(dict(receipt=rr,control=r['result']['control']))
        save(P+name+'.json',cfg)
    print(json.dumps(dict(prepared=[n for n,_ in names],stdlib_only_profile_builder=True,numerical_jobs_launched=False)))


if __name__=='__main__':main()
