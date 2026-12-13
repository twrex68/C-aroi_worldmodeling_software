"""Add only explicitly selected, independently verified ground to the LP census."""
import csv
import hashlib
import os
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from world_model.evidence.ma33.catalog import scan,write_csv
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent
EV=HERE.parent
PREVIOUS='restart/whole-LP/catalog-c83b7fb8984c/BUILD.json'

def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    policy=load_json(POLICY);store=Path(policy['destination'])
    reg=declared.record()['registry_sha256'];spec=load_json(HERE/'SELECTION.json')
    sources={key:dict(file=value,**file_identity(EV/value)) for key,value in spec['sources'].items()}
    evidence={key:load_json(EV/value) for key,value in spec['sources'].items()}
    for value in spec['sources'].values():
        path=EV/value
        owner=load_json(path.parents[2]/(path.parents[1].name+'_owner.result.json'))
        assert owner['state']=='WORKER_EXITED' and owner['exit_code']==0 and owner['accounting']['active_processes']==0
    prior=load_json(store/PREVIOUS)
    assert prior['current_registry_sha256']==reg
    def table(name):
        with (store/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
    rows=table(prior['land_coverage_table']);districts=table(prior['district_coverage_by_block_owner'])
    by={row['block']:row for row in rows}
    releases,products,summaries=scan(store)
    assert all(releases[k]==v for k,v in prior['releases'].items())
    additions=Counter();areas=Counter();features={}
    for item in spec['land']:
        checked=evidence[item['readback']];installed=evidence[item['installation']]
        assert checked['status']==installed['status']=='PASS' and checked['registry']==reg
        assert checked['dry_samples']==installed['dry_samples']
        assert abs(checked['dry_area_km2']-installed['dry_area_km2'])<1.e-8
        manifest=load_json(store/installed['release']['manifest'])
        assert file_identity(store/installed['release']['manifest'])['sha256']==installed['release']['sha256']
        for name,identity in manifest['files'].items():assert file_identity(store/name)==identity
        assert installed['terrain'] in products
        assert checked['physical_blocks']==installed['physical_blocks']
        for block,part in checked['physical_blocks'].items():
            assert int(by[block]['distinct_50m_dry_samples'])==0 and additions[block]==0,block
            additions[block]+=part['samples'];areas[block]+=part['area_km2']
        assert sum(p['samples'] for p in checked['physical_blocks'].values())==checked['dry_samples']
        features[item['feature']]=dict(terrain=installed['terrain'],release=installed['release'],
            readback=spec['sources'][item['readback']],dry_samples=checked['dry_samples'],
            dry_area_km2=checked['dry_area_km2'],physical_blocks=checked['physical_blocks'],
            appearance=item['appearance'],author_visual_acceptance=False)
    for row in rows:
        block=row['block']
        row['distinct_50m_dry_samples']=int(row['distinct_50m_dry_samples'])+additions[block]
        row['retained_dry_area_km2']=float(row['retained_dry_area_km2'])+areas[block]
        row['retained_50m_tiles_or_parts']=int(row['retained_50m_tiles_or_parts'])+int(additions[block]>0)
    coverage=dict(prior['fine_land_coverage'])
    coverage.update(verified_50m_dry_samples=sum(r['distinct_50m_dry_samples'] for r in rows),
        fine_dry_area_km2=sum(r['retained_dry_area_km2'] for r in rows),
        blocks_with_constructed_dry_samples=sum(r['distinct_50m_dry_samples']>0 for r in rows))
    coverage['dry_area_coverage_percent']=100*coverage['fine_dry_area_km2']/coverage['native_dry_area_km2']
    for row in districts:
        selected=[r for r in rows if r['block_district']==row['block_owner']]
        row.update(verified_distinct_dry_samples=sum(r['distinct_50m_dry_samples'] for r in selected),
            verified_dry_km2=sum(r['retained_dry_area_km2'] for r in selected))
    assert sum(r['verified_distinct_dry_samples'] for r in districts)==coverage['verified_50m_dry_samples']
    if 'fjord_map' in evidence:
        assert evidence['fjord_map']['status']=='PASS'
        features['current_northern_fjord_map']=dict(evidence['fjord_map'],readback=spec['sources']['fjord_map'])
    key=hashlib.sha256(str([file_identity(store/PREVIOUS),sources,file_identity(Path(__file__))]).encode()).hexdigest()[:12]
    prefix=f'restart/whole-LP/catalog-{key}/'
    doc=dict(prior,whole_lp_complete=False,previous_catalog=PREVIOUS,current_registry_sha256=reg,
        releases=releases,build_summaries=summaries,verified_product_file_count=len(products),
        retained_input_bytes=sum(v[0]['bytes'] for v in products.values()),products=prefix+'products.csv',
        land_coverage_table=prefix+'land-coverage.csv',district_coverage_by_block_owner=prefix+'district-coverage.csv',
        fine_land_coverage=coverage,production_readbacks=dict(prior['production_readbacks'],**features),
        regional_sources=sources,
        excluded_shape_candidates=spec['excluded_shape_candidates'],
        visual_scope='Coverage measures physically built and independently checked ground. F3 remains the approved detail reference. Appearance qualifications remain explicit in each selection; numerical coverage does not grant author acceptance.',
        remaining='Remaining districts, natural mountain and plain joins, wider watersheds, fjord branches, full lake beds, seasonal cargo hydraulics and unbuilt marine terrain.')
    with TemporaryDirectory(dir=args.work) as folder:
        temp=Path(folder)
        write_csv(temp/'land-coverage.csv',rows,rows[0].keys())
        write_csv(temp/'district-coverage.csv',districts,districts[0].keys())
        prows=[dict(relative_file=name,product_group=name.split('/')[0],bytes=identity['bytes'],
                    sha256=identity['sha256'],release=batch) for name,(identity,batch) in sorted(products.items())]
        write_csv(temp/'products.csv',prows,prows[0].keys())
        write(temp/'BUILD.json',doc)
        files={prefix+p.name:(p,file_identity(p)) for p in temp.iterdir()}
        receipt=publish(store,'build-catalog-'+key,files,dict(build_index=prefix+'BUILD.json',registry=reg),policy,temp)
    write(args.out/'CATALOG.json',dict(status='PASS',index=prefix+'BUILD.json',release=receipt,coverage=coverage,
        previous=PREVIOUS,added_dry_samples=sum(additions.values()),added_dry_area_km2=sum(areas.values()),
        per_block_samples=additions,per_block_area_km2=areas,sources=sources))
if __name__=='__main__':dispatch(main)
