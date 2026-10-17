"""Run each additional region in a serial bounded batch, retaining both halves."""
import copy
import importlib
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound

def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p))
def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    closed=load_json(bound(cfg['inputs']['closed_contexts']));assert closed['passed'] and closed['preparation_inputs_complete']
    module=importlib.import_module(cfg['region_worker_module'])
    assert file_identity(module.__file__)=={k:cfg['region_worker'][k] for k in ('bytes','sha256')}
    first={};second={};rows=[];total=0
    if cfg['stage'] in ('2','verify'):first={r['initial_region']:r for r in load_json(bound(cfg['inputs']['primary_batch']))['regions']}
    if cfg['stage']=='verify':second={r['initial_region']:r for r in load_json(bound(cfg['inputs']['secondary_batch']))['regions']}
    for row in closed['regions']:
        label=row['initial_region'];directory=report.parent/('region_%03d'%label);directory.mkdir(exist_ok=False)
        if cfg['stage']=='1':
            pp=directory/'plan.json'
            write_new_json(pp,dict(initial_region=label,native_bbox=row['core_bbox'],context_bbox=row['native_bbox'],
                owned_cells=row['owned_cells'],context=row['context'],closed_inputs=cfg['inputs']['closed_contexts']))
            plan=ref(pp)
        else:plan=load_json(bound(first[label]['profile']))['inputs']['plan']
        child=copy.deepcopy(cfg);child['initial_region']=label;child['noises']=row['noises']
        child['inputs'].update(plan=plan,regional_source=row['context'])
        child['worker_module']=cfg['region_worker_module'];child['worker_source']=cfg['region_worker']
        if cfg['stage'] in ('2','verify'):
            child['inputs'].update(primary=first[label]['control'],primary_receipt=cfg['inputs']['primary_receipt'])
        if cfg['stage']=='verify':child['inputs'].update(secondary=second[label]['control'],secondary_receipt=cfg['inputs']['secondary_receipt'])
        else:child['part']=int(cfg['stage'])
        cp=directory/'profile.json';rp=directory/'worker.json';write_new_json(cp,child)
        module.worker(rp,cp)
        result=load_json(rp);doc=load_json(bound(result['control']))
        item=dict(initial_region=label,profile=ref(cp),result=ref(rp),control=result['control'],passed=doc['passed'],
            checks=len(doc['checks']),failed_checks=[k for k,v in doc['checks'].items() if not v],native_bbox=doc['native_bbox'])
        if cfg['stage']=='verify':
            item.update(payloads=doc['payloads'],owned_cells=doc['owned_cells'],native_shape=doc['native_shape'],
                inherited_tile_steps=doc['inherited_tile_steps'],inherited_upland_scale=doc['inherited_upland_scale'],
                upland_share=doc['upland_share'],movable_floor_cells=doc['movable_floor_cells'])
        else:
            item['payload']=doc['payload'];total+=doc['compressed_bytes'];assert total<220*1048576,total
        rows.append(item)
        print('Additional region %03d stage %s passed=%s'%(label,cfg['stage'],doc['passed']),flush=True)
        if not doc['passed']:break
    checks=dict(all52_regions_complete=len(rows)==len(closed['regions'])==52,all_regional_checks_passed=all(r['passed'] for r in rows))
    if cfg['stage']=='verify':checks['all_original_owned_cells_retained']=sum(r['owned_cells'] for r in rows)==1377734
    key='VERIFIED' if cfg['stage']=='verify' else 'PART_'+cfg['stage'];dest=report.parent/('CARRAND_GROWTH_PREPARATION_'+key+'_v1.json')
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,output_array_bytes=total,
        regional_checks=sum(r['checks'] for r in rows),full_driver_prepared=all(checks.values()) and cfg['stage']=='verify',
        terrain_grown=False,whole_fits_complete=False,
        scope='Original native preparation over52 separately registered regions with full-sheet operands and actual saved saddle fields. Both halves and independent verification required; working-grid conversion and erosion remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
