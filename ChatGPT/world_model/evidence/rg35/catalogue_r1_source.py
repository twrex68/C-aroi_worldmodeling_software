"""Extend a sealed LP checkpoint with independently measured, non-overlapping 50 m terrain."""
import csv
import hashlib
import json
import os
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from world_model.evidence.ma33.catalog import scan, write_csv
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
PREV='restart/whole-LP/catalog-9db11b41cf5f/BUILD.json'

def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    registry=declared.record()['registry_sha256']
    policy=load_json(POLICY);store=Path(policy['destination'])
    spec=load_json(HERE/'SELECTION.json')
    evidence={k:dict(file=p,**file_identity(EV/p)) for k,p in spec.items()}
    data={k:load_json(EV/p) for k,p in spec.items()}
    old=load_json(store/PREV)
    base_manifest=load_json(store/'releases/build-catalog-9db11b41cf5f.json')
    for name,expected in base_manifest['files'].items():assert file_identity(store/name)==expected
    releases,products,summaries=scan(store)
    assert all(releases[name]==rec for name,rec in old['releases'].items())
    def table(path):
        with (store/path).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
    rows=table(old['land_coverage_table']);by={r['block']:r for r in rows}
    assert len(rows)==len(by)==3849
    district_rows=table(old['district_coverage_by_block_owner'])
    assert len(district_rows)==106
    totals=Counter();areas=Counter();pieces=Counter()
    blocks_by_kind={};features={}
    def add(kind,block,cells,area,pieces_to_add=1):
        if not cells:return
        assert block in by and int(cells)==cells and cells>0 and area>0
        totals[block]+=int(cells);areas[block]+=area;pieces[block]+=pieces_to_add
        blocks_by_kind.setdefault(kind,set()).add(block)
    eo=data['ownership']
    assert eo['status']=='PASS' and eo['registry']==registry and len(eo['sites'])==197
    for row in eo['sites'].values():
        assert all(p in products for p in row['terrain'])
        add('east',row['block'],row['dry_samples'],row['dry_area_km2'],len(row['terrain']))
    for block,x in eo['northern_arm'].items():add('north_arm',block,x['samples'],x['area_km2'])
    assert eo['northern_terrain'] in products
    features['eastern_plain_coastal_joins']=dict(installed=197,census=198,reserved_river='24/74',dry_samples=sum(eo['dry_samples_by_block'].values()),
        dry_area_km2=sum(eo['dry_area_by_block'].values()),five_join_readback=spec['east_final'],ownership=spec['ownership'],maximum_five_join_step_m=data['east_final']['maximum_face_step_m'])
    east=old['production_readbacks']['eastern_plain_coastal_joins'].copy()
    completed=data['east_final']['complete']
    assert {r['site'] for r in completed.values()}==set(east['partial_coastal_parcels']) and not data['east_final']['held']
    east.update(features['eastern_plain_coastal_joins'],corrected=east['corrected']+len(completed),partial_coastal_parcels=[],
        dry_samples_by_block=eo['dry_samples_by_block'],dry_area_km2_by_block=eo['dry_area_by_block'],
        accounting='Verified eastern land is included once in the district dry-area table.')
    features['eastern_plain_coastal_joins']=east
    north=old['production_readbacks']['north_divergent_arm'].copy()
    assert north['release']==eo['north_release'] and north['vrt']==eo['northern_terrain']
    north.update(physical_blocks=eo['northern_arm'],coverage='Verified dry banks are included once in the district dry-area table. Wet river, lake and sea are measured separately.')
    features['north_divergent_arm']=north
    for kind in ('rift','hills'):
        if kind not in data:continue
        d=data[kind];geo=data[kind+'_overlap']
        assert d['status']==geo['status']=='PASS' and d['registry']==registry and d['vrt'] in products and Path(d['manifest']).stem in releases
        assert geo['minimum_geographic_rectangle_separation_native']>0 and geo['eastern_parcels']==197
        assert geo['new_samples']==d['distinct_new_dry_samples']
        assert sum(d['contributing_dry_by_block'].values())==d['distinct_new_dry_samples']
        for b,n in d['contributing_dry_by_block'].items():add(kind,b,n,d['contributing_area_km2_by_block'][b])
        features[kind]=dict(release=d['manifest'],raster=d['vrt'],samples=d['distinct_new_dry_samples'],km2=d['distinct_new_dry_km2'],readback=spec[kind])
    if 'canyon' in data:
        d=data['canyon']
        assert d['status']=='PASS' and d['registry']==registry and d['terrain'] in products and d['shaded_relief'] in products
        assert d['continuous_4_connected_water_and_deep_cargo_lane'] and d['minimum_raster_lane_depth_m']>=6
        ownership=data['canyon_overlap']
        assert ownership['status']=='PASS' and ownership['production_release']==d['release'] and ownership['blocks']==d['blocks']
        assert ownership['all_other_terrain_rasters_checked']>0 and ownership['zero_overlapping_rectangles']==0
        for b,x in d['blocks'].items():add('canyon',b,x['dry'],x['dry_km2'])
        features['saral_carrand_canyon']=dict(release=d['release'],terrain=d['terrain'],shaded=d['shaded_relief'],blocks=d['blocks'],
            cargo_passing_lane_m=d['checked_passing_lane_width_m'],minimum_lane_depth_m=d['minimum_raster_lane_depth_m'],record=spec['canyon'])
    if 'southern_river' in data:
        river=data['southern_river'];union=data['southern_overlap']
        assert river['status']==union['status']=='PASS' and river['release']==union['production_release'] and river['vrt'] in products
        assert river['all_dry_drain_to_measured_wet']==union['unique_dry_samples']==river['areas']['dry']['samples']
        assert river['fine_channel_to_its_sea']==river['areas']['open_river']['samples']
        assert union['all_other_terrain_rasters_checked']>0 and union['zero_overlapping_rectangles']==0
        for block,part in river['physical_blocks'].items():
            q=part['dry'];add('southern_river',block,q['samples'],q['area_km2'])
        features['southern_authored_river']=dict(release=river['release'],terrain=river['vrt'],areas=river['areas'],
            sections=river['measured_route_length_km'],lake_to_channel_shared_faces=river['lake_to_channel_shared_faces'],readback=spec['southern_river'])
    island_sources=[k for k in ('islands','continuation_islands','plateau_block_repairs','weathered_islands') if k in data]
    groups=[data[k] for k in island_sources]
    assert all(g['status']=='PASS' and g['registry']==registry for g in groups)
    site_index={}
    for g in groups:
        for r in g['selected']:
            if r['island'] in site_index:
                old_site=site_index[r['island']]
                assert r.get('old_manifest')==old_site['manifest']
                assert r['by_block']==old_site['by_block'] and r['area_by_block']==old_site['area_by_block']
            site_index[r['island']]=r
    site_rows=list(site_index.values())
    for index,r in enumerate(site_rows):
        y,x,yy,xx=r['native_box']
        for other in site_rows[:index]:
            a,b,c,d=other['native_box']
            assert max(y,a)>=min(yy,c) or max(x,b)>=min(xx,d)
    for row in site_rows:
        assert row['status']=='PHYSICAL_PASS' and row['terrain'] in products and row['shade'] in products and row['drainage'] in products
        for b,n in row['by_block'].items():add('islands',b,n,row['area_by_block'][b])
    features['plateau_islands']=dict(variants=[g['variant'] for g in groups],selected=[dict(island=s['island'],terrain=s['terrain'],shade=s['shade'],km2=s['km2']) for s in site_rows],
        indexes=[g['index'] for g in groups],records=[spec[k] for k in island_sources])
    for kind,blocks in blocks_by_kind.items():
        if kind!='east':assert not any(int(by[b]['distinct_50m_dry_samples']) for b in blocks),(kind,blocks)
        for other,covered in blocks_by_kind.items():
            if other>=kind or not (covered&blocks):continue
            if {other,kind}=={'hills','north_arm'}:
                test=data['hills_overlap']['northern_divergent_arm']
                assert set(test['physical_blocks_in_common'])==covered&blocks
                assert test['checked_north_arm_gis_dry_samples']==sum(v['samples'] for v in eo['northern_arm'].values())
                assert test['exact_minimum_dry_footprint_gap_native']>0
            else:raise ValueError(f'Physical overlap check needed for {other} and {kind} in {covered&blocks}')
    fj=data['fjord'];prior=old['production_readbacks']['fjords']
    assert fj['status']=='PASS' and fj['registry']==registry and fj['all_tiles_verified'] and fj['vrt'] in products
    def sealed(report):
        m=load_json(store/report['release']);f=store/report['queue'];assert file_identity(f)==m['files'][report['queue']]
        return {tuple(s['tile']):s['identity'] for s in load_json(f)['completed']}
    prior_tiles=sealed(prior);cur=sealed(fj)
    assert all(cur.get(k)==v for k,v in prior_tiles.items()) and len(cur)==fj['plots']
    obs=store/fj['full_observations'];assert file_identity(obs)==fj['full_observations_identity']
    sites=load_json(obs)['sites']
    assert {tuple(s['tile']) for s in sites}==set(cur)
    assert all(s['d110_missing']==0 and s['d110_source']=='8e5e2e3a5721a8027445e8001c1f74bd37f4af9b7bf14a46a55d5e0e7da91736' for s in sites)
    features['fjords']={k:v for k,v in fj.items() if k not in ('sites','holds')}
    regional_vrt=fj['vrt'];regional_release=fj['release']
    if 'fjord_contacts' in data:
        contact=data['fjord_contacts'];readback=contact['geographic_readback']
        assert contact['registry']==registry and contact['underlying_regional']==fj['vrt']==readback['base_vrt']
        assert readback['base_ordinary_squares']==fj['plots'] and readback['approved_native_reference_cells']==228800
        assert contact['polar_vrt'] in products and contact['installation'] in products and Path(contact['release']).stem in releases
        regional_vrt=contact['polar_vrt'];regional_release=contact['release']
        features['fjord_contact_repairs']=contact
    named=data['fjord_named'];gis=data['fjord_named_arcgis']
    assert named['original_vrt']==regional_vrt and named['numerical_release']==regional_release
    assert named['registry']==registry and named['installation'] in products
    assert named['polar_vrt']==gis['source'] and gis['identity']==products[gis['source']][0]
    assert gis['bands']==2 and gis['pitch']==[50.,50.] and gis['linear_unit']=='Meter'
    regional_vrt=named['polar_vrt'];regional_release=named['release']
    features['arcgis_fjord_mosaic']=dict(source=regional_vrt,installation=named['installation'],readback=spec['fjord_named_arcgis'])
    features['arcgis_eastern_view']=data['eastern_arcgis']
    shore=data['island_area']
    assert shore['status']=='PASS' and shore['registry']==registry and shore['island_count']==len(site_rows)==32
    assert shore['native_subdivided_dry_samples']==sum(r['samples'] for r in site_rows)
    features['island_shoreline_area']=dict(evidence=spec['island_area'],individual_blocks=shore['subcell_shore_blocks_exceeding_coarse_land'],
        signed_total_change_km2=shore['fine_dry_km2']-shore['coarse_dry_km2'])
    counts=dict(old['fine_land_coverage'])
    for b,r in by.items():
        r['distinct_50m_dry_samples']=int(r['distinct_50m_dry_samples'])+totals[b]
        r['retained_dry_area_km2']=float(r['retained_dry_area_km2'])+areas[b]
        r['retained_50m_tiles_or_parts']=int(r['retained_50m_tiles_or_parts'])+pieces[b]
        measured_shore_offset=max(0.,shore['block_offsets_km2'].get(b,0.))
        assert r['retained_dry_area_km2']<=float(r['native_dry_area_km2'])*1.01+measured_shore_offset+.00001,(b,r,measured_shore_offset)
    counts.update(verified_50m_dry_samples=sum(r['distinct_50m_dry_samples'] for r in rows),
        fine_dry_area_km2=sum(r['retained_dry_area_km2'] for r in rows),
        blocks_with_constructed_dry_samples=sum(r['distinct_50m_dry_samples']>0 for r in rows))
    counts['dry_area_coverage_percent']=counts['fine_dry_area_km2']*100/counts['native_dry_area_km2']
    assert counts['verified_50m_dry_samples']==old['fine_land_coverage']['verified_50m_dry_samples']+sum(totals.values())
    for d in district_rows:
        group=[r for r in rows if r['block_district']==d['block_owner']]
        d.update(verified_distinct_dry_samples=sum(r['distinct_50m_dry_samples'] for r in group),verified_dry_km2=sum(r['retained_dry_area_km2'] for r in group))
    assert sum(d['verified_distinct_dry_samples'] for d in district_rows)==counts['verified_50m_dry_samples']
    tag=hashlib.sha256(json.dumps([releases,evidence,file_identity(Path(__file__))],sort_keys=True).encode()).hexdigest()[:12]
    prefix=f'restart/whole-LP/catalog-{tag}/'
    doc=dict(old,schema='lp-build-catalog-v5',whole_lp_complete=False,previous_catalog=PREV,
        products=prefix+'products.csv',land_coverage_table=prefix+'land-coverage.csv',district_coverage_by_block_owner=prefix+'district-coverage.csv',
        releases=releases,build_summaries=summaries,verified_product_file_count=len(products),retained_input_bytes=sum(i[0]['bytes'] for i in products.values()),
        new_release_names=sorted(set(releases)-set(old['releases'])),fine_land_coverage=counts,evidence=dict(old['evidence'],**{k:{f:v for f,v in p.items() if f!='file'} for k,p in evidence.items()}),
        production_readbacks=dict(old['production_readbacks'],**features),regional_sources=evidence, current_fjord_gis=regional_vrt,current_fjord_terrain_release=regional_release,
        current_ordinary_fjord_gis=fj['vrt'],current_ordinary_fjord_release=fj['release'],
        island_visual_scope='Counted area measures physically built land. All selected island rasters have a native relief review. Large routed flats on several coasts are under active valley refinement. The F3 reference has separate author visual acceptance.',
        counted_land_scope='Geographic district land, verified eastern coast and river banks. Only distinct ground is summed. The polar tile chart, water, superseded surfaces and unissued cells are accounted separately.',
        remaining='Unbuilt inland, island and polar districts, outer shelf and deep basins, incomplete tributaries and adjacent watersheds, seasonal flow and loaded-vessel verification.')
    with TemporaryDirectory(dir=args.work) as directory:
        folder=Path(directory)
        write_csv(folder/'land-coverage.csv',rows,rows[0].keys())
        write_csv(folder/'district-coverage.csv',district_rows,district_rows[0].keys())
        prows=[dict(relative_file=p,product_group=p.split('/')[0],bytes=i['bytes'],sha256=i['sha256'],release=k) for p,(i,k) in sorted(products.items())]
        write_csv(folder/'products.csv',prows,prows[0].keys());write(folder/'BUILD.json',doc)
        files={prefix+p.name:(p,file_identity(p)) for p in folder.iterdir()}
        result=publish(store,'build-catalog-'+tag,files,dict(build_index=prefix+'BUILD.json',products=prefix+'products.csv',verified_products=len(products),registry=registry),policy,folder)
        assert all(file_identity(store/p)==v[1] for p,v in files.items())
    write(args.out/'CATALOG.json',dict(status='PASS',index=prefix+'BUILD.json',release=result,coverage=counts,previous=old['fine_land_coverage'],newly_accounted_km2=sum(areas.values()),newly_accounted_dry_samples=sum(totals.values()),
        input_products=len(products),fjord_tiles=fj['plots'],sources=spec))

if __name__=='__main__':dispatch(main)
