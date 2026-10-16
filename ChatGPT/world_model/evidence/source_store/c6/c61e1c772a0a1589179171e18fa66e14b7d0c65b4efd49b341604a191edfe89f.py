"""Run the unchanged independent source verifier on bounded context batches."""
import copy
import gc
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
import verify_carrand_fit_region_source_v5 as verifier

def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))

def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    assert ref(ROOT/'ChatGPT/model_update_review_20261009/tools/verify_carrand_fit_region_source_v5.py')==cfg['region_worker']
    plan=load_json(bound(cfg['inputs']['all_plans']));proof=load_json(bound(cfg['inputs']['plan_verification']))
    assert plan['passed'] and proof['passed'] and proof['inputs']['plan']==cfg['inputs']['all_plans']
    schedule=load_json(bound(cfg['inputs']['verification_schedule']));batch=next(b for b in schedule['batches'] if b['batch']==cfg['batch'])
    assert batch['regions']==cfg['selected_regions'] and schedule['exports']==cfg['parts']
    entries=[r for r in plan['regions'] if r['initial_region'] in cfg['selected_regions']]
    assert [r['initial_region'] for r in entries]==cfg['selected_regions']
    parts={}
    for pair in cfg['parts']:
        receipt=load_json(bound(pair['receipt']));d=load_json(bound(pair['control']))
        assert receipt['passed'] and d['passed'] and not receipt['changed'] and receipt['accounting']['active_processes']==0
        assert receipt['result']['control']==pair['control'] and d['part'] not in parts
        parts[d['part']]=(pair,d)
    assert sorted(parts)==[p['part'] for p in plan['parts']]
    results=[];checks={};total=0
    for entry in entries:
        label=entry['initial_region'];sub=copy.deepcopy(cfg);sub['inputs']['plan']=entry['control']
        sub['parts']=[pair for pair,d in parts.values() if any(t['initial_region']==label for t in d['tiles'])]
        sub.update(worker_module='verify_carrand_fit_region_source_v5',worker_source=cfg['region_worker'])
        directory=report.parent/('region_%03d'%label);directory.mkdir(exist_ok=False)
        config=directory/'profile.json';result=directory/'worker.json';write_new_json(config,sub)
        verifier.worker(result,config)
        out=load_json(result);d=load_json(bound(out['control']));assert out['passed'] and d['passed']
        total+=d['payload']['bytes'];assert total<240*1048576
        checks['region_%03d_all_original_source_checks'%label]=all(d['checks'].values())
        results.append(dict(initial_region=label,profile=ref(config),result=ref(result),control=out['control'],payload=d['payload'],checks=len(d['checks']),source_cells=d['complete_source_cells'],context_candidate_cells=d['movable_source_cells'],held_pass_dependencies=d['held_pass_dependencies'],saddle_preparation_pending=d['saddle_preparation_pending'],computation_only=True,target_ownership_admitted=False))
        gc.collect()
    checks['all_selected_regions_independently_assembled']=[r['initial_region'] for r in results]==cfg['selected_regions']
    checks['all_context_cells_accounted']=sum(r['context_candidate_cells'] for r in results)==sum(r['owned_cells'] for r in entries)
    checks['all_buffer_cells_accounted']=sum(r['source_cells'] for r in results)==sum(r['buffer_cells'] for r in entries)
    dest=report.parent/'CARRAND_GROWTH_SOURCE_BATCH_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],parts=cfg['parts'],batch=cfg['batch'],regions=results,source_checks=sum(r['checks'] for r in results),source_cells=sum(r['source_cells'] for r in results),context_candidate_cells=sum(r['context_candidate_cells'] for r in results),output_array_bytes=total,complete_numeric_source_serialized=True,computation_only=True,target_ownership_admitted=False,actual_growth_ownership_verified=False,full_driver_prepared=False,terrain_grown=False,scope='Unchanged original independent source verifier checks every tile equation and complete pre-saddle component. All source arrays retained separately. Pass effects, original transient preparation and actual erosion ownership still follow; these are computation-only sources.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
