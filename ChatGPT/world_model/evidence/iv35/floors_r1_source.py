"""Compare measured slopes and kilometre relief across the same two originally flattened valleys."""
import os
from pathlib import Path
import numpy as np
import rasterio
from scipy import ndimage
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination'])
    report=load_json(HERE/'check_r3/out/CHECK.json');results=[]
    for row in report['sites']:
        old=load_json(store/'releases'/row['old_manifest'])['summary']
        current=load_json(store/'releases'/row['manifest'])['summary']
        with rasterio.open(store/old['raster']) as ds:
            z=ds.read(1);aff=ds.transform
        with np.load(store/old['drainage']) as p:
            code=p['receiver'];directions=p['directions']
        hy=10512070*np.deg2rad(-aff.e)
        hx=10512070*np.deg2rad(aff.a)*np.cos(np.deg2rad(aff.f+(np.arange(len(z))+.5)*aff.e))
        matched=np.zeros(z.shape,bool)
        for i,(dy,dx) in enumerate(directions,1):
            yy,xx=np.nonzero(code==i);value=z[yy,xx];delta=value-np.nan_to_num(z[yy+dy,xx+dx])
            matched[yy,xx]=(delta>0)&(abs(delta-.00006*np.hypot(dy*hy,dx*np.mean(hx)))<=1.05*np.spacing(value)+2.e-6)
        labels,num=ndimage.label(matched,np.ones((3,3)));sizes=np.bincount(labels.ravel());sizes[0]=0
        patch=labels==np.argmax(sizes)
        def measures(field):
            valid=np.isfinite(field);v=np.where(valid,field,0.)
            north,east=np.gradient(v);sl=np.rad2deg(np.arctan(np.hypot(north/hy,east/hx[:,None])))
            inside=patch & ndimage.binary_erosion(valid,iterations=1)
            relief=ndimage.maximum_filter(v,size=21)-ndimage.minimum_filter(v,size=21)
            windows=patch & ndimage.binary_erosion(valid,iterations=14)
            assert windows.any()
            return dict(samples=int(inside.sum()),under_002_degrees_percent=float(100*np.mean(sl[inside]<.02)),
                 slope_deg_p10_p50_p90=np.percentile(sl[inside],[10,50,90]).tolist(),
                 km_relief_p10_p50_p90_m=np.percentile(relief[windows],[10,50,90]).tolist(),
                 min_max_terrain_m=[float(field[inside].min()),float(field[inside].max())])
        with rasterio.open(store/current['raster']) as ds:
            assert ds.transform==aff;new=ds.read(1)
        before=measures(z);after=measures(new)
        assert before['samples']==after['samples'] and row['status']=='PHYSICAL_PASS'
        results.append(dict(island=row['island'],prior_manifest=row['old_manifest'],new_manifest=row['manifest'],
            original_flat_km2=row['previous_flats']['max_km2'],same_geographic_positions=True,original=before,reconstructed=after,
            new_terrain_identity=file_identity(store/current['raster'])))
    write(args.out/'COMPARE.json',dict(status='MEASURED',sites=results,
        registry=declared.record()['registry_sha256'],scope='Same geographic valley mask tested on old and new elevations. Slope is physical and kilometre windows contain only land.'))
if __name__=='__main__':dispatch(main)
