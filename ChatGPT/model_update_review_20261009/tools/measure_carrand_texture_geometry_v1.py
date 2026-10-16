"""Measure all59 actual native and original working-grid geometries."""
from collections import Counter
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
import measure_carrand_fit_region_geometry_v2 as measure


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    batch=load_json(bound(cfg['inputs']['preparation_batch']));assert batch['passed'] and batch['full_driver_prepared']
    rows=[]
    for entry in batch['regions']:
        ident=entry['initial_region'];child=load_json(bound(entry['profile']))
        child['inputs']['preparation']=entry['control']
        for key in ('registration','geometry_source','memory_witness','provenance_dependencies'):child['inputs'][key]=cfg['inputs'][key]
        child['worker_module']=measure.__name__;child['worker_source']=ref(ROOT/'ChatGPT/model_update_review_20261009/tools'/(measure.__name__+'.py'))
        directory=report.parent/('region_%03d'%ident);directory.mkdir(exist_ok=False)
        cp=directory/'profile.json';rp=directory/'worker.json';write_new_json(cp,child);measure.worker(rp,cp)
        r=load_json(rp);doc=load_json(bound(r['control']))
        rows.append(dict(initial_region=ident,preparation=entry['control'],profile=ref(cp),result=ref(rp),control=r['control'],passed=doc['passed'],
            checks=len(doc['checks']),native_shape=doc['shape'],model_shape=doc['model_shape'],model_cells=doc['model_cells'],fiso=doc['fiso'],branch=doc['branch'],
            movable_floor_cells=entry['movable_floor_cells'],inherited_tile_steps=entry['inherited_tile_steps'],
            inherited_pre_sediment_memory_lower_bound_bytes=doc['inherited_pre_sediment_memory_lower_bound_bytes']))
    checks=dict(all59_regions_measured=len(rows)==59,all_registered_geometry_checks_pass=all(r['passed'] for r in rows))
    dest=report.parent/'CARRAND_TEXTURE_GEOMETRY_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,
        regional_checks=sum(r['checks'] for r in rows),model_cells=sum(r['model_cells'] for r in rows),branches=dict(Counter(r['branch'] for r in rows)),
        movable_floor_cells=sum(r['movable_floor_cells'] for r in rows),full_resampling_verified=False,terrain_grown=False,
        scope='Actual registered native metrics independently checked and original fine-mode working shapes selected. This is geometry measurement; it does not execute resampling or erosion. Memory values are lower bounds only.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
