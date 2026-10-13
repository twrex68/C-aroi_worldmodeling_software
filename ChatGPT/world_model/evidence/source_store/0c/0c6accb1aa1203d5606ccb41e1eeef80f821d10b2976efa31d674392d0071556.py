"""Serial completion or independent checking of the three missing water searches."""
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
import complete_carrand_fit_region_water_donors_v3 as builder
import verify_carrand_small_water_donors_v1 as verifier


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    verified=cfg['verification'];records=[]
    completed={}
    if verified:
        completed={r['initial_region']:r for r in load_json(bound(cfg['inputs']['water_completion']))['regions']}
    for subject in cfg['subjects']:
        ident=subject['initial_region'];child=load_json(bound(subject['profile']))
        child['inputs']['context_attempt']=subject['control'];child['inputs']['preparation_support']=subject['plan']
        child['search_padding_px']=cfg['search_padding_px']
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
    dest=report.parent/('CARRAND_REMAINING_WATER_'+('VERIFIED' if verified else 'DONORS')+'_v1.json')
    write_new_json(dest,dict(passed=all(r['passed'] for r in records),inputs=cfg['inputs'],regions=records,
        independent_verification=verified,source_and_ownership_unchanged=True,full_driver_prepared=False))
    write_new_json(report,dict(passed=all(r['passed'] for r in records),control=ref(dest)))
