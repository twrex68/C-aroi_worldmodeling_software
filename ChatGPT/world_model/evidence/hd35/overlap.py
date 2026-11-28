"""Reopen historical geographic chart extents and compare them with each complete native footprint."""
import os
from pathlib import Path

import numpy as np
import rasterio
from pyproj import CRS
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    pub=load_json(HERE/'export_r1/out/PUBLISHED.json')
    checked=load_json(HERE/'verify_r2/out/CHECK.json')
    external=load_json(store/pub['release']['manifest'])
    resume=next(store/p for p in external['files'] if p.endswith('terrain-and-drainage.npz'))
    with np.load(resume) as f:
        coords=f['coords'];lat,lon,dy,dx=map(float,(f['lat'],f['lon'],f['dy'],f['dx']))
        h,w=f['subdivision']
    n=lat-(coords[:,0]-.5)*h*dy;s=n-h*dy
    west=lon+(coords[:,1]-.5)*w*dx;e=west+w*dx
    with rasterio.open(store/pub['vrt']) as raster:own_crs=raster.crs
    present=set(checked['contributing_dry_by_block'])
    east=load_json(HERE.parent/'le34/regional_r1/out/EASTERN.json')
    prior=load_json(store/east['previous_index'])
    corrections=load_json(store/east['corrected_index'])
    extra=load_json(HERE.parent/'ec35/verify_r5/out/VERIFIED.json')
    assert len(corrections['complete'])==16 and prior['installed']==176 and len(extra['complete'])==5
    assert not present.intersection(east['dry_samples_by_block'])
    assert not present.intersection(site['block'] for site in extra['complete'].values())
    files=set()
    def add_manifests(table):
        for release,ref in table.items():
            file=store/'releases'/release
            assert file_identity(file)==ref
            sheet=load_json(file)
            files.update(name for name in sheet['files'] if name.endswith('.tif'))
    add_manifests(prior['source_manifests'])
    for site in corrections['complete'].values():files.add(site['terrain'])
    for site in extra['complete'].values():
        for chart in site['charts']:files.add(chart['terrain'])
    eastern_count=len(files)
    parcel_count=0
    for direction in ('la33','ln33'):
        ordinary=load_json(HERE.parent/f'lc34/verify_r1/out/{direction}/VERIFIED.json')
        parcel_count+=ordinary['installed']
        assert not present.intersection(ordinary['dry_samples_by_block'])
        add_manifests(ordinary['immutable_manifests'])
    assert parcel_count==586
    gaps=[]
    nearest=None
    for name in sorted(files):
        with rasterio.open(store/name) as src:
            assert src.crs and src.crs.is_geographic and own_crs.is_geographic
            # GeoTIFF x and y are longitude and latitude. The VRT declares those axes
            # in that order while older geographic CRS records declare latitude first.
            assert CRS(src.crs).equals(CRS(own_crs),ignore_axis_order=True),name
            left,bottom,right,top=src.bounds
            assert -181<left<right<181 and -91<bottom<top<91
            delta_y=np.maximum.reduce([s-top,bottom-n,np.zeros_like(s)])/(h*dy)
            delta_x=np.maximum.reduce([west-right,left-e,np.zeros_like(e)])/(w*dx)
            gap=np.hypot(delta_y,delta_x).min()
            assert gap>1.e-8,(name,gap)
            if not gaps or gap<min(gaps):nearest=name
            gaps.append(float(gap))
    write(args.out/'DISJOINT.json',dict(status='PASS',new_samples=checked['distinct_new_dry_samples'],
          native_footprints=len(coords),ordinary_parcels=parcel_count,eastern_parcels=prior['installed']+len(corrections['complete'])+len(extra['complete']),
          eastern_rasters_including_prior_versions=eastern_count,all_rasters_including_prior_versions=len(files),
          minimum_geographic_rectangle_separation_native=min(gaps),nearest_historical_raster=nearest,
          prior_region_zero_dry_blocks=checked['prior_dry_in_physical_blocks'],
          scope='Complete geographic extent of each immutable GeoTIFF checked against all whole new native squares, including their edges and the new marine squares.'))
if __name__=='__main__':dispatch(main)
