"""Independent source/land checks and honest nonlocal closure measurements."""
import copy
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
import verify_carrand_fit_region_context_v5 as verifier

NONLOCAL={'all_needed_fjord_water_donors_inside_complete_context','all_tile_stamp_clock_donors_complete',
          'lones_whole_components_present','hills_whole_components_present'}


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    schedule=load_json(bound(cfg['inputs']['context_schedule']));assert schedule['passed']
    parts={}
    for pair in cfg['parts']:
        receipt=load_json(bound(pair['receipt']));doc=load_json(bound(pair['control']))
        assert receipt['passed'] and not receipt['changed'] and receipt['accounting']['active_processes']==0 and receipt['result']['control']==pair['control']
        assert doc['passed'] and doc['inputs']['plan']==cfg['inputs']['context_schedule']
        assert doc['tiles'] and doc['part'] not in parts
        expected=next(p for p in schedule['parts'] if p['part']==doc['part'])
        assert [(r['id'],r['bbox']) for r in doc['tiles']]==[(r['id'],r['bbox']) for r in expected['tiles']]
        parts[doc['part']]=(pair,doc)
    assert len(parts)==len(schedule['parts']);rows=[];checks={};missing=[]
    for entry in schedule['regions']:
        label=entry['initial_region'];child=copy.deepcopy(cfg)
        child['inputs']['regional_source']=entry['source'];child['inputs']['plan']=entry['control']
        child['parts']=[pair for pair,doc in parts.values() if any(t['initial_region']==label for t in doc['tiles'])]
        child['worker_module']='verify_carrand_fit_region_context_v5';child['worker_source']=cfg['region_worker']
        directory=report.parent/('region_%03d'%label);directory.mkdir(exist_ok=False)
        cp=directory/'profile.json';rp=directory/'worker.json';write_new_json(cp,child);verifier.worker(rp,cp)
        result=load_json(rp);doc=load_json(bound(result['control']));failed=[k for k,v in doc['checks'].items() if not v]
        checks['region_%03d_all_land_source_routing_and_coverage_checks'%label]=not (set(failed)-NONLOCAL)
        rows.append(dict(initial_region=label,source=entry['source'],plan=entry['control'],profile=ref(cp),result=ref(rp),control=result['control'],payload=doc['payload'],
            checks=len(doc['checks']),passed_checks=sum(doc['checks'].values()),failed_checks=failed,
            context_closure_complete=doc['passed'],cells=doc['cells'],ring_cells=doc['ring_cells'],land_controls=doc['land_controls'],
            missing_water_donor_cells=doc['missing_water_donor_cells'],stamp_components=doc['stamp_components']))
        if failed:missing.append(dict(initial_region=label,failed_checks=failed))
    checks['all_regions_surveyed']=[r['initial_region'] for r in rows]==[r['initial_region'] for r in schedule['regions']]
    dest=report.parent/'CARRAND_REMAINING_CONTEXT_SURVEY_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],parts=cfg['parts'],regions=rows,
        structural_checks=sum(r['checks']-len([k for k in NONLOCAL]) for r in rows),total_checks=sum(r['checks'] for r in rows),passed_checks=sum(r['passed_checks'] for r in rows),
        cells=sum(r['cells'] for r in rows),ring_cells=sum(r['ring_cells'] for r in rows),unresolved_context_regions=missing,
        all_context_closure_gates_passed=not missing,full_driver_prepared=False,terrain_grown=False,
        scope='Successful survey means source arithmetic, routing, land controls and coverage pass. Nonlocal water/clock or whole-stamp closure failures remain explicitly unresolved and block driver admission for those regions; their local records retain passed=false. No failed gate is relabelled green.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
