"""Extend the sealed LP land catalogue with independently checked native terrain."""
import csv
import hashlib
import os
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from world_model.evidence.ma33.catalog import scan, write_csv
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
PREV='restart/whole-LP/catalog-3708e46a2a50/BUILD.json'


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination'])
    reg=declared.record()['registry_sha256']
    spec=load_json(HERE/'SELECTION.json')
    evidence={k:dict(file=v,**file_identity(EV/v)) for k,v in spec.items()}
    data={k:load_json(EV/v) for k,v in spec.items()}
    prior=load_json(store/PREV)
    pm=load_json(store/'releases/build-catalog-3708e46a2a50.json')
    for name,ident in pm['files'].items():
        assert file_identity(store/name)==ident
    releases,products,summaries=scan(store)
    assert all(releases[k]==v for k,v in prior['releases'].items())
    def table(name):
        with (store/name).open(encoding='utf-8',newline='') as f:
            return list(csv.DictReader(f))
    rows=table(prior['land_coverage_table'])
    districts=table(prior['district_coverage_by_block_owner'])
    by={r['block']:r for r in rows}
    additions=Counter();areas=Counter();features={}
    feeder=data['feeders'];union=data['feeder_union']
    assert feeder['status']==union['status']=='PASS'
    assert feeder['release']==union['production_release']
    assert feeder['source'] in products and union['zero_overlapping_rectangles']==0
    assert union['all_other_terrain_rasters_checked']>4000
    assert sum(s['dry'] for s in feeder['edges'].values())==union['unique_dry_samples']
    for block,parts in union['blocks'].items():
        assert int(by[block]['distinct_50m_dry_samples'])==0,block
        additions[block]+=parts['dry']['samples'];areas[block]+=parts['dry']['area_km2']
    features['southern_great_lake_feeders']=dict(terrain=feeder['source'],release=feeder['release'],
        physical_blocks=union['blocks'],dry_samples=union['unique_dry_samples'],dry_area_km2=union['unique_dry_area_km2'],
        readback=spec['feeders'],appearance='Continuous authored channels and drained banks. Mountain headwaters, whole lake bed and surrounding catchments require further F3 refinement.')
    east=data['eastern'];installed=data['eastern_install']
    assert east['status']=='PASS' and east['native']['original_coast_fixed']==21901
    assert east['native']['dry']==14271 and east['native']['parcel_wet']==7
    assert installed['terrain'] in products and installed['index'] in products
    additions['24/74']+=east['native']['dry']
    areas['24/74']+=east['native']['distinct_km2']['dry']
    old_east=prior['production_readbacks']['eastern_plain_coastal_joins']
    assert old_east['installed']==197 and old_east['reserved_river_site']=='b24_74_00'
    features['eastern_plain_coastal_joins']=dict(old_east,installed=198,reserved_river=None,reserved_river_site=None,
        river_completed='24/74',river_terrain=installed['terrain'],river_independent_readback=spec['eastern'],
        dry_samples=int(old_east['dry_samples'])+east['native']['dry'],
        dry_area_km2=float(old_east['dry_area_km2'])+east['native']['distinct_km2']['dry'])
    if 'hills' in data:
        hills=data['hills']
        assert hills['status']=='PASS' and hills['registry']==reg
        assert hills['terrain'] in products and hills['all_dry_have_strict_steepest_descent_to_fjord']==hills['dry_samples']
        for block,part in hills['physical_blocks'].items():
            assert int(by[block]['distinct_50m_dry_samples'])==0 and additions[block]==0,block
            additions[block]+=part['samples'];areas[block]+=part['area_km2']
        features['hill_country_22_53']=dict(hills,readback=spec['hills'],
            accounting='Only dry cells are added. The 350 inherited fjord water cells retain their previous separate marine accounting.')
    for row in rows:
        b=row['block']
        row['distinct_50m_dry_samples']=int(row['distinct_50m_dry_samples'])+additions[b]
        row['retained_dry_area_km2']=float(row['retained_dry_area_km2'])+areas[b]
        row['retained_50m_tiles_or_parts']=int(row['retained_50m_tiles_or_parts'])+int(additions[b]>0)
    coverage=dict(prior['fine_land_coverage'])
    coverage.update(verified_50m_dry_samples=sum(r['distinct_50m_dry_samples'] for r in rows),
        fine_dry_area_km2=sum(r['retained_dry_area_km2'] for r in rows),
        blocks_with_constructed_dry_samples=sum(r['distinct_50m_dry_samples']>0 for r in rows))
    coverage['dry_area_coverage_percent']=100.*coverage['fine_dry_area_km2']/coverage['native_dry_area_km2']
    assert coverage['verified_50m_dry_samples']==prior['fine_land_coverage']['verified_50m_dry_samples']+sum(additions.values())
    for district in districts:
        group=[r for r in rows if r['block_district']==district['block_owner']]
        district.update(verified_distinct_dry_samples=sum(r['distinct_50m_dry_samples'] for r in group),
            verified_dry_km2=sum(r['retained_dry_area_km2'] for r in group))
    assert sum(r['verified_distinct_dry_samples'] for r in districts)==coverage['verified_50m_dry_samples']
    tag=hashlib.sha256(str([releases,evidence,file_identity(Path(__file__))]).encode()).hexdigest()[:12]
    prefix=f'restart/whole-LP/catalog-{tag}/'
    doc=dict(prior,schema='lp-build-catalog-v6',whole_lp_complete=False,previous_catalog=PREV,releases=releases,
        build_summaries=summaries,verified_product_file_count=len(products),retained_input_bytes=sum(v[0]['bytes'] for v in products.values()),
        products=prefix+'products.csv',land_coverage_table=prefix+'land-coverage.csv',district_coverage_by_block_owner=prefix+'district-coverage.csv',
        fine_land_coverage=coverage,production_readbacks=dict(prior['production_readbacks'],**features),
        regional_sources=evidence,new_release_names=sorted(set(releases)-set(prior['releases'])),
        visual_scope='F3 remains the author-approved reference. Numerical terrain coverage measures built ground. New headwaters and river approaches retain the visual qualifications in their individual records.',
        remaining='Remaining districts and fjord branches, F3 refinement of issued class surfaces, whole great-lake beds, seasonal cargo hydraulics and unbuilt marine terrain.')
    with TemporaryDirectory(dir=args.work) as temp:
        folder=Path(temp)
        write_csv(folder/'land-coverage.csv',rows,rows[0].keys())
        write_csv(folder/'district-coverage.csv',districts,districts[0].keys())
        prows=[dict(relative_file=p,product_group=p.split('/')[0],bytes=i['bytes'],sha256=i['sha256'],release=k) for p,(i,k) in sorted(products.items())]
        write_csv(folder/'products.csv',prows,prows[0].keys())
        write(folder/'BUILD.json',doc)
        files={prefix+p.name:(p,file_identity(p)) for p in folder.iterdir()}
        result=publish(store,'build-catalog-'+tag,files,dict(build_index=prefix+'BUILD.json',products=prefix+'products.csv',registry=reg),load_json(POLICY),folder)
        for name,(_,ident) in files.items():
            assert file_identity(store/name)==ident
    write(args.out/'CATALOG.json',dict(status='PASS',index=prefix+'BUILD.json',release=result,coverage=coverage,
        added_dry_samples=sum(additions.values()),added_dry_area_km2=sum(areas.values()),per_block_samples=additions,per_block_area_km2=areas,
        previous=PREV,sources=evidence))

if __name__=='__main__':dispatch(main)
