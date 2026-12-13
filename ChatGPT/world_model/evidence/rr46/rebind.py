"""Advance the policy index while preserving every selected land sample and area."""
import hashlib
import os
from pathlib import Path
import tempfile
from world_model.evidence.rc45.catalogue import incremental_scan
from world_model.evidence.ma33.catalog import write_csv
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.obligations.epoch import bridge,LEGACY,validate_installation_epoch
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent
EV=HERE.parent
PREVIOUS='restart/whole-LP/catalog-7e5d204b36b8/BUILD.json'

def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    policy=load_json(POLICY);store=Path(policy['destination'])
    reg=declared.record()['registry_sha256'];restored=bridge()
    assert restored['current_registry_sha256']==reg
    verify=load_json(EV/'rc45/verify_r1/out/VERIFIED.json')
    assert verify['status']=='PASS' and verify['index']==PREVIOUS
    previous=load_json(store/PREVIOUS)
    assert previous['current_registry_sha256']==LEGACY
    old_fj=load_json(EV/'fa34/check_r38/out/CHECK.json')
    first=load_json(HERE/'check_r1/out/CHECK.json');second=load_json(HERE/'check_r2/out/CHECK.json')
    assert first['release']==second['release'] and first['vrt']==second['vrt']
    assert first['full_observations_identity']==second['full_observations_identity']
    assert file_identity(store/old_fj['vrt'])==file_identity(store/second['vrt'])
    old_queue=load_json(store/old_fj['queue']);new_queue=load_json(store/second['queue'])
    assert new_queue['completed']==old_queue['completed']
    assert new_queue['remaining']==old_queue['remaining'] and second['plots']==old_fj['plots']==831
    note=load_json(store/second['full_observations'])
    validate_installation_epoch(note,new_queue,reg)
    active_fjord=second;active_readback='rr46/check_r2/out/CHECK.json'
    continued=EV/'rf47/check_r1/out/CHECK.json'
    if continued.exists():
        continued_owner=load_json(EV/'rf47/check_r1_owner.result.json')
        assert continued_owner['exit_code']==0 and continued_owner['accounting']['active_processes']==0
        latest=load_json(continued);assert latest['status']=='PASS' and latest['registry']==reg and latest['all_tiles_verified']
        latest_rows={tuple(row['tile']):row for row in load_json(store/latest['queue'])['completed']}
        assert all(latest_rows[tuple(row['tile'])]==row for row in new_queue['completed'])
        active_fjord=latest;active_readback='rf47/check_r1/out/CHECK.json'
    map_path=EV/'pm46/arcmap_r2/out/ARCGIS.json';map_record=load_json(map_path)
    map_owner=load_json(EV/'pm46/arcmap_r2_owner.result.json')
    assert map_record['status']=='PASS' and map_owner['exit_code']==0 and map_owner['accounting']['active_processes']==0
    releases,products,summaries,proof=incremental_scan(store,EV/'rc45/catalogue_r2/out/CATALOG.json')
    evidence=dict(previous['regional_sources'])
    for name,file in [('r151_restoration',HERE/'verify_r1/out/VERIFIED.json'),
                      ('current_fjord_checkpoint',HERE/'check_r2/out/CHECK.json'),('production_review_map',map_path)]:
        evidence[name]=dict(file=file.relative_to(EV).as_posix(),**file_identity(file))
    if active_readback.startswith('rf47/'):
        evidence['continued_fjord_checkpoint']=dict(file=active_readback,**file_identity(EV/active_readback))
    key=hashlib.sha256(str([file_identity(store/PREVIOUS),reg,evidence,file_identity(Path(__file__))]).encode()).hexdigest()[:12]
    prefix=f'restart/whole-LP/catalog-{key}/'
    policy_only=active_fjord['plots']==old_fj['plots']
    doc=dict(previous,previous_catalog=PREVIOUS,current_registry_sha256=reg,
        selected_land_origin_registry_sha256=LEGACY,policy_only_update=policy_only,
        registry_restoration_changed_existing_terrain=False,
        source_rule_restoration=dict(file='rr46/EPOCH_BRIDGE.json',**file_identity(HERE/'EPOCH_BRIDGE.json')),
        releases=releases,build_summaries=summaries,verified_product_file_count=len(products),
        retained_input_bytes=sum(p[0]['bytes'] for p in products.values()),products=prefix+'products.csv',
        regional_sources=evidence,product_verification=proof,
        production_readbacks=dict(previous['production_readbacks'],
            current_northern_fjord_checkpoint=dict(active_fjord,readback=active_readback),
            production_review_map=dict(map_record,readback='pm46/arcmap_r2/out/ARCGIS.json')))
    assert doc['fine_land_coverage']==previous['fine_land_coverage']
    assert doc['land_coverage_table']==previous['land_coverage_table']
    assert doc['district_coverage_by_block_owner']==previous['district_coverage_by_block_owner']
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        temp=Path(folder)
        rows=[dict(relative_file=name,product_group=name.split('/')[0],bytes=identity['bytes'],
                   sha256=identity['sha256'],release=batch) for name,(identity,batch) in sorted(products.items())]
        write_csv(temp/'products.csv',rows,rows[0].keys());write(temp/'BUILD.json',doc)
        files={prefix+p.name:(p,file_identity(p)) for p in temp.iterdir()}
        receipt=publish(store,'build-catalog-'+key,files,
            dict(build_index=prefix+'BUILD.json',registry=reg,policy_only_update=policy_only),policy,temp)
        for name,(_,identity) in files.items():assert file_identity(store/name)==identity
    check=load_json(store/(prefix+'BUILD.json'))
    assert check['fine_land_coverage']==previous['fine_land_coverage'] and check['current_registry_sha256']==reg
    write(args.out/'CATALOG.json',dict(status='PASS',index=prefix+'BUILD.json',release=receipt,previous=PREVIOUS,
        current_registry_sha256=reg,selected_land_origin_registry_sha256=LEGACY,
        unchanged_land_coverage=previous['fine_land_coverage'],land_table_unchanged=True,district_table_unchanged=True,
        identical_fjord_numeric_vrt=file_identity(store/second['vrt']),idempotent_fjord_manifest=second['release'],
        latest_checked_fjord_squares=active_fjord['plots'],latest_fjord_readback=active_readback,
        product_count=len(products),product_verification=proof,
        production_map=map_record.get('map',map_record.get('mapx')),author_acceptance=False))
if __name__=='__main__':dispatch(main)
