"""REUSE CHECK: extend anchors v5's diagnosed per-tile averaging edge case.
Rasterio merge/warp is the installed GIS mechanism. Join native samples before
coarsening; preserve the old diagnostic and all disabled paths. The intermediate
grid is not finer information or terrain synthesis. No bank admission here.
"""
from pathlib import Path
import ast,hashlib
root=Path(__file__).resolve().parents[1]
parent=(root/'c1_dem_anchors_v5.py').read_bytes()
assert hashlib.sha256(parent).hexdigest()=='4a5d84506ee2de4694bde85923041fde2fe1024f241fd5d0100226a8d7985c84'
s=parent.decode('utf-8')
helper=r'''
def _native_mosaic_average(path,declared,target,transform,shape,step_m):
    """Join bounded, same-CRS metric native samples before one average warp."""
    from contextlib import ExitStack
    import rasterio
    from rasterio.merge import merge
    from rasterio.enums import Resampling
    from rasterio.vrt import WarpedVRT
    from rasterio.warp import transform_bounds
    from rasterio.transform import array_bounds
    with ExitStack() as stack,rasterio.Env(GDAL_CACHEMAX=64*2**20,GTIFF_POINT_GEO_IGNORE='FALSE'):
        sources=[stack.enter_context(rasterio.open('/vsizip/'+path.as_posix()+'/'+r['member'])) for r in declared]
        first=sources[0]
        _need(first.crs.is_projected and first.crs.linear_units=='metre','native mosaic needs metric projected CRS')
        _need(all(d.crs==first.crs and d.res==first.res and d.transform.b==d.transform.d==0 for d in sources),
              'mixed native mosaic grids require separate qualification')
        bounds=transform_bounds(target,first.crs,*array_bounds(*shape,transform),densify_pts=41)
        pad=2*step_m+2*max(first.res)
        bounds=(bounds[0]-pad,bounds[1]-pad,bounds[2]+pad,bounds[3]+pad)
        estimate=(np.ceil((bounds[2]-bounds[0])/first.res[0])+2)*(np.ceil((bounds[3]-bounds[1])/first.res[1])+2)
        _need(estimate<=80_000_000,'native reference mosaic exceeds bounded support')
        native,affine=merge(sources,bounds=bounds,res=first.res,nodata=np.nan,dtype='float32',
                            resampling=Resampling.bilinear,method='first',target_aligned_pixels=True)
        _need(np.isfinite(native).all(),'native mosaic has missing averaging support')
        with rasterio.io.MemoryFile() as mem:
            with mem.open(driver='GTiff',count=1,width=native.shape[2],height=native.shape[1],dtype='float32',
                          transform=affine,crs=first.crs,nodata=np.nan) as dst:
                dst.write(native)
            with mem.open() as src,WarpedVRT(src,crs=target.to_wkt(),transform=transform,height=shape[0],width=shape[1],
                                           resampling=Resampling.average,nodata=np.nan,dtype='float64',warp_mem_limit=64) as vrt:
                data=vrt.read(1,masked=True)
        valid=(~np.ma.getmaskarray(data))&np.isfinite(data.data)
        _need(valid.all(),'incomplete final mosaic view')
        meta=dict(native_mosaic_shape=list(native.shape[1:]),native_mosaic_transform=list(affine),
                  native_mosaic_crs=first.crs.to_string(),native_mosaic_complete_support=True,collar_m=pad,
                  native_mosaic_sampling='first valid source; bilinear to common native-spacing grid, then GDAL average',
                  native_mosaic_overlap_qualified=False)
        return np.asarray(data.data),valid.astype(np.uint16),meta

'''
marker='\ndef projected_source_grid(record,size_km,step_km,cache):'
assert s.count(marker)==1;s=s.replace(marker,'\n'+helper+marker,1)
needle="    samples=[]; differences=[]; declared=record['members']"
assert s.count(needle)==1
s=s.replace(needle,needle+"\n    mosaic=record.get('mosaic_before_average',False)\n    _need(type(mosaic) is bool,'mosaic option must be boolean')",1)
needle='                    with WarpedVRT(src,crs=target.to_wkt(),transform=transform,height=shape[0],width=shape[1],'
assert s.count(needle)==1
s=s.replace(needle,"""                    if mosaic:
                        samples.append(dict(member=name,sha256=row['sha256'],crs=src.crs.to_string(),registration=registration,
                                            transform=list(src.transform),shape=list(src.shape),native_sample_steps_m=steps,nodata=src.nodata))
                        continue
"""+needle,1)
needle="    _need((counts>0).all() and np.isfinite(result).all(),'uncovered or invalid comparison footprint')"
assert s.count(needle)==1
s=s.replace(needle,"    if mosaic:\n        result,counts,mosaic_meta=_native_mosaic_average(path,declared,target,transform,shape,step_km*1000)\n"+needle,1)
needle='    return result,geo\n\n\ndef comparison_task'
assert s.count(needle)==1
s=s.replace(needle,"""    if mosaic:
        geo.update(mosaic_meta)
        geo['sampling']=mosaic_meta['native_mosaic_sampling']
        geo['overlap_cells']=None
        geo['overlap_disagreement_m']=None
        geo['limitations']=['Native tile overlap consistency remains a separate source qualification.',
                           'Common native grid uses bilinear sampling; final average filter differs from legacy Gaussian.']
    return result,geo



def comparison_task""",1)
ast.parse(s);out=root/'c1_dem_anchors_v6.py';assert not out.exists();out.write_bytes(s.encode('utf-8'))
check=(root/'_scratch/projected_source_check_20261031.py').read_bytes()
assert hashlib.sha256(check).hexdigest()=='1130dff63112cf4fd79e5e790b4a0e8f2a05ab008f9559440cb6a1581579fa6f'
c=check.decode().replace('import c1_dem_anchors_v5 as A','import c1_dem_anchors_v6 as A')
c=c.replace("dict(id='national_dtm',format=", "dict(id='national_dtm',mosaic_before_average=True,format=")
ast.parse(c);target=root/'_scratch/projected_source_check_20261031_v2.py';assert not target.exists();target.write_bytes(c.encode())
print(hashlib.sha256(out.read_bytes()).hexdigest())
