"""Restrict each native tile warp to its intersecting target window.
The retained target grid and first-valid overlap order stay unchanged.
"""
from pathlib import Path
import hashlib
p=Path(__file__).parent;s=(p/'district_cog_samples_20261110_r3.py').read_text(encoding='utf-8')
s=s.replace('from rasterio.transform import from_origin','from rasterio.transform import from_origin\nfrom rasterio.warp import transform_bounds\nfrom rasterio.windows import Window,transform as window_transform')
s=s.replace("rows={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']}","rows={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']};rows.update(cfg.get('additional_approved_rows',{}))")
old="""                    options={} if oi is None else dict(overview_level=oi)
                    with rasterio.open('/vsicurl/'+url,**options) as src,WarpedVRT(src,crs=f'EPSG:{epsg}',transform=transform,height=n,width=n,resampling=Resampling.average,nodata=-9999,dtype='float32',warp_mem_limit=128) as vrt:
                        # The source coordinate frame and nodata are preserved by GDAL.
                        a=vrt.read(1);good=np.isfinite(a)&(a!=-9999)
                        assert not np.any(good&((a<-15000)|(a>10000))),'Invalid numeric elevations'
                        take=good&(owner==0);height[take]=a[take];owner[take]=si
                        meta.update(contributed_cells=int(take.sum()),valid_cells=int(good.sum()),readback_shape=list(src.shape),readback_res=list(src.res))"""
new="""                    options={} if oi is None else dict(overview_level=oi)
                    with rasterio.open('/vsicurl/'+url,**options) as src:
                        bb=transform_bounds(src.crs,epsg,*src.bounds,densify_pts=21)
                        c0=max(0,math.floor((bb[0]-transform.c)/25)-2);c1=min(n,math.ceil((bb[2]-transform.c)/25)+2)
                        r0=max(0,math.floor((transform.f-bb[3])/25)-2);r1=min(n,math.ceil((transform.f-bb[1])/25)+2)
                        if c1<=c0 or r1<=r0:
                            meta.update(contributed_cells=0,valid_cells=0,outside_target=True);result['source_files'].append(meta);continue
                        win=Window(c0,r0,c1-c0,r1-r0);local_tr=window_transform(win,transform)
                        with WarpedVRT(src,crs=f'EPSG:{epsg}',transform=local_tr,height=r1-r0,width=c1-c0,resampling=Resampling.average,nodata=-9999,dtype='float32',warp_mem_limit=128) as vrt:a=vrt.read(1)
                        good=np.isfinite(a)&(a!=-9999);assert not np.any(good&((a<-15000)|(a>10000))),'Invalid numeric elevations'
                        local_owner=owner[r0:r1,c0:c1];local_height=height[r0:r1,c0:c1];take=good&(local_owner==0);local_height[take]=a[take];local_owner[take]=si
                        meta.update(contributed_cells=int(take.sum()),valid_cells=int(good.sum()),readback_shape=list(src.shape),readback_res=list(src.res),target_window=[r0,r1,c0,c1])"""
assert old in s;s=s.replace(old,new)
d=p/'district_cog_samples_20261110_r4.py'
with d.open('x',encoding='utf-8') as f:f.write(s)
print(hashlib.sha256(d.read_bytes()).hexdigest())
