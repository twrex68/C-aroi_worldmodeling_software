"""Reuse completed searches and repair the one diagnosed insufficient extent."""
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
import complete_carrand_fit_region_water_donors_v4 as builder
import verify_carrand_small_water_donors_v1 as verifier


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    prior=load_json(bound(cfg['inputs']['previous_attempt']))
    assert not prior['passed'] and prior['exit_code']==0 and prior['accounting']['active_processes']==0 and not prior['changed']
    assert prior['result']['control']==cfg['inputs']['previous_completion']
    old=load_json(bound(cfg['inputs']['previous_completion']));old={r['initial_region']:r for r in old['regions']}
    verified=cfg['verification'];records=[]
    completed={}
    if verified:completed={r['initial_region']:r for r in load_json(bound(cfg['inputs']['water_completion']))['regions']}
    for subject in cfg['subjects']:
        ident=subject['initial_region']
        if not verified and ident in (104,106):
            record=old[ident].copy();doc=load_json(bound(record['control']))
            assert doc['passed'] and all(doc['checks'].values()) and doc['inputs']['context_attempt']==subject['control']
            for key in ('profile','result','payload'):bound(record[key])
            record['reused_unchanged_from_previous_attempt']=True;records.append(record);continue
        child=load_json(bound(subject['profile']))
        child['inputs']['context_attempt']=subject['control'];child['inputs']['preparation_support']=subject['plan']
        child['inputs']['provenance_dependencies']=cfg['inputs']['provenance_dependencies']
        child['search_padding_px']=448
        child['worker_module']=(verifier if verified else builder).__name__
        child['worker_source']=ref(ROOT/'ChatGPT/model_update_review_20261009/tools'/(child['worker_module']+'.py'))
        if verified:child['inputs']['donors']=completed[ident]['control']
        directory=report.parent/('region_%03d'%ident);directory.mkdir(exist_ok=False)
        cp=directory/'profile.json';rp=directory/'worker.json';write_new_json(cp,child)
        (verifier if verified else builder).worker(rp,cp)
        result=load_json(rp);doc=load_json(bound(result['control']))
        records.append(dict(initial_region=ident,profile=ref(cp),result=ref(rp),control=result['control'],
            passed=doc['passed'],checks=len(doc['checks']),failed_checks=[k for k,v in doc['checks'].items() if not v],
            payload=doc['payload'],needed_cells=doc['needed_cells'],minimum_donor_clearance_px=doc['minimum_donor_clearance_px']))
    dest=report.parent/('CARRAND_REMAINING_WATER_'+('VERIFIED' if verified else 'DONORS')+'_v2.json')
    write_new_json(dest,dict(passed=all(r['passed'] for r in records),inputs=cfg['inputs'],regions=records,
        independent_verification=verified,source_and_ownership_unchanged=True,full_driver_prepared=False,
        diagnosed_change='The384-cell search failed222 conservative water queries in Region115 by at most15.002cells. Its448-cell search adds64cells while104/106 remain byte-identical. Original failed attempt retained; no automatic retry.'))
    write_new_json(report,dict(passed=all(r['passed'] for r in records),control=ref(dest)))
