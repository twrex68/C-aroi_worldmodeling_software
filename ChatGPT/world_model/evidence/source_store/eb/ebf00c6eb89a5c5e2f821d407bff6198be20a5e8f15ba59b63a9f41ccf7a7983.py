"""Bind all 63 local proofs, independently repaired donors and exact noises."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from prepare_carrand_region143_noise_v2 import NAMES
from launch_carrand_scoped_worker_v5 import bound,validate_policy
from carrand_bounded_job_v1 import load_json,write_new_json,file_identity


def prepare():
    cfg=read(P+'carrand_remaining_context_survey_v1.json')
    for key,stem in (('context_survey','carrand_remaining_context_survey_v1'),
        ('requirements','carrand_remaining_driver_requirements_v1'),
        ('water_completion','carrand_remaining_water_donors_v2'),('water_verification','carrand_remaining_water_verified_v2')):
        r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
    cfg['noise_batches']={}
    for name in NAMES:
        r,rr=passed('carrand_remaining_noise_'+name+'_v1');cfg['noise_batches'][name]=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='noise_'+name,receipt=rr,control=r['result']['control']))
    module='close_carrand_remaining_context_v1';cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    sources[T+module+'.py']=ref(T+module+'.py');deps['sources']=[sources[k] for k in sorted(sources)]
    stem='carrand_remaining_context_closed_v1';save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');validate_policy(cfg);save(P+stem+'.json',cfg)
    print(E+stem+'.json')


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    survey=load_json(bound(cfg['inputs']['context_survey']));requirements=load_json(bound(cfg['inputs']['requirements']))
    completed=load_json(bound(cfg['inputs']['water_completion']));verified=load_json(bound(cfg['inputs']['water_verification']))
    assert all(d['passed'] for d in (survey,requirements,completed,verified)) and verified['independent_verification']
    assert verified['inputs']['water_completion']==cfg['inputs']['water_completion']
    assert requirements['inputs']['context_survey']==cfg['inputs']['context_survey']
    completion={r['initial_region']:r for r in completed['regions']};verification={r['initial_region']:r for r in verified['regions']}
    reqs={r['initial_region']:r for r in requirements['regions']}
    assert sorted(completion)==sorted(verification)==[104,106,115]
    noise={}
    for name,r in cfg['noise_batches'].items():
        doc=load_json(bound(r));assert doc['passed'] and doc['spec']['id']==name
        assert doc['inputs']['context_survey']==cfg['inputs']['context_survey']
        noise[name]={entry['initial_region']:entry for entry in doc['regions']}
    checks={};rows=[]
    for row in survey['regions']:
        label=row['initial_region'];local=load_json(bound(row['control']));req=reqs[label]
        assert req['context_proof']==row['control']
        failed=[k for k,v in local['checks'].items() if not v]
        water=None;proof=None
        if label in completion:
            assert failed==['all_needed_fjord_water_donors_inside_complete_context']
            water=completion[label]['control'];proof=verification[label]['control']
            built=load_json(bound(water));checked=load_json(bound(proof))
            assert built['passed'] and checked['passed'] and all(checked['checks'].values())
            assert checked['inputs']['donors']==water and built['inputs']['context_attempt']==row['control']
            assert built['native_bbox']==checked['native_bbox']==local['native_bbox']
            assert built['unproven_cells']==0 and checked['payload']==built['payload']
            bound(built['payload'])
        else:assert not failed and local['passed']
        checks['region_%03d_context_dependencies_closed'%label]=True
        checks['region_%03d_original_preparation_requirements'%label]=all(v for k,v in req['checks'].items() if k!='context_closure_verified')
        operands={}
        for name,entries in noise.items():
            item=entries[label];doc=load_json(bound(item['control']))
            assert doc['passed'] and doc['native_bbox']==local['native_bbox'] and doc['initial_region']==label
            assert doc['spec']['id']==name and all(doc['checks'].values());bound(doc['payload'])
            operands[name]=item['control']
        checks['region_%03d_all_noise_dependencies_bound'%label]=set(operands)==set(NAMES) and set(req['required_noise_names'])<=set(operands)
        rows.append(dict(initial_region=label,source=row['source'],plan=row['plan'],context_profile=row['profile'],
            local_context_proof=row['control'],local_geometry_payload=row['payload'],
            water_completion=water,water_verification=proof,noises=operands,
            required_noise_names=req['required_noise_names'],island_group_closure=req['island_group_closure'],
            owned_cells=req['owned_cells'],context_cells=req['context_cells'],
            ready_for_native_preparation=True,full_driver_prepared=False))
    checks['all63_separate_regions_present']=len(rows)==63
    checks['all687724_owned_cells_preserved']=sum(r['owned_cells'] for r in rows)==687724
    dest=report.parent/'CARRAND_REMAINING_CONTEXT_CLOSED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],noise_batches=cfg['noise_batches'],regions=rows,
        completed_water_repairs=[104,106,115],full_driver_prepared=False,terrain_grown=False,whole_fits_complete=False,
        scope='All original context/preparation dependencies are now bound, including independent extended water searches for three failed local proofs. Each region retains separate ownership, source, context and noise arrays. This admits original native preparation; it does not claim that preparation, resampling or erosion has run.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['prepare']);parser.parse_args();prepare()
