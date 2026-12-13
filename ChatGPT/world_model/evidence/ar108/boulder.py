"""Inspect the author-designated Boulder terrain with native USGS DEM windows.

Local GPX lines locate sites, not river beds. No reference height is used as
LP geometry, a seed, a numerical calibration or a production terrain input.
"""
import json,math,os,shutil,urllib.request
from pathlib import Path
from datetime import datetime,timezone
import certifi
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.warp import reproject,transform_bounds
from rasterio.windows import from_bounds,Window,transform as window_transform
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity

WINDOWS=[
    ('boulder',[-105.370,39.984,-105.210,40.055],
     ['COTREX - named trails/Boulder-Canyon-Trail -- 14525.gpx',
      'COTREX - named trails/Boulder-Creek-Path -- 20211.gpx',
      'Boulder County Parks and Open Space/Betasso-Link -- Betasso.gpx']),
    ('eldorado',[-105.355,39.897,-105.212,39.966],
     ['COTREX - named trails/Eldorado-Canyon-Trail -- 5920.gpx',
      'COTREX - named trails/Streamside-Trail -- 6287.gpx',
      'City of Boulder OSMP/South-Boulder-Creek-West -- 210.gpx',
      'Boulder County Parks and Open Space/Walker-Ranch-Loop -- Walker-Ranch.gpx']),
    ('st_vrain',[-105.375,40.169,-105.225,40.251],
     ['Boulder County Parks and Open Space/Button-Rock -- Hall-Ranch.gpx',
      'COTREX - named trails/Longmont-Dam-Road -- 19943.gpx',
      'COTREX - named trails/LaVerne-Johnson-Park-Loop-Trail -- 27637.gpx',
      'Boulder County Parks and Open Space/Nighthawk -- Hall-Ranch.gpx'])]


def save(path,data):path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


def head(url):
    request=urllib.request.Request(url,method='HEAD',headers={'User-Agent':'Cearoi-author-reference-inspection/1.0'})
    with urllib.request.urlopen(request,timeout=25) as response:
        return dict(url=url,etag=response.headers['ETag'],bytes=int(response.headers['Content-Length']),
            modified=response.headers.get('Last-Modified'),version=response.headers.get('x-amz-version-id'))


def write_tif(path,z,crs,transform,nodata):
    with rasterio.open(path,'w',driver='GTiff',width=z.shape[1],height=z.shape[0],count=1,
        dtype='float32',crs=crs,transform=transform,nodata=nodata,compress='deflate',predictor=3) as ds:
        ds.write(z.astype('float32'),1);ds.set_band_unit(1,'m')


def main(a):
    assert declared.record()['declaration']['no_world_region']
    ca=a.work/'ca.pem';shutil.copyfile(certifi.where(),ca)
    os.environ.update(CURL_CA_BUNDLE=str(ca),GDAL_CURL_CA_BUNDLE=str(ca),GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',
        GDAL_HTTP_MAX_RETRY='0',GDAL_HTTP_TIMEOUT='35',GDAL_HTTP_CONNECTTIMEOUT='10',GDAL_NUM_THREADS='1')
    local=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Boulder County Hiking Trails')
    sources={};records=[]
    for name,bounds,tracks in WINDOWS:
        dest=a.out/name;dest.mkdir()
        requested=transform_bounds('EPSG:4326','EPSG:32613',*bounds,densify_pts=41)
        left,bottom=np.floor(np.array(requested[:2])/50.)*50.
        right,top=np.ceil(np.array(requested[2:])/50.)*50.
        width=int(round((right-left)/50.));height=int(round((top-bottom)/50.))
        target=np.full((height,width),-9999.,np.float32);out_transform=from_origin(left,top,50.,50.)
        geographic=transform_bounds('EPSG:32613','EPSG:4326',left,bottom,right,top,densify_pts=41)
        crops=[]
        for north in range(math.floor(geographic[1])+1,math.ceil(geographic[3])+1):
            tile=f'n{north:02d}w106'
            url=f'https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/{tile}/USGS_13_{tile}.tif'
            if tile not in sources:
                sources[tile]=head(url);save(a.out/'SOURCES.json',sources)
            info=sources[tile]
            with rasterio.Env(GDAL_HTTP_HEADERS='If-Match: '+info['etag']),rasterio.open('/vsicurl/'+url) as src:
                assert src.count==1 and src.dtypes[0]=='float32' and src.crs.is_geographic
                assert all(abs(abs(value)*3600-1/3)<.0001 for value in src.res)
                assert src.scales[0]==1 and src.offsets[0]==0
                raw_bounds=transform_bounds('EPSG:4326',src.crs,*geographic,densify_pts=41)
                clipped=(max(raw_bounds[0],src.bounds.left),max(raw_bounds[1],src.bounds.bottom),
                    min(raw_bounds[2],src.bounds.right),min(raw_bounds[3],src.bounds.top))
                if clipped[0]>=clipped[2] or clipped[1]>=clipped[3]:continue
                fraction=from_bounds(*clipped,src.transform)
                x0=max(0,math.floor(fraction.col_off)-2);y0=max(0,math.floor(fraction.row_off)-2)
                x1=min(src.width,math.ceil(fraction.col_off+fraction.width)+2)
                y1=min(src.height,math.ceil(fraction.row_off+fraction.height)+2)
                window=Window(x0,y0,x1-x0,y1-y0)
                # Exact native pixels, no out_shape and no overview resampling.
                native=src.read(1,window=window);native_transform=window_transform(window,src.transform)
                native_path=dest/(tile+'-native.tif')
                write_tif(native_path,native,src.crs,native_transform,src.nodata)
                comparison=np.full(target.shape,-9999.,np.float32)
                reproject(native,comparison,src_transform=native_transform,src_crs=src.crs,src_nodata=src.nodata,
                    dst_transform=out_transform,dst_crs='EPSG:32613',dst_nodata=-9999.,resampling=Resampling.average,num_threads=1)
                use=(target==-9999.)&(comparison!=-9999.);target[use]=comparison[use]
                crops.append(dict(tile=tile,path=str(native_path),identity=file_identity(native_path),
                    shape=list(native.shape),source_window=[x0,y0,x1-x0,y1-y0],native_transform=list(native_transform),
                    crs_wkt=src.crs.to_wkt(),native_resolution=list(src.res),nodata=src.nodata,
                    source_tags=src.tags(),band_tags=src.tags(1),assigned_50m_cells=int(use.sum())))
                print(name,tile,'native',native.shape,'assigned',int(use.sum()),flush=True)
        assert np.isfinite(target).all() and np.all(target!=-9999.) and 1000.<target.min()<target.max()<5000.
        comparison_path=dest/'TERRAIN-50M.tif';write_tif(comparison_path,target,'EPSG:32613',out_transform,-9999.)
        with rasterio.open(comparison_path) as ds:
            assert ds.res==(50.,50.) and np.array_equal(ds.read(1),target)
        track_records=[]
        import xml.etree.ElementTree as ET
        for relative in tracks:
            path=local/relative;tree=ET.parse(path)
            points=tree.findall('.//{*}trkpt');xy=np.array([[float(p.attrib['lon']),float(p.attrib['lat'])] for p in points])
            track_records.append(dict(path=str(path),identity=file_identity(path),points=len(points),
                elevation_points=sum(p.find('{*}ele') is not None for p in points),
                bounds_wsen=[float(xy[:,0].min()),float(xy[:,1].min()),float(xy[:,0].max()),float(xy[:,1].max())],
                role='trail locator only; not a thalweg, canyon boundary or elevation survey'))
        record=dict(name=name,requested_wsen=bounds,comparison_bounds_utm13=[left,bottom,right,top],
            shape=list(target.shape),range_m=[float(target.min()),float(target.max())],native_crops=crops,
            comparison=dict(path=str(comparison_path),**file_identity(comparison_path)),tracks=track_records,
            source_use='Author-designated visual detail benchmark; no LP height transfer, seed, fitted numbers or calibration.',
            limitations=['1/3 arc-second source, not 1 m lidar or native 50 m measurement.',
                'Native pixels area-averaged in EPSG32613 at 50 m; roads, water and works have not been separately masked.',
                'Trail coverage is partial; complete through-canyon continuity must be inspected on the surface, not inferred from tracks.',
                'Not a qualified numerical bank or proof of canyon/mesa or alpine equivalence.'])
        records.append(record);save(a.out/'BOULDER-REFERENCES.json',dict(status='REFERENCE_INSPECTION',records=records,
            provider='USGS 3DEP seamless bare-earth DEM',native_sampling='1/3 arc-second',
            comparison_resampling='native source pixels area-averaged onto 50 m UTM13; no COG overviews',
            author_target='Boulder County mountain front and through-canyons into plains',
            terrain_acceptance=False,world_cells=0,production_expansion_held=True,
            acquired_utc=datetime.now(timezone.utc).isoformat()))
    for tile,info in sources.items():assert head(info['url'])['etag']==info['etag']
    save(a.out/'SOURCES.json',sources)
    print('Three source windows saved and checked; no LP geometry or numerical qualification.')


if __name__=='__main__':dispatch(main)
