"""Reconcile each changed block and district independently against the previous index."""
import csv
import os
from math import isclose
from pathlib import Path
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent
def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination']);report=load_json(HERE/'catalogue_r2/out/CATALOG.json')
    manifest=load_json(store/report['release']['manifest'])
    assert file_identity(store/report['release']['manifest'])['sha256']==report['release']['sha256']
    for name,identity in manifest['files'].items():assert file_identity(store/name)==identity
    current=load_json(store/report['index']);prior=load_json(store/report['previous'])
    def table(name):
        with (store/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
    rows=table(current['land_coverage_table']);old={r['block']:r for r in table(prior['land_coverage_table'])}
    districts=table(current['district_coverage_by_block_owner'])
    assert len(rows)==len(old)==3849 and len(districts)==106
    total=0;area=0.
    for row in rows:
        b=row['block'];n=int(row['distinct_50m_dry_samples']);a=float(row['retained_dry_area_km2'])
        assert n==int(old[b]['distinct_50m_dry_samples'])+report['per_block_samples'].get(b,0)
        assert isclose(a,float(old[b]['retained_dry_area_km2'])+report['per_block_area_km2'].get(b,0),abs_tol=1.e-8)
        total+=n;area+=a
    coverage=current['fine_land_coverage']
    assert total==coverage['verified_50m_dry_samples']==sum(int(r['verified_distinct_dry_samples']) for r in districts)
    assert isclose(area,coverage['fine_dry_area_km2'],rel_tol=1.e-12)
    assert isclose(area,sum(float(r['verified_dry_km2']) for r in districts),rel_tol=1.e-12)
    assert total-int(prior['fine_land_coverage']['verified_50m_dry_samples'])==report['added_dry_samples']
    assert isclose(area-float(prior['fine_land_coverage']['fine_dry_area_km2']),report['added_dry_area_km2'],abs_tol=1.e-7)
    products=table(current['products'])
    assert len(products)==len({r['relative_file'] for r in products})==current['verified_product_file_count']
    for name,record in current['regional_sources'].items():
        assert file_identity(HERE.parent/record['file'])=={k:record[k] for k in ('bytes','sha256')}
    assert current['whole_lp_complete'] is False and current['current_registry_sha256']==declared.record()['registry_sha256']
    write(args.out/'VERIFIED.json',dict(status='PASS',index=report['index'],identity=file_identity(store/report['index']),
        distinct_dry_samples=total,dry_area_km2=area,percent=coverage['dry_area_coverage_percent'],
        added_dry_samples=report['added_dry_samples'],added_dry_km2=report['added_dry_area_km2'],
        product_count=len(products),blocks=coverage['blocks_with_constructed_dry_samples'],
        excluded_shape_candidates=current['excluded_shape_candidates']))
if __name__=='__main__':dispatch(main)
