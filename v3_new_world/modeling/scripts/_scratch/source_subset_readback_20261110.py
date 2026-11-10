"""Bounded single-source subset preparation and existing-sampler readback.
REUSE CHECK: searched source_grid/mosaic_before_average/from_bounds in the
Southland r4 and Iowa recipes. Reuse their lossless tiling and saved-array
checks, with one full source TIFF and configuration instead of fixed strips.
c1_dem_anchors_v9 remains the sampler; no production kernel or guard changes.
"""
from pathlib import Path
import contextlib, hashlib, json, math, os, sys, traceback, zipfile
import numpy as np
import rasterio
from rasterio.windows import Window, from_bounds
from pyproj import CRS, Transformer
import c1_dem_anchors_v9 as A

root=Path(__file__).resolve().parents[4]
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
cfg=read(sys.argv[1]);campaign=root/cfg['campaign'];out=campaign/'out';work=campaign/'work'
out.mkdir();work.mkdir()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
    with (out/name).open('x',encoding='utf-8') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
def fail(k,v,t):
    with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
    source_dir=root/cfg['acquisition'];m=read(source_dir/'manifest.json');archive=source_dir/'raw_gis_assets.zip'
    assert m['download_complete'] and sha(archive)==m['archive_sha256']
    row=next(r for r in m['assets'] if r['id']==cfg['asset_id']);assert row['bytes']==cfg['expected_bytes']
    with zipfile.ZipFile(archive) as z, z.open(row['member']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
    target=CRS.from_proj4(f"+proj=aeqd +lat_0={cfg['centre'][0]} +lon_0={cfg['centre'][1]} +datum=WGS84 +units=m +no_defs")
    repack=out/'source_subset_tiles.zip';members=[];tiles=[]
    with rasterio.open('/vsizip/'+archive.as_posix()+'/'+row['member']) as ds,zipfile.ZipFile(repack,'x',compression=zipfile.ZIP_STORED) as destzip:
        assert ds.count==1 and ds.dtypes==('float32',) and ds.crs.to_epsg()==cfg['epsg']
        assert ds.res==(cfg['source_step_m'],cfg['source_step_m']) and ds.tags().get('AREA_OR_POINT')=='Area'
        t=Transformer.from_crs(target,ds.crs,always_xy=True);half=27000
        xy=[t.transform(x,y) for q in np.linspace(-half,half,101) for x,y in [(q,-half),(q,half),(-half,q),(half,q)]]
        bbox=[min(p[0] for p in xy),min(p[1] for p in xy),max(p[0] for p in xy),max(p[1] for p in xy)]
        w=from_bounds(*bbox,ds.transform);c0,r0=math.floor(w.col_off),math.floor(w.row_off)
        c1,r1=math.ceil(w.col_off+w.width),math.ceil(w.row_off+w.height)
        assert 0<=c0<c1<=ds.width and 0<=r0<r1<=ds.height
        cuts=[r0,(r0+r1)//2,r1];cols=[c0,(c0+c1)//2,c1]
        for iy,(lo,hi) in enumerate(zip(cuts[:-1],cuts[1:])):
            for ix,(left,right) in enumerate(zip(cols[:-1],cols[1:])):
                win=Window(left,lo,right-left,hi-lo);data=ds.read(1,window=win,masked=True)
                assert data.size<=20_000_000 and not np.ma.getmaskarray(data).any() and np.isfinite(data).all()
                with rasterio.io.MemoryFile() as mem:
                    with mem.open(driver='GTiff',width=right-left,height=hi-lo,count=1,dtype='float32',crs=ds.crs,
                            transform=ds.window_transform(win),nodata=ds.nodata,compress='deflate',predictor=3) as d:
                        d.write(data.data,1);d.update_tags(AREA_OR_POINT='Area')
                    with mem.open() as d:assert np.array_equal(d.read(1),data.data)
                    blob=mem.read()
                name=f'tile_{iy}_{ix}.tif';digest=hashlib.sha256(blob).hexdigest();destzip.writestr(name,blob)
                members.append(dict(member=name,sha256=digest,crs=ds.crs.to_string(),registration='Area'))
                tiles.append(dict(member=name,pixel_window=[left,lo,right,hi],decoded_equal=True,cells=int(data.size)))
        header=dict(shape=list(ds.shape),bounds=list(ds.bounds),crs=ds.crs.to_string(),step_m=list(ds.res),nodata=ds.nodata)
    source=dict(id=cfg['id'],format='gdal_average_geotiff_zip',path=str(repack),sha256=sha(repack),
        centre_wgs84=cfg['centre'],vertical_datum=cfg['vertical_datum'],mosaic_before_average=True,members=members)
    save('REPACK.json',dict(original_archive_sha256=m['archive_sha256'],original_member_sha256=row['sha256'],
        original_header=header,source_bbox_m=bbox,outer_integer_window=[c0,r0,c1,r1],boundary_samples=404,
        method='Lossless native integer windows covering the fixed 54 km AEQD square; no resampling',tiles=tiles,source=source))
    support,geo=A.source_grid(source,53.0,0.025,{},collar_km=1.5)
    assert support.shape==(2120,2120) and np.isfinite(support).all();view=support[60:-60,60:-60]
    grids={}
    for label,array in [('view',view),('support',support)]:
        p=out/(label+'.npz')
        with p.open('xb') as f:np.savez_compressed(f,height_m=array.astype('float32'));f.flush();os.fsync(f.fileno())
        with np.load(p) as f:assert np.array_equal(f['height_m'],array.astype('float32'))
        grids[label]=dict(path=str(p),sha256=sha(p),shape=list(array.shape),saved_array_equal=True)
    gx=np.diff(view,axis=1)/25;gy=np.diff(view,axis=0)/25
    save('READBACK.json',dict(status='SOURCE_GRID_READBACK_EVIDENCE_NOT_ELIGIBILITY',id=cfg['id'],source=source,
        centre_wgs84=cfg['centre'],view_km=50,step_m=25,collar_km=1.5,grids=grids,geometry=geo,
        stats=dict(min_m=float(view.min()),max_m=float(view.max()),relief_range_m=float(np.ptp(view)),
          p5_m=float(np.percentile(view,5)),p50_m=float(np.percentile(view,50)),p95_m=float(np.percentile(view,95)),
          texture_slope_rms=float(np.sqrt(np.mean(gx**2)+np.mean(gy**2)))),sampler_sha256=sha(Path(A.__file__)),
        source_limitations=cfg['limitations'],mask_round_held=True,eligible=False,terrain_attempts=0,layouts=0))
    print('Fixed 50 km view and 1.5 km collar read back exactly',flush=True)
