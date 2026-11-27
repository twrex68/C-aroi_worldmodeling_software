"""Build a portable table of actual retained products and resumable releases."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
from world_model.lp_production_store import checked_path,publish,store_lock
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from publish import E,POLICY,save


def land_coverage(root, builds, work):
    windows=load_json(root/'restart/whole-LP/work-windows.json')['windows']
    observed={w['block']:[0,0,0.] for w in windows}
    tiles=set()
    def include(key,block,count,samples,area):
        if key in tiles:
            raise ValueError(f'Duplicate dry-land footprint: {key}')
        tiles.add(key)
        row=observed[block]
        row[0]+=count
        row[1]+=samples
        row[2]+=area
    for batch,info in builds.items():
        if batch=='24-74-coast-001':
            include(batch,'24/74',2,info['dry_samples'],info['area_km2'])
        elif batch=='24-74-inland-bank-001':
            include(batch,'24/74',1,info['dry_samples'],info['dry_area_km2'])
        elif batch.startswith(('coastal-plain-','coastal-catchments-')):
            for tile in load_json(root/info['catalog']):
                include(tile['tile'],tile['block'],1,tile['dry_samples'],tile['dry_area_km2'])
        elif 'dry_area_by_block_km2' in info:
            for block,area in info['dry_area_by_block_km2'].items():
                include(batch+'-'+block,block,1,info['dry_samples_by_block'][block],area)
    assert len(windows)==len(observed)==3849
    table=work/'land-coverage.csv'
    with table.open('w',newline='',encoding='utf-8') as stream:
        writer=csv.writer(stream)
        writer.writerow(['block','block_district','native_dry_cells','native_dry_area_km2','retained_50m_tiles_or_parts','distinct_50m_dry_samples','retained_dry_area_km2'])
        for w in windows:
            count,samples,area=observed[w['block']]
            assert area<=w['land_km2']*1.01
            writer.writerow([w['block'],w['instance'],w['native_land_cells'],w['land_km2'],count,samples,area])
    return table,dict(blocks_with_constructed_dry_samples=sum(bool(r[1]) for r in observed.values()),
        verified_50m_dry_samples=sum(r[1] for r in observed.values()),
        fine_dry_area_km2=sum(r[2] for r in observed.values()))


def main(work,out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    work.mkdir(exist_ok=True,parents=True)
    policy=load_json(POLICY)
    root=Path(policy['destination'])
    products={}
    releases={}
    with store_lock(root/'.lp-writer.lock'):
        for path in sorted((root/'releases').glob('*.json')):
            if path.stem.startswith('build-catalog-'):
                continue
            record=load_json(path)
            releases[path.stem]=dict(file=path.relative_to(root).as_posix(),**file_identity(path))
            for name,ident in record['files'].items():
                if name not in products:
                    assert file_identity(checked_path(root,name))==ident,name
                    products[name]=dict(**ident,release=path.stem)
                else:
                    assert all(products[name][k]==v for k,v in ident.items())
    catalog_inputs=dict(releases=releases,writer_sha256=file_identity(Path(__file__))['sha256'])
    key=hashlib.sha256(json.dumps(catalog_inputs,sort_keys=True).encode()).hexdigest()[:12]
    path=work/'products.csv'
    with path.open('w',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['relative_file','product_group','bytes','sha256','release'])
        for name,entry in sorted(products.items()):
            writer.writerow([name,name.split('/')[0],entry['bytes'],entry['sha256'],entry['release']])
    channels=load_json(root/'releases/24-74-absolute-water-001.json')['summary']
    inland=load_json(root/'restart/inland/index.json')
    area=load_json(E/'wh27/measure_r1/out/CAPACITY.json')['land']['area_km2']
    builds={s:load_json(root/rel['file'])['summary'] for s,rel in releases.items()}
    # Keep the immutable historical mouth files reproducible while giving new builders the corrected coast.
    mouths={}
    for body in (1,2):
        current=builds.get(f'r13-revised-shore-and-trough-{body}')
        if current:
            mouths[str(body)]=dict(current_products=current['products'],prior_geometry=current['supersedes'],
                authority=['D-119','D-120'],priority='Use the revised wet mask at each changed native cell and the 50 m mouth bed inside its owned footprint; the 250 m shelf grid shares its sample centres.')
    prefix='restart/fjords/s13/network-production-v'
    versions={int(name[len(prefix):-5]):name for name in products if name.startswith(prefix) and name.endswith('.json') and name[len(prefix):-5].isdigit()}
    fjord_indices=[versions[v] for v in sorted(versions,reverse=True)]+['restart/fjords/s13/network-d120.json','restart/fjords/s13/network.json']
    network=next((name for name in fjord_indices if name in products),None)
    table,fine=land_coverage(root,builds,work)
    summary=dict(schema='lp-build-catalog-v1',whole_lp_complete=False,retention_cap_bytes=policy['cap_bytes'],
                 retained_input_bytes=sum(v['bytes'] for v in products.values()),source_native_dry_sheet_area_km2=area,
                 source_area_basis='Original native dispatch inventory before the corrected R13 shores and the carved 50 m fjord branches.',
                 source_native_dry_windows=3849,verified_product_file_count=len(products),releases=releases,
                 current_fjord_network=network,
                 current_fjord_terrain_release='releases/northern-lp-authored-fjord-junctions-001.json',
                 fjord_shoreline_source='restart/fjords/r13-shoreline-sources/REVISED.png',
                 active_r13_openings=mouths,fine_land_coverage=fine,land_coverage_table=f'restart/whole-LP/catalog-{key}/land-coverage.csv',
                 absolute_channel_levels='water/24-74/channel-levels-metres.csv',channel_datum=channels,
                 cargo_fairway_index='restart/inland/index.json', cargo_trial_depth_m=5.,
                 across_carrand='restart/inland/carrand-passage-v1.json' if 'carrand-passage-50m-v1' in releases else None,
                 cargo_scope=('The 50 m passage connects the two fairways across Carrand. Bed clearance there uses signed native lake soundings. '
                              'Seasonal currents, loaded draft and achievable upstream speed remain unverified.'
                              if 'carrand-passage-50m-v1' in releases else inland['route_limits']),
                 build_summaries=builds,products=f'restart/whole-LP/catalog-{key}/products.csv',
                 remaining='Landform-specific fine terrain and bank joins across the remaining LP districts, fine shore and receiving shelf geometry, independent lake-floor detail and operating-flow tests.')
    index=work/'BUILD.json'
    index.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    prefix=f'restart/whole-LP/catalog-{key}/'
    files={prefix+p.name:(p,file_identity(p)) for p in [index,path,table]}
    rec=publish(root,'build-catalog-'+key,files,dict(build_index=prefix+'BUILD.json',product_list=prefix+'products.csv',
                input_releases=len(releases),product_files=len(products)),policy,work)
    save(out,dict(status='PASS',**rec,build_index=prefix+'BUILD.json',products=prefix+'products.csv',input_releases=len(releases)))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('out','work'):
        p.add_argument('--'+k,required=True,type=Path)
    args,_=p.parse_known_args()
    main(args.work,args.out)
