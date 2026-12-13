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
    own=set(load_json(store/this['release']['manifest'])['files'])
    excluded_versions=[]
    if this['vrt'].endswith('ink-06-07-v2/river-and-banks.vrt'):
        previous=load_json(store/'releases/southern-great-lake-upland-feeders-v1.json')
        for name in sorted(k for k in own if k.endswith('.tif')):
            prior_name=name.replace('/ink-06-07-v2/','/ink-06-07-v1/')
            assert file_identity(store/prior_name)==previous['files'][prior_name]
            with rasterio.open(store/name) as a,rasterio.open(store/prior_name) as b:
                assert a.transform==b.transform and a.crs==b.crs and a.shape==b.shape
                az,aw=a.read();bz,bw=b.read();np.testing.assert_equal(np.isfinite(az),np.isfinite(bz))
                np.testing.assert_equal(aw,bw);np.testing.assert_equal(az[np.isfinite(aw)],bz[np.isfinite(bw)])
        excluded_versions.extend(k for k in previous['files'] if k.startswith('terrain/'))
    superseded_comparison={}
    if this['vrt'].endswith('ink-06-07-v3/river-and-banks.vrt'):
        from scipy.spatial import cKDTree
        for version in (1,2):
            previous=load_json(store/f'releases/southern-great-lake-upland-feeders-v{version}.json')
            replacement=next(k for k in own if k.endswith('/fitted-grade.npz'))
            source=replacement.replace('ink-06-07-v3',f'ink-06-07-v{version}')
            assert file_identity(store/source)==previous['files'][source]
            with np.load(store/replacement) as new,np.load(store/source) as old:
                rows={}
                for i in (0,1):
                    k=str(i);ns=int(new['shore_id'+k]);before_shore=int(old['shore_id'+k])
                    newxy=new['yx'+k];oldxy=old['yx'+k];scale=new['scale'+k]
                    np.testing.assert_allclose(newxy[[0,ns,-1]],oldxy[[0,before_shore,-1]],rtol=0,atol=1.e-8)
                    np.testing.assert_allclose(new['stage'+k][[0,ns,-1]],old['stage'+k][[0,before_shore,-1]],rtol=0,atol=1.e-8)
                    a=newxy[:ns+1]*scale;b=oldxy[:before_shore+1]*scale
                    d=np.r_[cKDTree(a).query(b)[0],cKDTree(b).query(a)[0]]
                    rows[k]=dict(axis_difference_m_p50_p95_max=np.percentile(d,[50,95,100]).tolist(),
                                  two_sources_and_both_water_contacts_exact=True)
                superseded_comparison[str(version)]=rows
            excluded_versions.extend(k for k in previous['files'] if k.startswith('terrain/'))
    whole_family=own|set(excluded_versions)
    blocks=this['physical_blocks'];owned=this['areas']['dry']['samples']
    tiles=[];counted=0
    with rasterio.open(store/this['vrt']) as chart:
        bbox=tuple(chart.bounds);geo=chart.crs
    for leaf in sorted(p for p in own if p.startswith('terrain/') and p.endswith('.tif')):
        with rasterio.open(store/leaf) as ds:
            z,water=ds.read();counted+=int((np.isfinite(z)&~np.isfinite(water)).sum())
            tiles.append((leaf,ds.bounds))
    assert counted==owned and sum(v['dry']['samples'] for v in blocks.values())==owned
    cargo=load_json(HERE.parent/'nr34/readback_r2/out/CHECK.json')
    cargo_bound=cargo['cargo_verified_bounds_yxyx']
    assert cargo_bound[2]+2<this['native_bounds'][0] and cargo['cargo_native_coordinate_files']>=71
    counts=Counter();ranges={};overlaps=[];checked=[];ignore=[];cache={};extra=[]
    # Inventory TIFFs and VRTs directly, including superseded candidates, in case any
    # valid tile was added after the most recent whole-sheet bookkeeping.
    def tags():
        return sorted(p.relative_to(store).as_posix() for label in ('terrain','water') for p in (store/label).rglob('*') if p.suffix.lower() in ('.tif','.vrt','.tiff'))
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
        family='/'.join(name.split('/')[:2])
        if name in whole_family:
            ignore.append(name);continue
        path=store/name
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
            if margin<=.00001:
                for leaf,rect in tiles:
                    l,b,r,t=max(box[0],rect.left),max(box[1],rect.bottom),min(box[2],rect.right),min(box[3],rect.top)
                    if r<=l or t<=b:continue
                    assert ds.crs.is_geographic,'Projected arc bounding box needs a source pixel check'
                    from rasterio.windows import from_bounds,Window
                    def samples(src):
                        win=from_bounds(l,b,r,t,src.transform)
                        x0=max(0,int(np.floor(win.col_off)));y0=max(0,int(np.floor(win.row_off)))
                        x1=min(src.width,int(np.ceil(win.col_off+win.width)));y1=min(src.height,int(np.ceil(win.row_off+win.height)))
                        ar=src.read(1,window=Window(x0,y0,x1-x0,y1-y0),masked=True)
                        return int((~np.ma.getmaskarray(ar)&np.isfinite(ar.data)).sum())
                    old=samples(ds)
                    if not old:continue
                    with rasterio.open(store/leaf) as active:n=samples(active)
                    if n:overlaps.append((name,leaf,old,n))
        checked.append(name)
    assert not overlaps,overlaps
    # The sparse legacy 24/74 banks have no TIFF. Read their actual native IDs.
    mf=load_json(store/'releases/northeastern-river-dry-banks-v1.json')
    banks=next(k for k in mf['files'] if k.endswith('/banks.npz'))
    assert file_identity(store/banks)==mf['files'][banks]
    with np.load(store/banks) as f:
        indices=np.unique(np.where(np.isfinite(f['height']))[0])
        old_bank_blocks=set('%d/%d'%tuple(p//96) for p in f['coords'][indices])
    assert old_bank_blocks.isdisjoint(blocks)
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
            assert approach_blocks.isdisjoint(blocks)
            extra.append(dict(terrain=name,owner_blocks=sorted(approach_blocks)))
            continue
        assert name.startswith('fjords/'),name
        other.add(str(path.parent.relative_to(terrain)))
    # Every prior whole-LP native subtotal for these blocks is independently zero.
    old=load_json(store/'restart/whole-LP/catalog-9db11b41cf5f/BUILD.json')
    with (store/old['land_coverage_table']).open(encoding='utf-8',newline='') as f:
        p={row['block']:int(row['distinct_50m_dry_samples']) for row in csv.DictReader(f) if row['block'] in blocks}
    assert set(p)==set(blocks)
    assert len(checked)==len(set(checked)) and not set(checked).intersection(ignore)
    cert=dict(status='PASS',production_release=this['release']['manifest'],blocks=blocks,unique_dry_samples=owned,
        unique_dry_area_km2=sum(v['dry']['area_km2'] for v in blocks.values()),numeric_geographic_bounds=list(bbox),
        all_other_terrain_rasters_checked=len(checked),other_terrain_by_family=counts,
        minimum_axis_gap_deg_by_family=ranges,zero_overlapping_rectangles=len(overlaps),
        source_list_sha256=hashlib.sha256(('\n'.join(checked)+'\n').encode()).hexdigest(),
        this_river_charts_excluded=ignore,superseded_terrain_excluded=excluded_versions,superseded_comparison=superseded_comparison,other_terrain_packets=len(packets),
        historical_fjord_packet_directories=sorted(other),sparse_approaches=extra,sparse_east_banks_blocks=sorted(old_bank_blocks),previous_census=p,
        cargo_bounds_yxyx=cargo_bound,cargo_geographic_strip_files=cargo['cargo_native_coordinate_files'],
        geographic_water_and_dry_areas=this['areas'])
    write(args.out/'UNION.json',cert)


if __name__=='__main__':dispatch(main)
