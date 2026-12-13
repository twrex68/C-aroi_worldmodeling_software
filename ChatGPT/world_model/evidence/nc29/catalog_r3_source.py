"""Inventory the full 50 m LP store and select the active five-plate fjord mosaic."""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import numpy as np
from world_model.lp_production_store import checked_path,store_lock,publish
from world_model.safe_io import file_identity,load_json
from world_model.obligations import declared
from screen import HERE,POLICY
def main(work,out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(POLICY);root=Path(policy['destination']);work.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
    older=HERE.parent/'st28'
    sys.path.insert(0,str(older))
    spec=importlib.util.spec_from_file_location('previous_catalog',older/'catalog.py')
    previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
    base='restart/whole-LP/catalog-7817df020c4d/BUILD.json'
    doc=load_json(root/base)
    reports=sorted(HERE.glob('check_r*/out/CHECK.json'),key=lambda f:int(f.parents[1].name.split('_r')[-1]))
    if not reports:raise ValueError('Missing independent fjord readback')
    check=load_json(reports[-1])
    published=sorted([*(HERE.parent/'fc29').glob('present_r*/out/GIS.json'),*HERE.glob('present_r*/out/GIS.json')],key=lambda f:int(f.parents[1].name.split('_r')[-1]))
    if not published:raise ValueError('Missing combined GIS verification')
    from current import publish_network
    composition=load_json(published[-1])
    active=publish_network(root,work,policy,HERE.parents[1],check,composition)
    releases={};products={};builds={}
    with store_lock(root/'.lp-writer.lock'):
        for path in sorted((root/'releases').glob('*.json')):
            if path.stem.startswith('build-catalog-'):continue
            ref=load_json(path);batch=ref['batch'];assert batch==path.stem
            rel=path.relative_to(root).as_posix()
            releases[batch]=dict(file=rel,**file_identity(path));builds[batch]=ref['summary']
            for name,ident in ref['files'].items():
                if name in products:
                    assert all(products[name][k]==v for k,v in ident.items())
                else:
                    assert file_identity(checked_path(root,name))==ident
                    products[name]=dict(**ident,release=batch)
    key=hashlib.sha256(json.dumps([releases,file_identity(Path(__file__))],sort_keys=True).encode()).hexdigest()[:12]
    prefix=f'restart/whole-LP/catalog-{key}/'
    current_batch=Path(composition['release']).stem
    counted={batch:info for batch,info in builds.items() if 'static_wet_atlas' not in info or batch==current_batch}
    table,counts=previous.land_coverage(root,counted,work)
    product=work/'products.csv'
    with product.open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(['relative_file','product_group','bytes','sha256','release'])
        for name,v in sorted(products.items()):writer.writerow([name,name.split('/')[0],v['bytes'],v['sha256'],v['release']])
    assert check['index'] in products and check['release'] in {v['file'] for v in releases.values()}
    gis=builds['fjords-gis-mosaic-'+check['atlas']]
    assert gis['gis_mosaic'] in products and gis['samples']==check['role_counts'][1]
    now=builds[current_batch]
    assert now['static_wet_atlas']==gis['gis_mosaic'] and now['present_inlet']
    for k in ('gis_mosaic','present_inlet','upper_valleys'):assert now[k] in products
    passage=load_json(root/now['present_inlet']);assert passage['decision']=='D-121'
    checks=load_json(HERE.parent/'fc29/overlap_r1/out/CHECK.json');assert not checks['intersections']
    wet_counts=np.array(check['role_counts'],np.int64)
    wet_area=np.array(check['role_areas_km2'],np.float64)
    by_plate=np.array([0,*check['physical_cells_by_winning_plate']],np.int64)
    adjusted=[]
    for batch,entry in builds.items():
        if batch.startswith('fjord-canonical-f4-f5-v1-'):
            assert entry['replacement_tile'] in products and entry['replacement_geotiff'] in products
            for total,field in [(wet_counts,'role_counts'),(wet_area,'role_area_km2'),(by_plate,'plate_counts')]:
                total+=np.array(entry['new'][field])-np.array(entry['old'][field])
            adjusted.append(entry['region'])
    assert adjusted and len({tuple(v) for v in adjusted})==len(adjusted)
    assert sum(by_plate)==wet_counts[1]
    certified=load_json(root/now['corrected_wet_index'])['network']['new']
    np.testing.assert_array_equal(wet_counts,certified['role_counts'])
    np.testing.assert_allclose(wet_area,certified['role_area_km2'],rtol=0,atol=1e-7)
    np.testing.assert_array_equal(by_plate,certified['plate_counts'])
    overlaps=set(now['dry_samples_by_block'])
    for label,entry in counted.items():
        if 'dry_area_by_block_km2' in entry and entry is not now:
            assert not overlaps.intersection(entry['dry_area_by_block_km2']), 'Verify the two dry footprints before adding them'
    doc.update(schema='lp-build-catalog-v2',previous_catalog=base,current_fjord_network=active,retained_input_bytes=sum(v['bytes'] for v in products.values()),verified_product_file_count=len(products),releases=releases,
               current_fjord_terrain_release=composition['release'],current_fjord_atlas=now['corrected_wet_index'],general_fjord_atlas=check['index'],current_fjord_profiles=check['profile_file'],current_fjord_gis=now['gis_mosaic'],current_fjord_dry_valleys=now['upper_valleys'],revised_d121_inlet=now['present_inlet'],current_registry_sha256=declared.record()['registry_sha256'],older_junctions=check['older_junctions'],
               fine_land_coverage=counts,land_coverage_table=prefix+table.name,products=prefix+product.name,build_summaries=builds,
               corrected_fjord_regions=now['corrected_wet_index'],
               fine_fjord_coverage=dict(physical_bed_and_water_samples=int(wet_counts[1]),physical_fjord_area_km2=float(wet_area[1]),protected_freshwater_samples=int(wet_counts[2]),protected_revised_opening_and_shelf_samples=int(wet_counts[3]),contact_samples_by_role=wet_counts[4:].tolist(),plate_samples=by_plate[1:].tolist(),separate_d121_inlet_samples=now['inlet_samples'],dry_valley_and_bank_samples=now['dry_samples_total'],corrected_regions=adjusted),
               remaining='Uncovered LP land districts and islands, exposed inland fjord heads and joins to dry flanks, shore-to-shelf and deep basin tiles, comprehensive cargo flow testing, and any contact residuals recorded in the fjord readback.')
    index=work/'BUILD.json';index.write_text(json.dumps(doc,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    files={prefix+f.name:(f,file_identity(f)) for f in (table,product,index)}
    result=publish(root,'build-catalog-'+key,files,dict(build_index=prefix+'BUILD.json',product_list=prefix+product.name,input_releases=len(releases),product_files=len(products)),policy,work)
    saved=load_json(root/prefix/'BUILD.json');assert saved==doc
    with (root/doc['land_coverage_table']).open(newline='') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==3849 and sum(int(r['distinct_50m_dry_samples']) for r in rows)==counts['verified_50m_dry_samples']
    for group in doc['active_r13_openings'].values():assert all(n in products for n in group['current_products'].values())
    assert doc['cargo_fairway_index'] in products and doc['across_carrand'] in products
    (out/'CATALOG.json').write_text(json.dumps(dict(status='PASS',result=result,index=prefix+'BUILD.json',dry=counts,fjords=doc['fine_fjord_coverage'],products=len(products),verified_retained_bytes=doc['retained_input_bytes']),indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('out','work'):p.add_argument('--'+key,required=True,type=Path)
    a,_=p.parse_known_args();main(a.work,a.out)
