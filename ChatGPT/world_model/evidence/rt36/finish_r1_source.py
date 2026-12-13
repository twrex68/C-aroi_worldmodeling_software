"""Select reviewed island valley replacements without adding their land a second time."""
import csv
import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from world_model.evidence.ma33.catalog import write_csv
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    policy=load_json(POLICY);store=Path(policy['destination'])
    base=load_json(HERE/'catalogue_r1/out/CATALOG.json')
    previous=load_json(store/base['index'])
    selection=load_json(HERE/'islands_r1/out/ISLANDS.json')
    assert selection['status']=='PASS' and selection['registry']==previous['current_registry_sha256']
    group=previous['production_readbacks']['plateau_islands']
    old={}
    for index in group['indexes']:
        for row in load_json(store/index)['selected']:
            old[row['island']]=row
    assert len(old)==32 and len(selection['selected'])==31
    for row in selection['selected']:
        prior=old[row['island']]
        assert row['by_block']==prior['by_block'] and row['area_by_block']==prior['area_by_block']
        assert row['samples']==prior['samples'] and row['km2']==prior['km2']
        old[row['island']]=row
    with (store/previous['products']).open(encoding='utf-8',newline='') as f:
        products={p['relative_file']:p for p in csv.DictReader(f)}
    releases={};summaries={}
    for path in sorted((store/'releases').glob('*.json')):
        if path.stem.startswith('build-catalog-'):
            continue
        meta=load_json(path)
        identity=dict(file=path.relative_to(store).as_posix(),**file_identity(path))
        if path.stem in previous['releases']:
            assert identity==previous['releases'][path.stem]
        releases[path.stem]=identity;summaries[path.stem]=meta['summary']
        for name,ident in meta['files'].items():
            if name in products:
                assert int(products[name]['bytes'])==ident['bytes'] and products[name]['sha256']==ident['sha256']
            else:
                assert file_identity(store/name)==ident
                products[name]=dict(relative_file=name,product_group=name.split('/')[0],bytes=ident['bytes'],
                                   sha256=ident['sha256'],release=path.stem)
    assert all(k in releases for k in previous['releases'])
    for site in old.values():
        assert site['terrain'] in products and site['shade'] in products
    evidence=dict(previous['regional_sources'],island_refinement=dict(file='rt36/islands_r1/out/ISLANDS.json',
                  **file_identity(HERE/'islands_r1/out/ISLANDS.json')))
    tag=hashlib.sha256(str([file_identity(store/base['index']),evidence,file_identity(Path(__file__))]).encode()).hexdigest()[:12]
    prefix=f'restart/whole-LP/catalog-{tag}/'
    refined=dict(group,selected=[dict(island=s['island'],terrain=s['terrain'],shade=s['shade'],km2=s['km2']) for s in old.values()],
        indexes=group['indexes']+[selection['index']],refined_islands=31,
        valley_refinement_readback='rt36/islands_r1/out/ISLANDS.json')
    doc=dict(previous,products=prefix+'products.csv',releases=releases,build_summaries=summaries,
        verified_product_file_count=len(products),retained_input_bytes=sum(int(p['bytes']) for p in products.values()),
        production_readbacks=dict(previous['production_readbacks'],plateau_islands=refined),
        regional_sources=evidence,terrain_area_snapshot=base['index'],
        island_visual_scope='All 31 routed-valley replacements have native image review and physical checks. LP-ISL-087 retains its separately checked four-block terrain. F3 remains the author-approved realism reference.')
    with TemporaryDirectory(dir=args.work) as temp:
        folder=Path(temp)
        write_csv(folder/'products.csv',sorted(products.values(),key=lambda p:p['relative_file']),next(iter(products.values())).keys())
        write(folder/'BUILD.json',doc)
        files={prefix+p.name:(p,file_identity(p)) for p in folder.iterdir()}
        receipt=publish(store,'build-catalog-'+tag,files,dict(build_index=prefix+'BUILD.json',registry=selection['registry']),policy,folder)
        for name,(_,ident) in files.items():
            assert file_identity(store/name)==ident
    write(args.out/'CATALOG.json',dict(base,index=prefix+'BUILD.json',release=receipt,island_replacements=31,
        source_land_total_unchanged=previous['fine_land_coverage']))

if __name__=='__main__':dispatch(main)
