"""REUSE CHECK: anchors v4 owns comparison geometry and saved-source identity.
The approved October GIS pilot already supplies Rasterio/PROJ. Extend anchors
with its virtual-warp API, not another projection implementation. Legacy raw
TIFF/terrain sampling stays unchanged. Lazy terrain imports permit GIS-only
reading without installing Numba or emulating scientific kernels.
Sources: Rasterio virtual-warping docs and GDAL RFC33 (Point geotransforms).
All terrain subclasses still require 6-12 qualified varied Earth examples;
this source reader cannot qualify a bank or authorize shaping by itself.
"""
from pathlib import Path
import ast, hashlib

root=Path(__file__).resolve().parents[1]
raw=(root/'c1_dem_anchors_v4.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='1338c618b9fbbfab9a984918367b0a84b20687f11522dbf45ee4783bdc588da6'
s=raw.decode('utf-8')
for line in ('import cearoi_erosion_v4 as E4\n','import cearoi_f5_metrics_v1 as F5\n',
             'import cearoi_f5_metrics_v3 as F5V2\n','import cearoi_s12_sheet_geom_v1 as SHEET\n'):
    assert s.count(line)==1; s=s.replace(line,'')
s=s.replace('def metrics(z, s, mask, land, outlets):\n','def metrics(z, s, mask, land, outlets):\n    import cearoi_erosion_v4 as E4\n    import cearoi_f5_metrics_v1 as F5\n',1)
s=s.replace("    elif record['format'] == 'cearoi_native_npy':\n","    elif record['format'] == 'cearoi_native_npy':\n        import cearoi_s12_sheet_geom_v1 as SHEET\n",1)
s=s.replace('    task_path=Path(task_path).resolve(strict=True); report_path=Path(report_path)',
            '    import cearoi_f5_metrics_v3 as F5V2\n    task_path=Path(task_path).resolve(strict=True); report_path=Path(report_path)',1)
s=s.replace('def source_grid(record, size_km, step_km, cache, collar_km=15.):',
            'def _legacy_source_grid(record, size_km, step_km, cache, collar_km=15.):',1)
extension=r'''

def source_grid(record, size_km, step_km, cache, collar_km=15.):
    if record['format'] != 'gdal_average_geotiff_zip':
        return _legacy_source_grid(record,size_km,step_km,cache,collar_km)
    return projected_source_grid(record,size_km,step_km,cache)


def projected_source_grid(record,size_km,step_km,cache):
    """Explicit diagnostic average-warp, identical method for each donor.

    GDAL already translates Point registration into its corner transform.
    Do not add another half-pixel correction. First valid source wins at
    overlaps; disagreement is measured, not smoothed away or called passing.
    No terrain generation, bank qualification or vertical-datum conversion.
    """
    import rasterio
    from rasterio.vrt import WarpedVRT
    from rasterio.enums import Resampling
    from rasterio.transform import from_origin
    from pyproj import CRS, Transformer, Geod
    path=_checked_asset(record,cache)
    north,east=_grid(size_km,step_km); shape=north.shape
    lat0,lon0=map(float,record['centre_wgs84'])
    _need(-85<lat0<85 and -180<=lon0<=180,'bounded nonpolar Earth centre required')
    target=CRS.from_proj4(f'+proj=aeqd +lat_0={lat0} +lon_0={lon0} +datum=WGS84 +units=m +no_defs')
    transform=from_origin(-size_km*500,size_km*500,step_km*1000,step_km*1000)
    result=np.full(shape,np.nan,dtype=np.float64); counts=np.zeros(shape,np.uint16)
    samples=[]; differences=[]; declared=record['members']
    _need(1<=len(declared)<=40 and len({r['member'] for r in declared})==len(declared),'invalid member inventory')
    geod=Geod(ellps='WGS84')
    with zipfile.ZipFile(path) as archive,rasterio.Env(GDAL_CACHEMAX=64*2**20,GTIFF_POINT_GEO_IGNORE='FALSE'):
        names=archive.namelist()
        for row in declared:
            name=row['member'];_need(names.count(name)==1,'ambiguous source member')
            _need(archive.getinfo(name).file_size<=256*2**20,'oversized source member')
            raw=archive.read(name)
            _need(hashlib.sha256(raw).hexdigest()==row['sha256'],'changed member')
            with rasterio.io.MemoryFile(raw) as mem:
                with mem.open() as src:
                    _need(src.driver=='GTiff' and src.count==1 and src.crs is not None,'unsupported source raster')
                    _need(src.width*src.height<=20_000_000,'oversized native source')
                    registration=src.tags().get('AREA_OR_POINT')
                    _need(registration==row['registration'] and registration in ('Point','Area'),'registration mismatch')
                    _need(src.crs.to_string()==row['crs'],'source CRS mismatch')
                    to_geo=Transformer.from_crs(src.crs,4326,always_xy=True)
                    coords=[src.transform*(src.width/2+dx,src.height/2+dy) for dx,dy in ((0,0),(1,0),(0,1))]
                    ll=[to_geo.transform(x,y) for x,y in coords]
                    steps=[geod.inv(*ll[0],*point)[2] for point in ll[1:]]
                    _need(np.isfinite(steps).all() and min(steps)>0 and max(steps)<=step_km*1000,
                          'native grid cannot demonstrate requested finer detail')
                    with WarpedVRT(src,crs=target.to_wkt(),transform=transform,height=shape[0],width=shape[1],
                                   resampling=Resampling.average,nodata=np.nan,dtype='float64',warp_mem_limit=64) as vrt:
                        field=vrt.read(1,masked=True)
                    values=np.asarray(field.data);valid=(~np.ma.getmaskarray(field))&np.isfinite(values)
                    overlap=valid&(counts>0)
                    if overlap.any():differences.append(np.abs(values[overlap]-result[overlap]))
                    take=valid&(counts==0);result[take]=values[take];counts[valid]+=1
                    samples.append(dict(member=name,sha256=row['sha256'],crs=src.crs.to_string(),
                                        registration=registration,transform=list(src.transform),shape=list(src.shape),
                                        native_sample_steps_m=steps,nodata=src.nodata,covered_output_cells=int(valid.sum())))
    _need((counts>0).all() and np.isfinite(result).all(),'uncovered or invalid comparison footprint')
    inv=Transformer.from_crs(target,4326,always_xy=True)
    lon,lat=inv.transform(east*1000,north*1000)
    _,_,dx=geod.inv(lon[:,:-1],lat[:,:-1],lon[:,1:],lat[:,1:])
    _,_,dy=geod.inv(lon[:-1,:],lat[:-1,:],lon[1:,:],lat[1:,:])
    overlap_values=np.concatenate(differences) if differences else np.zeros(1)
    geo=dict(kind='Earth diagnostic GDAL average-warp',centre_latlon=[lat0,lon0],support_km=[size_km,size_km],
             spacing_km=[step_km,step_km],target_crs_wkt=target.to_wkt(),target_transform=list(transform),
             sampled_centre_bounds=[float(lon.min()),float(lat.min()),float(lon.max()),float(lat.max())],
             actual_cardinal_steps_m=[float(min(dx.min(),dy.min())),float(max(dx.max(),dy.max()))],
             source_members=samples,overlap_cells=int((counts>1).sum()),
             overlap_disagreement_m=dict(max=float(overlap_values.max()),p95=float(np.percentile(overlap_values,95))),
             sampling='GDAL average; first valid member in frozen order; nodata excluded; no added Point offset',
             rasterio_version=rasterio.__version__,gdal_version=rasterio.__gdal_version__,
             native_vertical_datum=record.get('vertical_datum','UNKNOWN'),vertical_datum_verified_from_source=False,
             native_accuracy_qualified=False,source_spacing_is_not_native_accuracy=True,
             limitations=['Warped averages at source edges may have partial support; overlaps require review.',
                          'This average filter is not the legacy Gaussian sampler; only same-method comparisons are matched.'])
    return result,geo

'''
marker='\ndef comparison_task(task_path, report_path, phase):'
assert s.count(marker)==1
s=s.replace(marker,extension+marker,1)
ast.parse(s);out=root/'c1_dem_anchors_v5.py';assert not out.exists()
out.write_bytes(s.encode('utf-8'))
print(hashlib.sha256(out.read_bytes()).hexdigest())
