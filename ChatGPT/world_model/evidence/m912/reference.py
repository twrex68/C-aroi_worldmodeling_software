from pathlib import Path
import urllib.request
import numpy as np
import rasterio
from scipy.ndimage import map_coordinates,maximum_filter,minimum_filter
def reference(out,save,digest,ns,ew):
    info={}
    for tile in ['n33w110','n33w111','n37w116']:
        url=f'https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1/TIFF/current/{tile}/USGS_1_{tile}.tif'
        try:
            with urllib.request.urlopen(url,timeout=30) as response:
                payload=response.read(90000000)
            path=out/(tile+'.tif')
            path.write_bytes(payload)
            with rasterio.open(path) as ds:info[tile]=dict(url=url,sha256=digest(path),bounds=list(ds.bounds),crs=str(ds.crs),resolution=list(ds.res))
        except Exception as e:info[tile]=dict(url=url,error=repr(e))
        save('SOURCE.json',info)
    y,x=np.indices((765,875))
    for name,lat,lon,tiles in [('graham',32.70,-109.87,['n33w110','n33w111']),('reserve',36.27,-115.70,['n37w116'])]:
        a=np.full(x.shape,np.nan)
        for tile in tiles:
            if 'error' in info[tile]:continue
            with rasterio.open(out/(tile+'.tif')) as ds:
                u,v=~ds.transform*(lon+(x-437)*ew/(111320*np.cos(np.deg2rad(lat))),lat-(y-382)*ns/110900)
                arr=map_coordinates(ds.read(1).astype(float),[v-.5,u-.5],order=1,mode='constant',cval=np.nan)
                ok=np.isfinite(arr)&(arr>0)
                a[ok]=arr[ok]
        if np.isfinite(a).all():
            np.savez_compressed(out/(name+'.npz'),height=a)
            if name=='graham':
                sl=np.degrees(np.arctan(np.hypot(*np.gradient(a,ns,ew))))
                save('METRICS.json',dict(height=[a.min(),a.max()],slope=np.percentile(sl,[50,90,99]).tolist(),
                    relief=[float(np.median(maximum_filter(a,i)-minimum_filter(a,i))) for i in [21,109,217]],flat=float((sl<3).mean())))
