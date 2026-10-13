"""Independent complete numeric source assembly for all remaining regions."""
import copy
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
import verify_carrand_fit_region_source_v5 as verifier


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    plan=load_json(bound(cfg['inputs']['all_plans']));proof=load_json(bound(cfg['inputs']['plan_verification']))
    assert plan['passed'] and proof['passed'] and proof['inputs']['plan']==cfg['inputs']['all_plans']
    source_parts={}
    for pair in cfg['parts']:
        receipt=load_json(bound(pair['receipt']));doc=load_json(bound(pair['control']))
        assert receipt['passed'] and doc['passed'] and not receipt['changed'] and receipt['accounting']['active_processes']==0
        assert receipt['result']['control']==pair['control'];assert doc['part'] not in source_parts
        source_parts[doc['part']]=(pair,doc)
    assert sorted(source_parts)==[p['part'] for p in plan['parts']]
    results=[];checks={};total_bytes=0
    for entry in plan['regions']:
        label=entry['initial_region'];subcfg=copy.deepcopy(cfg);subcfg['inputs']['plan']=entry['control']
        subcfg['parts']=[pair for pair,doc in source_parts.values() if any(t['initial_region']==label for t in doc['tiles'])]
        subcfg['worker_module']='verify_carrand_fit_region_source_v5';subcfg['worker_source']=cfg['region_worker']
        directory=report.parent/('region_%03d'%label);directory.mkdir(exist_ok=False)
        config=directory/'profile.json';subreport=directory/'worker.json';write_new_json(config,subcfg)
        verifier.worker(subreport,config)
        result=load_json(subreport);doc=load_json(bound(result['control']));assert result['passed'] and doc['passed']
        total_bytes+=doc['payload']['bytes'];assert total_bytes<125*1048576
        checks['region_%03d_all_independent_source_checks'%label]=all(doc['checks'].values())
        results.append(dict(initial_region=label,profile=ref(config),result=ref(subreport),control=result['control'],payload=doc['payload'],
            checks=len(doc['checks']),source_cells=doc['complete_source_cells'],owned_cells=doc['movable_source_cells'],
            prior_overlap_cells=doc['shared_prior_source_cells'],bank_controls=doc['bank_controls'],valley_controls=doc['valley_controls']))
    checks['all_regions_independently_assembled']=[r['initial_region'] for r in results]==[r['initial_region'] for r in plan['regions']]
    checks['all_owned_cells_accounted']=sum(r['owned_cells'] for r in results)==plan['owned_cells']
    checks['all_buffer_cells_accounted']=sum(r['source_cells'] for r in results)==plan['buffer_cells_including_overlaps']
    dest=report.parent/'CARRAND_REMAINING_NUMERIC_SOURCES_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],parts=cfg['parts'],regions=results,
        source_checks=sum(r['checks'] for r in results),source_cells=sum(r['source_cells'] for r in results),owned_cells=sum(r['owned_cells'] for r in results),
        output_array_bytes=total_bytes,complete_numeric_source_serialized=True,full_driver_prepared=False,terrain_grown=False,
        scope='Each remaining region independently checks full source coverage, actual positive-domain ownership, physical controls, source carry equations, relative fields, separate lake IDs and any prior overlap. Its complete source array remains separate. Original driver preparation, nonlocal donors, fine grid and erosion still follow.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
