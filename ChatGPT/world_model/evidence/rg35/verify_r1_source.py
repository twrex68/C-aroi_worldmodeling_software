"""Reopen the published regional checkpoint and independently reconcile its land, districts and products."""
import csv
import os
from pathlib import Path
from math import isclose
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent

def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination'])
    receipt=sorted(HERE.glob('catalogue_r*/out/CATALOG.json'),key=lambda p:int(p.parents[1].name.split('_r')[-1]))[-1]
    report=load_json(receipt);meta=load_json(store/report['release']['manifest'])
    assert report['index'] in meta['files']
    for n,i in meta['files'].items():assert file_identity(store/n)==i
    cur=load_json(store/report['index']);prior=load_json(store/cur['previous_catalog'])
    def rows(n):
        with (store/n).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
    current=rows(cur['land_coverage_table']);districts=rows(cur['district_coverage_by_block_owner'])
    original={x['block']:x for x in rows(prior['land_coverage_table'])};products=rows(cur['products'])
    assert len(current)==len(original)==len(set(x['block'] for x in current))==3849
    assert all(int(x['distinct_50m_dry_samples'])>=int(original[x['block']]['distinct_50m_dry_samples']) for x in current)
    assert len(districts)==len(set(x['block_owner'] for x in districts))==106
    cells=sum(int(x['distinct_50m_dry_samples']) for x in current)
    area=sum(float(x['retained_dry_area_km2']) for x in current)
    assert cells==sum(int(x['verified_distinct_dry_samples']) for x in districts)==report['coverage']['verified_50m_dry_samples']
    assert isclose(area,sum(float(x['verified_dry_km2']) for x in districts),rel_tol=1.e-12)
    assert isclose(area,cur['fine_land_coverage']['fine_dry_area_km2'],rel_tol=1.e-12)
    assert isclose(100.*area/cur['fine_land_coverage']['native_dry_area_km2'],report['coverage']['dry_area_coverage_percent'],rel_tol=1.e-12)
    delta=area-prior['fine_land_coverage']['fine_dry_area_km2']
    assert isclose(delta,report['newly_accounted_km2'],rel_tol=1.e-12)
    for name,record in cur['regional_sources'].items():
        source=HERE.parent/record['file']
        assert file_identity(source)=={f:record[f] for f in ('bytes','sha256')},name
    assert len(products)==len(set(p['relative_file'] for p in products))==cur['verified_product_file_count']
    assert cur['current_registry_sha256']==declared.record()['registry_sha256']
    read=cur['production_readbacks']
    assert read['eastern_plain_coastal_joins']['installed']==197 and read['fjords']['plots']==report['fjord_tiles']
    assert cur['whole_lp_complete'] is False
    current_products={p['relative_file']:p for p in products}
    named=cur['current_fjord_gis']
    assert read['arcgis_fjord_mosaic']['source']==named
    assert current_products[named]['sha256']==file_identity(store/named)['sha256']
    eastern=read['arcgis_eastern_view']
    assert len(eastern['bookmarks'])==5 and eastern['broken_sources']==0
    assert file_identity(store/eastern['map'])['sha256']==current_products[eastern['map']]['sha256']
    islands=read['plateau_islands']['selected']
    assert len(islands)==len({s['island'] for s in islands})==32
    assert all(s['terrain'] in current_products and s['shade'] in current_products for s in islands)
    blocks=sum(int(r['distinct_50m_dry_samples'])>0 for r in current)
    assert blocks==report['coverage']['blocks_with_constructed_dry_samples']
    write(args.out/'VERIFIED.json',dict(status='PASS',index=report['index'],manifest=report['release']['manifest'],
        dry_samples=cells,dry_km2=area,native_dry_km2=cur['fine_land_coverage']['native_dry_area_km2'],
        coverage_percent=cur['fine_land_coverage']['dry_area_coverage_percent'],counted_blocks=blocks,
        tracked_block_owners=len(districts)-1,districts_with_measured_land=sum(r['block_owner'].startswith('LP-E') and int(r['verified_distinct_dry_samples'])>0 for r in districts),
        readback_products=len(products),fjord_tiles=report['fjord_tiles'],
        regional_snapshot_identity=file_identity(store/report['index']),pieces=read['eastern_plain_coastal_joins']['installed']))
if __name__=='__main__':dispatch(main)
