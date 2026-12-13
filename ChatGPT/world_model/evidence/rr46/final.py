"""Independently reopen the current policy index and reconcile the unchanged land tables."""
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
    store=Path(load_json(POLICY)['destination']);receipt=load_json(HERE/'rebind_r1/out/CATALOG.json')
    publication=load_json(store/receipt['release']['manifest'])
    assert file_identity(store/receipt['release']['manifest'])['sha256']==receipt['release']['sha256']
    for name,identity in publication['files'].items():assert file_identity(store/name)==identity
    doc=load_json(store/receipt['index']);prior=load_json(store/receipt['previous'])
    def table(name):
        with (store/name).open(encoding='utf-8',newline='') as stream:return list(csv.DictReader(stream))
    land=table(doc['land_coverage_table']);districts=table(doc['district_coverage_by_block_owner'])
    products=table(doc['products']);coverage=doc['fine_land_coverage']
    assert len(land)==3849 and len(districts)==106
    samples=sum(int(row['distinct_50m_dry_samples']) for row in land)
    area=sum(float(row['retained_dry_area_km2']) for row in land)
    assert samples==coverage['verified_50m_dry_samples']==485628878
    assert isclose(area,coverage['fine_dry_area_km2'],rel_tol=1.e-12)
    assert sum(int(row['verified_distinct_dry_samples']) for row in districts)==samples
    assert isclose(sum(float(row['verified_dry_km2']) for row in districts),area,rel_tol=1.e-12)
    assert coverage==prior['fine_land_coverage']
    assert doc['current_registry_sha256']==declared.record()['registry_sha256']
    assert len(products)==len({row['relative_file'] for row in products})==doc['verified_product_file_count']
    for record in doc['regional_sources'].values():
        assert file_identity(HERE.parent/record['file'])=={k:record[k] for k in ('bytes','sha256')}
    fjord=doc['production_readbacks']['current_northern_fjord_checkpoint']
    assert fjord['registry']==doc['current_registry_sha256'] and fjord['plots']==855 and fjord['all_tiles_verified']
    assert doc['production_readbacks']['production_review_map']['broken_sources']==0
    assert not doc['whole_lp_complete'] and not doc['registry_restoration_changed_existing_terrain']
    write(args.out/'VERIFIED.json',dict(status='PASS',index=receipt['index'],identity=file_identity(store/receipt['index']),
        registry=doc['current_registry_sha256'],dry_samples=samples,dry_area_km2=area,
        blocks=coverage['blocks_with_constructed_dry_samples'],percent=coverage['dry_area_coverage_percent'],
        verified_fjord_squares=fjord['plots'],products=len(products),unchanged_land_tables=True,
        broken_production_map_sources=0,whole_lp_complete=False))
if __name__=='__main__':dispatch(main)
