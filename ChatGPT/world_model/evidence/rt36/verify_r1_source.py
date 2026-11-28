"""Reopen the new regional catalogue and reconcile its dry ground independently."""
import csv
import os
from math import isclose
from pathlib import Path

from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination'])
    finished=HERE/'finish_r1/out/CATALOG.json'
    report=load_json(finished if finished.exists() else HERE/'catalogue_r1/out/CATALOG.json')
    manifest=load_json(store/report['release']['manifest'])
    assert file_identity(store/report['release']['manifest'])['sha256']==report['release']['sha256']
    for name,ident in manifest['files'].items():
        assert file_identity(store/name)==ident
    current=load_json(store/report['index'])
    previous=load_json(store/report['previous'])
    def table(name):
        with (store/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
    rows=table(current['land_coverage_table'])
    original={r['block']:r for r in table(previous['land_coverage_table'])}
    districts=table(current['district_coverage_by_block_owner'])
    products=table(current['products'])
    assert len(rows)==len(original)==3849 and len(districts)==106
    total=0;area=0.
    for row in rows:
        block=row['block']
        n=int(row['distinct_50m_dry_samples'])
        km2=float(row['retained_dry_area_km2'])
        assert n==int(original[block]['distinct_50m_dry_samples'])+report['per_block_samples'].get(block,0)
        assert isclose(km2,float(original[block]['retained_dry_area_km2'])+report['per_block_area_km2'].get(block,0),abs_tol=1.e-8)
        total+=n;area+=km2
    assert total==sum(int(r['verified_distinct_dry_samples']) for r in districts)
    assert isclose(area,sum(float(r['verified_dry_km2']) for r in districts),rel_tol=1.e-12)
    coverage=current['fine_land_coverage']
    assert total==coverage['verified_50m_dry_samples'] and isclose(area,coverage['fine_dry_area_km2'],rel_tol=1.e-12)
    assert len(products)==len({r['relative_file'] for r in products})==current['verified_product_file_count']
    assert current['current_registry_sha256']==declared.record()['registry_sha256']
    for name,record in current['regional_sources'].items():
        assert file_identity(HERE.parent/record['file'])=={k:record[k] for k in ('bytes','sha256')},name
    assert current['production_readbacks']['eastern_plain_coastal_joins']['installed']==198
    assert current['whole_lp_complete'] is False
    write(args.out/'VERIFIED.json',dict(status='PASS',index=report['index'],identity=file_identity(store/report['index']),
        distinct_dry_samples=total,dry_area_km2=area,percent=coverage['dry_area_coverage_percent'],
        added_dry_samples=report['added_dry_samples'],added_dry_km2=report['added_dry_area_km2'],
        product_count=len(products),blocks=coverage['blocks_with_constructed_dry_samples'],complete_eastern_sites=198))

if __name__=='__main__':dispatch(main)
