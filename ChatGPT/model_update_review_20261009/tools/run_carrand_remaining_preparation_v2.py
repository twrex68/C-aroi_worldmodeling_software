"""Run original regional preparations serially, retaining separate outputs."""
import importlib
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    closed=load_json(bound(cfg['inputs']['closed_contexts']));assert closed['passed']
    module=importlib.import_module(cfg['region_worker_module'])
    assert file_identity(module.__file__)=={k:cfg['region_worker'][k] for k in ('bytes','sha256')}
    first={};second={};rows=[];total_bytes=0
    if cfg['stage'] in ('2','verify'):
        first={r['initial_region']:r for r in load_json(bound(cfg['inputs']['primary_batch']))['regions']}
    if cfg['stage']=='verify':
        second={r['initial_region']:r for r in load_json(bound(cfg['inputs']['secondary_batch']))['regions']}
    for item in closed['regions']:
        ident=item['initial_region'];child=load_json(bound(item['context_profile']))
        child['initial_region']=ident;child['noises']=item['noises']
        child['inputs']['context_attempt']=item['local_context_proof']
        for k in ('closed_contexts','driver','inherited_args','region_bindings','global_groups','held_passes','provenance_dependencies'):
            child['inputs'][k]=cfg['inputs'][k]
        if item['water_completion'] is not None:
            child['inputs']['donors']=item['water_completion'];child['inputs']['donors_verified']=item['water_verification']
        child['worker_module']=cfg['region_worker_module'];child['worker_source']=cfg['region_worker'];child['execution']=cfg['execution']
        if cfg['stage'] in ('2','verify'):
            child['inputs']['primary']=first[ident]['control'];child['inputs']['primary_receipt']=cfg['inputs']['primary_receipt']
        if cfg['stage']=='verify':
            child['inputs']['secondary']=second[ident]['control'];child['inputs']['secondary_receipt']=cfg['inputs']['secondary_receipt']
        else:child['part']=int(cfg['stage'])
        directory=report.parent/('region_%03d'%ident);directory.mkdir(exist_ok=False)
        cp=directory/'profile.json';rp=directory/'worker.json';write_new_json(cp,child)
        module.worker(rp,cp)
        result=load_json(rp);doc=load_json(bound(result['control']))
        row=dict(initial_region=ident,profile=ref(cp),result=ref(rp),control=result['control'],passed=doc['passed'],
            checks=len(doc['checks']),failed_checks=[k for k,v in doc['checks'].items() if not v],native_bbox=doc['native_bbox'])
        if cfg['stage']=='verify':
            row.update(payloads=doc['payloads'],owned_cells=doc['owned_cells'],native_shape=doc['native_shape'],
                inherited_tile_steps=doc['inherited_tile_steps'],inherited_upland_scale=doc['inherited_upland_scale'],
                upland_share=doc['upland_share'],movable_floor_cells=doc['movable_floor_cells'])
        else:
            row['payload']=doc['payload'];total_bytes+=doc['compressed_bytes']
            assert total_bytes<220*1048576,total_bytes
        rows.append(row)
        print('Prepared region %03d stage %s passed=%s'%(ident,cfg['stage'],doc['passed']),flush=True)
        if not doc['passed']:break
    checks=dict(all63_regions_complete=len(rows)==len(closed['regions'])==63,
        all_regional_checks_passed=all(r['passed'] for r in rows))
    key='VERIFIED' if cfg['stage']=='verify' else 'PART_'+cfg['stage']
    dest=report.parent/('CARRAND_REMAINING_PREPARATION_'+key+'_v2.json')
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,
        output_array_bytes=total_bytes,regional_checks=sum(r['checks'] for r in rows),
        full_driver_prepared=all(checks.values()) and cfg['stage']=='verify',terrain_grown=False,whole_fits_complete=False,
        scope='Original native preparation on63 separate certified contexts. The secondary job replays all six primary operands exactly; fresh-process verification checks every saved field, physical control, original cast, neutral saddle field and noise predicate. Actual working-grid resampling and erosion remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
