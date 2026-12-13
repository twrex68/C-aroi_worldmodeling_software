"""Prove the whole installed geographic dry-raster inventory is spatially separate from the canyon."""
from collections import Counter
import csv
import hashlib
import os
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent

def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination']);terrain=store/'terrain'
    latest=max(HERE.glob('export_r*/out/PUBLISHED.json'),key=lambda p:int(p.parents[1].name.split('_r')[1]))
    this=load_json(latest)
    with rasterio.open(store/this['terrain']) as chart:
        bbox=tuple(chart.bounds);geo=chart.crs;dry=np.isfinite(chart.read(1))&~np.isfinite(chart.read(2))
    owned=sum(v['dry'] for v in this['blocks'].values())
    assert dry.sum()==owned
    counts=Counter();ranges={};overlaps=[];checked=[];ignore=[];cache={};extra=[]
    # Inventory TIFFs and VRTs directly, including superseded candidates, in case any
    # valid tile was added after the most recent whole-sheet bookkeeping.
    def tags():
        return sorted(str(p.relative_to(terrain)).replace('\\','/') for p in terrain.rglob('*') if p.suffix.lower() in ('.tif','.vrt','.tiff'))
    def stable_inventory():
        scanned=set()
        for _ in range(40):
            now=set(tags())
            assert scanned<=now,'Previously inspected retained file was removed'
            new=sorted(now-scanned)
            if not new:return
            for candidate in new:yield candidate
            scanned.update(new)
        raise ValueError('Continuous installations exceeded catchup passes')
    for name in stable_inventory():
        family=name.split('/')[0]
        if family=='saral-carrand-central-canyon':
            ignore.append(name);continue
        path=terrain/name
        with rasterio.open(path) as ds:
            assert ds.crs,(name,'missing CRS')
            if ds.crs.is_geographic:
                box=tuple(ds.bounds)
            else:
                key=ds.crs.to_wkt()
                if key not in cache:cache[key]=Transformer.from_crs(ds.crs,geo,always_xy=True)
                box=cache[key].transform_bounds(*ds.bounds,densify_pts=51)
            # A signed angular margin, including earth-mean-equivalent coordinates on the chart.
            margin=max(bbox[0]-box[2],box[0]-bbox[2],bbox[1]-box[3],box[1]-bbox[3])
            counts[family]+=1;ranges[family]=min(ranges.get(family,float('inf')),margin)
            if margin<=.00001:overlaps.append((name,list(box),margin))
        checked.append(name)
    assert not overlaps,overlaps
    # The sparse legacy 24/74 banks have no TIFF. Read their actual native IDs.
    mf=load_json(store/'releases/northeastern-river-dry-banks-v1.json')
    banks=next(k for k in mf['files'] if k.endswith('/banks.npz'))
    assert file_identity(store/banks)==mf['files'][banks]
    with np.load(store/banks) as f:
        indices=np.unique(np.where(np.isfinite(f['height']))[0])
        blocks=set('%d/%d'%tuple(p//96) for p in f['coords'][indices])
    assert blocks.isdisjoint(this['blocks'])
    # All other stored numerical terrain packets outside the superseded geographic charts
    # are r13/fjord atlas sources with the same separately checked projected footprint.
    packets=sorted(terrain.rglob('*.npz'));other=set()
    for path in packets:
        name=path.relative_to(terrain).as_posix()
        if name=='24-74/bank-approaches-50m.npz':
            manifest=load_json(store/'releases/24-74-dry-banks-001.json')
            assert file_identity(path)==manifest['files']['terrain/'+name]
            with np.load(path) as f:
                pairs=f['dry_and_water_native_yx'].reshape(-1,2)
            approach_blocks=set('%d/%d'%tuple(v//96) for v in pairs)
            assert approach_blocks.isdisjoint(this['blocks'])
            extra.append(dict(terrain=name,owner_blocks=sorted(approach_blocks)))
            continue
        assert name.startswith('fjords/'),name
        other.add(str(path.parent.relative_to(terrain)))
    # Every prior whole-LP native subtotal for these blocks is independently zero.
    old=load_json(store/'restart/whole-LP/catalog-9db11b41cf5f/BUILD.json')
    with (store/old['land_coverage_table']).open(encoding='utf-8',newline='') as f:
        p={row['block']:int(row['distinct_50m_dry_samples']) for row in csv.DictReader(f) if row['block'] in this['blocks']}
    assert set(p)==set(this['blocks']) and not any(p.values())
    assert len(checked)==len(set(checked)) and not set(checked).intersection(ignore)
    cert=dict(status='PASS',production_release=this['release'],blocks=this['blocks'],unique_dry_samples=owned,
        unique_dry_area_km2=sum(v['dry_km2'] for v in this['blocks'].values()),numeric_geographic_bounds=list(bbox),
        all_other_terrain_rasters_checked=len(checked),other_terrain_by_family=counts,
        minimum_axis_gap_deg_by_family=ranges,zero_overlapping_rectangles=len(overlaps),
        source_list_sha256=hashlib.sha256(('\n'.join(checked)+'\n').encode()).hexdigest(),
        prior_saral_chart_variants_excluded=ignore,other_terrain_packets=len(packets),
        historical_fjord_packet_directories=sorted(other),sparse_approaches=extra,sparse_east_banks_blocks=sorted(blocks),previous_census=p)
    write(args.out/'UNION.json',cert)


if __name__=='__main__':dispatch(main)
