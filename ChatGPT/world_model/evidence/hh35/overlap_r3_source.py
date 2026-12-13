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
    pub=load_json(sorted(HERE.glob('export_r*/out/PUBLISHED.json'))[-1])
    checks=sorted(HERE.glob('verify_r*/out/CHECK.json'))
    assert checks
    checked=load_json(checks[-1])
    external=load_json(store/pub['release']['manifest'])
    resume=next(store/p for p in external['files'] if p.endswith('terrain-and-drainage.npz'))
    with np.load(resume) as f:
        coords=f['coords'];lat,lon,dy,dx=map(float,(f['lat'],f['lon'],f['dy'],f['dx']))
        h,w=f['subdivision'];marine=f['marine']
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
    from scipy.spatial import cKDTree
    from pyproj import Transformer
    from xml.etree import ElementTree
    with np.load(HERE.parent/'hd35/survey_r1/out/GEOGRAPHY.npz') as f:
        previous=np.argwhere(f['dry']|f['marine'])+f['bbox'][:2]
    rift_gap=float(cKDTree(previous).query(coords)[0].min()-np.sqrt(2.))
    assert rift_gap>1.
    catalog=load_json(store/'restart/whole-LP/catalog-9db11b41cf5f/BUILD.json')
    fjords=store/catalog['current_fjord_gis']
    with rasterio.open(fjords) as ds:
        convert=Transformer.from_crs(own_crs,ds.crs,always_xy=True)
        t=ds.transform
        assert t.a>0 and t.e<0 and t.b==0. and t.d==0.
    # All 16 boundary samples of each native square are enclosed with another
    # kilometre added on each side. Native sample length is under 2.3 km.
    projected=[]
    for share in np.linspace(0,1,5):
        for xs,ys in ((west+(e-west)*share,n),(west+(e-west)*share,s),(west,n+(s-n)*share),(e,n+(s-n)*share)):
            projected.append(convert.transform(xs,ys))
    pchart=np.array(projected)
    lo=pchart.min(axis=0)-1000.;hi=pchart.max(axis=0)+1000.
    # The first top-level rectangle covers the entire older VRT including its empty
    # interior. Descend through VRTs to the source TIFF footprints on the same polar grid.
    pending=[fjords];sources=set();visited=set()
    with rasterio.open(fjords) as ds:polar=ds.crs
    while pending:
        source=Path(pending.pop()).resolve()
        if source in visited:continue
        visited.add(source)
        if source.suffix.lower()!='.vrt':
            sources.add(source);continue
        for filename in ElementTree.parse(source).findall('.//VRTRasterBand[1]/*/SourceFilename'):
            item=Path(filename.text)
            pending.append((source.parent/item) if int(filename.get('relativeToVRT','0')) else item)
    assert len(sources)>=180
    projected_gap=np.inf
    for source in sorted(sources):
        with rasterio.open(source) as ds:
            assert CRS(ds.crs).equals(CRS(polar),ignore_axis_order=True)
            left,bottom,right,top=ds.bounds
        gx=np.maximum(0,np.maximum(lo[0]-right,left-hi[0]))
        gy=np.maximum(0,np.maximum(lo[1]-top,bottom-hi[1]))
        newgap=float(np.hypot(gx,gy).min());assert newgap>0,(source,newgap)
        projected_gap=min(projected_gap,newgap)
    from armcheck import compare
    northern=compare(store,HERE,coords,marine,lat,lon,dy,dx,h,w)
    islands=load_json(HERE.parent/'is35/survey_r2/out/SITES.json')['candidates']
    island_gap=np.inf
    for island in islands:
        y,x,yy,xx=island['box']
        ay=np.maximum(0.,np.maximum(coords[:,0]-.5-(yy-.5),y-.5-(coords[:,0]+.5)))
        ax=np.maximum(0.,np.maximum(coords[:,1]-.5-(xx-.5),x-.5-(coords[:,1]+.5)))
        island_gap=min(island_gap,float(np.hypot(ay,ax).min()))
    assert island_gap>0.
    canyon_results=sorted(HERE.parent.glob('wr35/verify_r*/out/CHECK.json'))
    for result in canyon_results:
        canyon=load_json(result)
        if 'terrain' not in canyon:continue
        with rasterio.open(store/canyon['terrain']) as ds:
            assert CRS(ds.crs).equals(CRS(own_crs),ignore_axis_order=True)
            left,bottom,right,top=ds.bounds
            assert np.all((west>right)|(e<left)|(n<bottom)|(s>top))
    write(args.out/'DISJOINT.json',dict(status='PASS',new_samples=checked['distinct_new_dry_samples'],
          northern_divergent_arm=northern,concurrent_island_extent_checks=len(islands),minimum_island_clearance_native=island_gap,
          contemporary_canyon_indices=len(canyon_results),
          native_footprints=len(coords),rift_district_minimum_clearance_native=rift_gap,active_fjord_chart_rectangles=len(sources),minimum_polar_rectangle_separation_m=projected_gap,ordinary_parcels=parcel_count,eastern_parcels=prior['installed']+len(corrections['complete'])+len(extra['complete']),
          eastern_rasters_including_prior_versions=eastern_count,all_rasters_including_prior_versions=len(files),
          minimum_geographic_rectangle_separation_native=min(gaps),nearest_historical_raster=nearest,
          prior_region_zero_dry_blocks=checked['prior_dry_in_physical_blocks'],
          scope='Complete geographic extent of each immutable GeoTIFF checked against all whole new native squares, including their edges and the new marine squares.'))
if __name__=='__main__':dispatch(main)
