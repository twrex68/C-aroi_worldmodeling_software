"""Serial full working-grid computations for the59 distinct prepared regions."""
import importlib
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for value in cfg['inputs'].values():bound(value)
    geometry=load_json(bound(cfg['inputs']['geometry_batch']))
    assert geometry['passed'] and geometry['branches']=={'rows_up':59}
    module=importlib.import_module(cfg['region_worker_module'])
    assert file_identity(module.__file__)=={k:cfg['region_worker'][k] for k in ('bytes','sha256')}
    start={};rounding={};params={}
    if cfg['stage']!='start':
        doc=load_json(bound(cfg['inputs']['fine_start_batch']));assert doc['passed']
        start={r['initial_region']:r for r in doc['regions']}
    if cfg['stage']=='verify':
        doc=load_json(bound(cfg['inputs']['return_rounding_batch']));assert doc['passed']
        rounding={r['initial_region']:r for r in doc['regions']}
        for pair in cfg['parameters']:
            receipt=load_json(bound(pair['receipt']));doc=load_json(bound(pair['control']))
            assert receipt['passed'] and receipt['result']['control']==pair['control'] and doc['passed']
            assert receipt['accounting']['active_processes']==0 and not receipt['changed']
            assert doc['stage'] not in params
            params[doc['stage']]=(pair,{r['initial_region']:r for r in doc['regions']})
        assert set(params)=={'k','d','u','acc'}
    rows=[];output_bytes=0
    # Check the actual floor-bearing region first; no recipe depends on order.
    for item in sorted(geometry['regions'],key=lambda r:(not bool(r['movable_floor_cells']),r['initial_region'])):
        ident=item['initial_region'];child=load_json(bound(item['profile']))
        assert child['inputs']['preparation']==item['preparation']
        child['inputs']['geometry']=item['control']
        for key in ('driver','provenance_dependencies','dry_outlet_proof'):
            child['inputs'][key]=cfg['inputs'][key]
        child['worker_module']=cfg['region_worker_module'];child['worker_source']=cfg['region_worker'];child['execution']=cfg['execution']
        if cfg['stage']!='start':
            child['inputs']['fine_start']=start[ident]['control'];child['inputs']['fine_start_batch']=cfg['inputs']['fine_start_batch']
        if cfg['stage'] in ('k','d','u','acc'):child['field']=dict(k='K',d='D',u='U',acc='acc')[cfg['stage']]
        if cfg['stage']=='verify':
            child['inputs']['return_rounding']=rounding[ident]['control'];child['parameters']=[]
            for field in ('k','d','u','acc'):
                pair,entries=params[field]
                child['parameters'].append(dict(receipt=pair['receipt'],batch_control=pair['control'],control=entries[ident]['control']))
        directory=report.parent/('region_%03d'%ident);directory.mkdir(exist_ok=False)
        cp=directory/'profile.json';rp=directory/'worker.json';write_new_json(cp,child)
        module.worker(rp,cp);result=load_json(rp);doc=load_json(bound(result['control']))
        row=dict(initial_region=ident,profile=ref(cp),result=ref(rp),control=result['control'],passed=doc['passed'],
            checks=len(doc['checks']),failed_checks=[k for k,v in doc['checks'].items() if not v],
            preparation=item['preparation'],geometry=item['control'],native_shape=item['native_shape'],model_shape=item['model_shape'],model_cells=item['model_cells'],
            inherited_tile_steps=item['inherited_tile_steps'])
        if 'payload' in doc and doc['payload']:
            row['payload']=doc['payload'];output_bytes+=doc['payload']['bytes']
        for key in ('model_owned_cells','native_floor_cells','model_floor_cells','minimum_actual_native_margin_m',
                    'limiting_native_float32_floor_margin_min_m','return_floor_margin_min_m','initial_native_floor_margin_min_m'):
            if key in doc:row[key]=doc[key]
        rows.append(row)
        assert output_bytes<220*1048576,output_bytes
        print('Fine region %03d stage %s passed=%s'%(ident,cfg['stage'],doc['passed']),flush=True)
        if not doc['passed']:break
    checks=dict(all59_regions_complete=len(rows)==59,all_regional_checks_passed=all(r['passed'] for r in rows),
                original_working_cells_complete=sum(r['model_cells'] for r in rows)==geometry['model_cells'])
    dest=report.parent/('CARRAND_TEXTURE_FINE_'+cfg['stage'].upper()+'_v1.json')
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],stage=cfg['stage'],regions=rows,
        output_array_bytes=output_bytes,regional_checks=sum(r['checks'] for r in rows),
        model_cells=sum(r['model_cells'] for r in rows),native_floor_cells=sum(r.get('native_floor_cells',0) for r in rows),
        model_floor_cells=sum(r.get('model_floor_cells',0) for r in rows),
        full_resampling_verified=all(checks.values()) and cfg['stage']=='verify',terrain_grown=False,whole_fits_complete=False,
        scope='Separate original rows-up working arrays and parameter/return checks for all59 regions; all original per-region constraint counts retained. Verification replays actual driver AST statements and binds each region to the true batch receipts. No erosion or whole fit is claimed.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
