"""Read back fixed WCS tiles and reuse the installed 25 m source sampler.
REUSE CHECK: source_subset_readback_20261110 supplies saved-grid equality;
verify_wcs_delivery_20261110 supplies archive/raster checks. Existing source_grid
v9 performs mosaic-before-average with its 20M-member/80M-mosaic bounds intact.
"""
from pathlib import Path
import hashlib,json,os,sys,zipfile
import numpy as np
import rasterio
import c1_dem_anchors_v9 as A
root=Path(__file__).resolve().parents[4]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
cfg=read(Path(sys.argv[1]));campaign=root/cfg['campaign'];out=campaign/'out';out.mkdir();(campaign/'work').mkdir()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,obj):
    with (out/name).open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
    assert read(out/name)==obj
acq=root/cfg['acquisition'];m=read(acq/'manifest.json');archive=acq/'raw_gis_assets.zip'
assert (m['download_complete'] or cfg.get('allow_partial',False)) and sha(archive)==m['archive_sha256']
plan=read(root/cfg['preflight']);expected={e['id']:e for e in plan['strips']};checks=[];members=[]
with zipfile.ZipFile(archive) as z:
    assert set(z.namelist())=={r['member'] for r in m['assets']}
    for row in m['assets']:
        e=expected[row['id']]
        with z.open(row['member']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
        with rasterio.open('/vsizip/'+archive.as_posix()+'/'+row['member']) as d:
            a=d.read(1,masked=True);invalid=int((np.ma.getmaskarray(a)|~np.isfinite(a.data)).sum())
            assert list(d.bounds)==e['bounds'] and list(d.shape)==e['shape'] and d.res==(8,8)
            assert d.count==1 and d.dtypes==('float32',) and d.crs.to_epsg()==plan['epsg'] and d.tags().get('AREA_OR_POINT')=='Area'
            checks.append(dict(id=row['id'],sha256=row['sha256'],bounds=list(d.bounds),shape=list(d.shape),invalid_cells=invalid,min_m=float(a.min()),max_m=float(a.max())))
            members.append(dict(member=row['member'],sha256=row['sha256'],crs=d.crs.to_string(),registration='Area'))
missing=sorted(set(expected)-{r['id'] for r in checks});invalid=sum(r['invalid_cells'] for r in checks)
save('DELIVERY_READBACK.json',dict(archive_sha256=m['archive_sha256'],rasters=checks,missing_tiles=missing,
    invalid_cells=invalid,eligible=False,limitations=cfg['limitations']))
assert invalid==0
if cfg['make_grids']:
    assert m['download_complete'] and not missing
    source=dict(id=cfg['id'],format='gdal_average_geotiff_zip',path=str(archive),sha256=m['archive_sha256'],
        centre_wgs84=plan['centre_wgs84'],vertical_datum=plan['vertical_datum'],mosaic_before_average=True,members=members)
    support,geo=A.source_grid(source,53.0,0.025,{},collar_km=1.5)
    assert support.shape==(2120,2120) and np.isfinite(support).all();view=support[60:-60,60:-60];grids={}
    for name,array in [('view',view),('support',support)]:
        p=out/(name+'.npz')
        with p.open('xb') as f:np.savez_compressed(f,height_m=array.astype('float32'));f.flush();os.fsync(f.fileno())
        with np.load(p) as f:assert np.array_equal(f['height_m'],array.astype('float32'))
        grids[name]=dict(path=str(p),sha256=sha(p),shape=list(array.shape),saved_array_equal=True)
    gx=np.diff(view,axis=1)/25;gy=np.diff(view,axis=0)/25
    save('READBACK.json',dict(status='SOURCE_GRID_READBACK_EVIDENCE_NOT_ELIGIBILITY',id=cfg['id'],source=source,
        view_km=50,step_m=25,collar_km=1.5,grids=grids,geometry=geo,sampler_sha256=sha(Path(A.__file__)),
        stats=dict(min_m=float(view.min()),max_m=float(view.max()),relief_range_m=float(np.ptp(view)),
            p5_m=float(np.percentile(view,5)),p50_m=float(np.percentile(view,50)),p95_m=float(np.percentile(view,95)),
            texture_slope_rms=float(np.sqrt(np.mean(gx**2)+np.mean(gy**2)))),
        limitations=cfg['limitations'],eligible=False,mask_round_held=True,terrain_attempts=0,layouts=0))
print(json.dumps(dict(tiles=len(checks),missing=len(missing),grids=cfg['make_grids'])))
