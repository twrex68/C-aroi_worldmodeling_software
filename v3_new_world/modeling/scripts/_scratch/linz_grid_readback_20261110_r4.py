"""Read back the Southland acquisition using the existing 25 m source sampler.
REUSE CHECK: iowa_grid_readback_20261109 and c1_dem_anchors_v9.source_grid.
Mosaic delivery strips before averaging so their seam has complete support.
Read 53 km, then retain its central 50 km view and the 1.5 km collar separately.
No reference eligibility, imagery screening, exclusion mask or terrain attempt.
"""
from pathlib import Path
import contextlib, hashlib, json, os, sys, traceback, zipfile
import numpy as np
import rasterio
from pyproj import CRS, Transformer
from rasterio.enums import Resampling
from rasterio.windows import Window, from_bounds
from rasterio.warp import reproject
import c1_dem_anchors_v9 as A

root=Path(__file__).resolve().parents[4]; ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
campaign=ev/'linz_grid_readback_20261110_r4'
out=campaign/'out'; work=campaign/'work'; out.mkdir(); work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p, obj):
    with p.open('x',encoding='utf-8') as f:
        json.dump(obj,f,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist())
        f.flush();os.fsync(f.fileno())
def failure(k,v,t):
    with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=failure
def retain(name,z):
    p=out/name
    with p.open('xb') as f:np.savez_compressed(f,height_m=z.astype('float32'));f.flush();os.fsync(f.fileno())
    with np.load(p) as f:assert np.array_equal(f['height_m'],z.astype('float32'))
    return dict(path=str(p),sha256=sha(p),shape=list(z.shape),dtype='float32',saved_array_equal=True)

with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
    rb=read(ev/'linz_acquisition_20261110/out/READBACK.json')
    assert rb['status']=='SOUTHLAND_ACQUIRED_NOT_QUALIFIED' and sha(rb['archive'])==rb['archive_sha256']
    archive=Path(rb['archive']).as_posix(); strips=[r for r in rb['members'] if r['spacing_m']==8]
    assert len(strips)==2
    source=dict(id='nz_southland_downs',format='gdal_average_geotiff_zip',path=rb['archive'],
        sha256=rb['archive_sha256'],centre_wgs84=[-46.1,168.6],vertical_datum='NZVD2016',mosaic_before_average=True,
        members=[dict(member=r['member'],sha256=r['sha256'],crs='EPSG:2193',registration='Area') for r in strips])
    checks=[]
    for r in rb['members']:
        with rasterio.open('/vsizip/'+archive+'/'+r['member']) as ds:
            assert ds.count==1 and ds.dtypes==('float32',)
            actual=CRS.from_wkt(ds.crs.to_wkt()); standard=CRS.from_epsg(2193)
            definition=actual.to_json_dict()
            assert definition['id']==dict(authority='EPSG',code=2193)
            inverse_flattening_delta=actual.ellipsoid.inverse_flattening-standard.ellipsoid.inverse_flattening
            assert abs(inverse_flattening_delta)<1e-10
            canonical=standard.to_json_dict()
            assert definition['type']==canonical['type']=='ProjectedCRS'
            assert definition['conversion']['method']==canonical['conversion']['method']
            assert definition['conversion']['parameters']==canonical['conversion']['parameters']
            db,cb=definition['base_crs'],canonical['base_crs']
            assert db['id']==cb['id'] and db['coordinate_system']==cb['coordinate_system']
            assert db['datum']['type']==cb['datum']['type'] and db['datum']['name']==cb['datum']['name']
            assert actual.ellipsoid.semi_major_metre==standard.ellipsoid.semi_major_metre
            assert definition['coordinate_system']['subtype']=='Cartesian'
            assert [(a['direction'],a['unit']) for a in definition['coordinate_system']['axis']]==[('east','metre'),('north','metre')]
            # Semantic fields and numerical transforms are checked explicitly.
            # No CRS value or raster is changed to satisfy an identifier lookup.
            ta=Transformer.from_crs(actual,4326,always_xy=True)
            tb=Transformer.from_crs(standard,4326,always_xy=True)
            xy=[(x,y) for x in np.linspace(ds.bounds.left,ds.bounds.right,5)
                       for y in np.linspace(ds.bounds.bottom,ds.bounds.top,5)]
            transform_delta=max(abs(u-v) for p in xy for u,v in zip(ta.transform(*p),tb.transform(*p)))
            assert transform_delta<1e-12
            for member in source['members']:
                if member['member']==r['member']: member['crs']=ds.crs.to_string()
            assert list(ds.bounds)==r['bbox_nztm'] and [ds.width,ds.height]==r['size']
            assert ds.res==(r['spacing_m'],r['spacing_m'])
            data=ds.read(1,masked=True); valid=(~np.ma.getmaskarray(data))&np.isfinite(data.data)
            assert valid.any()
            checks.append(dict(id=r['id'],bounds=list(ds.bounds),shape=list(ds.shape),spacing_m=list(ds.res),
                valid_cells=int(valid.sum()),total_cells=int(data.size),min_m=float(data[valid].min()),max_m=float(data[valid].max()),
                registration=ds.tags().get('AREA_OR_POINT'),nodata=ds.nodata,
                inverse_flattening_delta=inverse_flattening_delta,checked_transform_points=25,max_transform_delta_degrees=transform_delta))
    save(out/'RASTER_CHECKS.json',dict(rasters=checks,interpretation='Single-band elevations, not RGB or hillshade. Coverage tested separately.'))
    # Retile without resampling to satisfy the existing 20-million-cell member
    # guard. Decode each new TIFF and require every float to equal its source.
    repack=out/'delivery_tiles.zip';members=[];tile_checks=[]
    with zipfile.ZipFile(repack,'x',compression=zipfile.ZIP_STORED) as archive_out:
        for r in strips:
            with rasterio.open('/vsizip/'+archive+'/'+r['member']) as ds:
                cuts=[0,ds.height//2,ds.height]
                for part,(lo,hi) in enumerate(zip(cuts[:-1],cuts[1:])):
                    window=Window(0,lo,ds.width,hi-lo);data=ds.read(1,window=window)
                    assert data.size<=20_000_000
                    with rasterio.io.MemoryFile() as mem:
                        with mem.open(driver='GTiff',width=ds.width,height=hi-lo,count=1,dtype='float32',
                                crs=ds.crs,transform=ds.window_transform(window),compress='deflate',predictor=3) as dest:
                            dest.write(data,1);dest.update_tags(AREA_OR_POINT='Area')
                        with mem.open() as check:
                            assert np.array_equal(check.read(1),data)
                            wkt=check.crs.to_string()
                        content=mem.read()
                    name=r['id']+'_'+str(part)+'.tif';digest=hashlib.sha256(content).hexdigest()
                    archive_out.writestr(name,content)
                    members.append(dict(member=name,sha256=digest,crs=wkt,registration='Area'))
                    tile_checks.append(dict(member=name,source_member=r['member'],row_window=[lo,hi],
                                            cells=int(data.size),sha256=digest,decoded_equal=True))
    source.update(path=str(repack),sha256=sha(repack),members=members)
    save(out/'REPACK.json',dict(method='Lossless integer row-window tiling, no resampling',
        source_archive_sha256=rb['archive_sha256'],output_archive_sha256=source['sha256'],tiles=tile_checks))
    support,geo=A.source_grid(source,53.0,0.025,{},collar_km=1.5)
    assert support.shape==(2120,2120) and np.isfinite(support).all()
    z=support[60:-60,60:-60];assert z.shape==(2000,2000)
    grids=dict(view=retain('nz_southland_downs_50km.npz',z),support=retain('nz_southland_downs_53km.npz',support))
    # Independent local comparison: average the locked native tile to the exact
    # delivered 8 m grid. Different filters make this evidence, not a pass gate.
    native=next(r for r in rb['members'] if r['spacing_m']==1)
    with rasterio.open('/vsizip/'+archive+'/'+native['member']) as ns:
        cx,cy=(ns.bounds.left+ns.bounds.right)/2,(ns.bounds.bottom+ns.bounds.top)/2
        sr=next(r for r in strips if r['bbox_nztm'][0]<cx<r['bbox_nztm'][2] and r['bbox_nztm'][1]<cy<r['bbox_nztm'][3])
        with rasterio.open('/vsizip/'+archive+'/'+sr['member']) as ds:
            win=from_bounds(ns.bounds.left+16,ns.bounds.bottom+16,ns.bounds.right-16,min(ns.bounds.top-16,ds.bounds.top-16),ds.transform)
            c0,r0=int(np.ceil(win.col_off)),int(np.ceil(win.row_off))
            c1,r1=int(np.floor(win.col_off+win.width)),int(np.floor(win.row_off+win.height))
            window=Window(c0,r0,c1-c0,r1-r0); delivered=ds.read(1,window=window,masked=True)
            avg=np.full(delivered.shape,np.nan)
            reproject(rasterio.band(ns,1),avg,src_crs=ns.crs,src_transform=ns.transform,src_nodata=ns.nodata,
                dst_crs=ds.crs,dst_transform=ds.window_transform(window),dst_nodata=np.nan,resampling=Resampling.average)
            assert np.isfinite(avg).all() and not np.ma.getmaskarray(delivered).any()
            delta=delivered.data-avg
            comparison=dict(cells=int(delta.size),bias_m=float(delta.mean()),rms_m=float(np.sqrt(np.mean(delta**2))),
                p95_abs_m=float(np.percentile(abs(delta),95)),max_abs_m=float(abs(delta).max()),
                meaning='Provider 3 m overview bilinear 8 m delivery minus native 1 m tile averaged to the same 8 m cells; one local sample, no acceptance threshold.')
    gx=np.diff(z,axis=1)/25;gy=np.diff(z,axis=0)/25
    save(out/'READBACK.json',dict(status='SOUTHLAND_GRID_READBACK_EVIDENCE_NOT_ELIGIBILITY',id='nz_southland_downs',
        centre_wgs84=[-46.1,168.6],view_km=50,step_m=25,collar_km=1.5,grids=grids,source=source,
        crs_note='Provider WKT retained. NZTM projection parameters, NZGD2000 datum, metre units and Easting/Northing axes checked explicitly; ellipsoid inverse-flattening difference below 1e-10. Twenty-five coordinate-transform points checked per raster; strict CRS equality was false.',
        geometry=geo,central_view_crop_pixels=[60,60,2060,2060],delivery_rasters=checks,native_sample_comparison=comparison,
        stats=dict(min_m=float(z.min()),max_m=float(z.max()),relief_range_m=float(np.ptp(z)),
          p5_m=float(np.percentile(z,5)),p50_m=float(np.percentile(z,50)),p95_m=float(np.percentile(z,95)),
          texture_slope_rms=float(np.sqrt(np.mean(gx**2)+np.mean(gy**2)))),sampler_sha256=sha(A.__file__),
        terrain_attempts=0,layouts=0,physical_steps=0,mask_round_held=True,eligible=False,
        limitations=['Current LINZ layer version is not asserted identical to the council service.',
          'Native 1 m source -> provider 3 m overview -> 8 m delivery -> retained 25 m; overview filtering unqualified.',
          'Native sample is a local comparison, not whole-footprint accuracy or morphological qualification.',
          'Scientific imagery, geology, exclusion masks, variety/no-copy checks and author confirmation remain pending.']))
    print('Southland 25 m grid and collar read back exactly',comparison,flush=True)
