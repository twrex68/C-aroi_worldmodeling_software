"""Extend the active LP catalogue with independently checked terrain, watershed joins and cargo-water tests."""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path
from world_model.lp_production_store import checked_path,store_lock,publish
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from census import EV,HERE,POLICY

BASE='restart/whole-LP/catalog-2836660d1f1b/BUILD.json'
def main(work,out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    policy=load_json(POLICY);root=Path(policy['destination'])
    base=load_json(root/BASE)
    active=load_json(EV/'ra30/check_r1/out/ACTIVE.json')
    assert active['registry_sha256']==declared.record()['registry_sha256']
    work.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    releases={};products={};builds={}
    with store_lock(root/'.lp-writer.lock'):
        for path in sorted((root/'releases').glob('*.json')):
            if path.stem.startswith('build-catalog-'):continue
            manifest=load_json(path);batch=manifest['batch'];assert batch==path.stem
            releases[batch]=dict(file=path.relative_to(root).as_posix(),**file_identity(path))
            builds[batch]=manifest['summary']
            for name,identity in manifest['files'].items():
                if name in products:
                    assert all(products[name][k]==v for k,v in identity.items())
                else:
                    assert file_identity(checked_path(root,name))==identity,name
                    products[name]=dict(**identity,release=batch)
    for batch,r in base['releases'].items():assert releases[batch]==r,batch
    current=Path(base['current_fjord_terrain_release']).stem
    counted={name:summary for name,summary in builds.items()
             if 'static_wet_atlas' not in summary or name==current}
    utility=EV/'st28'
    sys.path.insert(0,str(utility))
    spec=importlib.util.spec_from_file_location('coverage_reader',utility/'catalog.py')
    prev=importlib.util.module_from_spec(spec);spec.loader.exec_module(prev)
    table,counts=prev.land_coverage(root,counted,work)
    with table.open(newline='',encoding='utf-8') as stream:
        native_land=sum(float(row['native_dry_area_km2']) for row in csv.DictReader(stream))
    counts['native_dry_area_km2']=native_land
    counts['dry_area_coverage_percent']=100.*counts['fine_dry_area_km2']/native_land
    seed=json.dumps([releases,file_identity(Path(__file__))],sort_keys=True).encode()
    key=hashlib.sha256(seed).hexdigest()[:12]
    prefix=f'restart/whole-LP/catalog-{key}/'
    product=work/'products.csv'
    with product.open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f);writer.writerow(['relative_file','product_group','bytes','sha256','release'])
        for name,v in sorted(products.items()):writer.writerow([name,name.split('/')[0],v['bytes'],v['sha256'],v['release']])
    additions={k:builds[k] for k in builds.keys()-base['build_summaries'].keys()}
    net='restart/inland/cargo-round-trip-verified-v1.json'
    assert net in products and 'northeastern-river-24-74-estuary-v1' in additions
    paths=dict(current_registry=active['registry'],cargo_round_trip=net,cargo_discharge_limits='restart/inland/cargo-operating-controls-v1.json',
            northeast_grade_controls='drainage/northeastern-lake/fine-grades-v1/GRADES.json',
            r13_inner_shore_joins='restart/fjords/r13-b19-shore-flanks-v1.json',
            northern_shelf='terrain/fjords/r13-1/northern-shelf-blend-250m.tif',
            southeastern_shelf='terrain/fjords/r13-2/southeastern-trough-and-shelf-edge-250m.tif',
            p9_current_terrain='terrain/P9/P9-hills-river-and-coast-50m.tif',
            p9_current_drainage='drainage/P9/P9-hills-river-and-coast-50m.tif',
            fjord_appearance_trial='terrain/fjord-review/LP-F3-531-v3/candidate.tif',
            cargo_turnarounds='restart/inland/cargo-turnarounds-v1.json',
            northern_flanks='restart/inland/northern-flanks-v1.json',
            coastal_drawn_drain=builds['northeastern-river-24-74-estuary-v1']['geotiff'])
    for path in paths.values():assert path in products
    west=load_json(EV/'cj30/readback_r2/out/VERIFIED.json')
    north_south=load_json(EV/'nj30/readback_r4/out/VERIFIED.json')
    p9=load_json(EV/'ud30/shorecheck_r1/out/CHECK.json')
    prior=base['fine_land_coverage']
    delta=int(west['new_samples'])+int(north_south['new_samples'])+int(p9['distinct_dry_cells'])
    area=west['area_km2']+north_south['area_km2']+p9['broad_lower_and_upper_dry_area_km2']
    assert counts['verified_50m_dry_samples']==prior['verified_50m_dry_samples']+delta
    assert abs(counts['fine_dry_area_km2']-prior['fine_dry_area_km2']-area)<.00001
    for evidence in ('cj30','nj30'):
        contact=load_json(EV/evidence/'reconcile_r1/out/CONTACTS.json')
        assert contact['status']=='PASS' and contact['primary']['contacts']==contact['tile_count']
    doc=dict(base,schema='lp-build-catalog-v3',previous_catalog=BASE,whole_lp_complete=False,
             retained_input_bytes=sum(i['bytes'] for i in products.values()),verified_product_file_count=len(products),
             releases=releases,build_summaries=builds,land_coverage_table=prefix+table.name,products=prefix+product.name,
             fine_land_coverage=counts,**paths,current_registry_sha256=active['registry_sha256'],
             fjord_visual_review='D-122. Author judged the existing morphology very blocky with unnatural side branches and about 5% of the desired visual detail and refinement. Earlier products are a rough baseline.',
             outer_glacial_valleys='D-123. The northern trough blends into the shelf; the southeastern trough remains distinct and deep to the shelf edge.',
             cargo_scope='Continuous terrain and swept cargo-passage checks; 16 archived seasonal Saral phases are a sensitivity. Actual seasonal operation needs the updated coupled water balance and loaded vessel performance.',
             remaining='Uncovered inland districts and islands, adjoining valley flanks, irregular shores, outer shelves and deep basins, and the updated coupled flow and climate run.')
    doc['new_release_names']=sorted(additions)
    index=work/'BUILD.json';index.write_text(json.dumps(doc,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    files={prefix+p.name:(p,file_identity(p)) for p in (index,table,product)}
    rec=publish(root,'build-catalog-'+key,files,dict(build_index=prefix+index.name,product_list=prefix+product.name,
                input_releases=len(releases),product_files=len(products)),policy,work)
    assert load_json(root/prefix/index.name)==doc
    with (root/prefix/table.name).open(newline='',encoding='utf-8') as fp:
        rows=list(csv.DictReader(fp));assert len(rows)==len({r['block'] for r in rows})==3849
        assert sum(int(r['distinct_50m_dry_samples']) for r in rows)==counts['verified_50m_dry_samples']
    (out/'CATALOG.json').write_text(json.dumps(dict(status='PASS',index=prefix+index.name,new_releases=sorted(additions),
                products=len(products),dry=counts,release=rec),indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('out','work'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(parents=True,exist_ok=True)
    try:main(a.work,a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
