"""Measure original native tile and finite-context needs for all52 candidates."""
import gc
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from inspect_carrand_growth_preparation_support_v1 import worker as inspect

def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p))
def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    source=load_json(bound(cfg['inputs']['candidate']));proof=load_json(bound(cfg['inputs']['candidate_verified']))
    assert source['passed'] and proof['passed'] and source['counts']['regions']==52
    rows=[]
    for row in source['regions']:
        region=row['initial_region'];folder=report.parent/('region_%03d'%region);folder.mkdir()
        local=dict(cfg);local['inputs']=dict(cfg['inputs'],regional_source=row['control'])
        p=folder/'profile.json';write_new_json(p,local);r=folder/'inspection.json'
        inspect(r,p);result=load_json(r);assert result['passed'],region
        d=load_json(bound(result['control']));assert d['passed']
        rows.append(dict(initial_region=region,control=result['control'],native_bbox=d['native_bbox'],source_bbox=d['source_bbox'],context_bbox=d['proposed_context_bbox'],candidate_cells=d['owned_cells'],missing_context_cells=d['missing_context_cells'],tiles=len(d['tiles']),passes=[q['label'] for q in d['held_pass_overlaps']],groups=d['groups'],stamp_contacts=d['stamp_contacts']))
        gc.collect()
    checks=dict(all52_measured=len(rows)==52,all_candidate_cells_retained=sum(r['candidate_cells'] for r in rows)==1377734,unique_regions=len({r['initial_region'] for r in rows})==52)
    assert all(checks.values())
    dest=report.parent/'CARRAND_GROWTH_PREPARATION_SUPPORT_BATCH_v1.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],regions=rows,counts=dict(regions=len(rows),candidate_cells=sum(r['candidate_cells'] for r in rows),missing_context_cells=sum(r['missing_context_cells'] for r in rows),tiles=sum(r['tiles'] for r in rows)),computation_only=True,full_driver_prepared=False,expanded_context_exported=False,whole_operands_verified=False,new_erosion_admitted=False,existing_fitting_targets_unchanged=True))
    write_new_json(report,dict(passed=True,control=ref(dest)))
