"""Measure the broad terrestrial component of the owned Wisconsin lake-district DTM."""
import argparse
import json
import os
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform
from scipy.ndimage import distance_transform_edt
from world_model.lp_terrain_bindings import checked_sha


def fit(x,y,z):
    a=np.stack((x,y,np.ones_like(x)),axis=1)
    weight=np.ones(len(z))
    for _ in range(6):
        coeff=np.linalg.lstsq(a*weight[:,None],z*weight,rcond=None)[0]
        resid=z-a@coeff
        scale=max(.01,1.4826*np.median(np.abs(resid-np.median(resid))))
        weight=np.sqrt(np.minimum(1.,1.5*scale/np.maximum(abs(resid),1.e-9)))
    return dict(n=len(z),east_m_per_km=float(coeff[0]),north_m_per_km=float(coeff[1]),
                grade_m_per_km=float(np.linalg.norm(coeff[:2])),residual_mad_m=float(scale))


def run(out):
    base=Path(os.environ['CEAROI_ROOT'])/'ChatGPT/world_model/evidence/dp20'
    dtm=base/'fetch_r1/out/wisconsin_lakes/CONTEXT_50M.tif'
    waters=base/'verify_r1/out/wisconsin_lakes_features.esrijson'
    dsig=checked_sha(dtm,'994bbd35635a973ea63c855e64cdea534c160bbdd38a7d3f9d43761d6ad6b51e')
    wsig=checked_sha(waters,'70c69aac1c0b5ff3c105ca303a5e4351e6c802ff45d47a3bc293b42e392f5d78')
    with rasterio.open(dtm) as src:
        dem=src.read(1).astype(float)
        tf=src.transform
        frame=src.crs
        assert dem.shape==(1300,1300) and tf.a==50 and tf.e==-50
    water=json.loads(waters.read_text(encoding='utf-8-sig'))
    rings=[]
    for feature in water['features']:
        for ring in feature['geometry']['rings']:
            pts=np.array(ring)
            x,y=transform('EPSG:4326',frame,pts[:,0],pts[:,1])
            rings.append(({'type':'Polygon','coordinates':[list(zip(x,y))]},1))
    wet=rasterize(rings,out_shape=dem.shape,transform=tf,fill=0,all_touched=True,dtype='uint8').astype(bool)
    guard=distance_transform_edt(~wet)*50
    yy,xx=np.indices(dem.shape)
    x=((xx+.5)*50+tf.c)/1000
    y=(tf.f-(yy+.5)*50)/1000
    cases={}
    for clearance in (100,500):
        good=(guard>clearance)&np.isfinite(dem)
        gx,gy,gz=[],[],[]
        for v in range(0,1300,40):
            for w in range(0,1300,40):
                sub=np.s_[v:min(v+40,1300),w:min(w+40,1300)]
                mask=good[sub]
                if mask.size!=1600 or mask.mean()<.35:
                    continue
                gx.append(x[sub][mask].mean())
                gy.append(y[sub][mask].mean())
                gz.append(np.median(dem[sub][mask]))
        gx,gy,gz=map(np.array,(gx,gy,gz))
        records={}
        for km in (33,50,65):
            for dx,dy in ((0,0),(-5,-5),(5,5)):
                if km==65 and dx:
                    continue
                mask=(abs(gx-dx)<km/2)&(abs(gy-dy)<km/2)
                if mask.sum()<12:
                    continue
                records[f'{km}km:{dx},{dy}']=fit(gx[mask],gy[mask],gz[mask])
        cases[str(clearance)]=dict(dry_pixels=int(good.sum()),fits=records)
    # Use only a predeclared central 50 km terrestrial footprint with the stricter water guard.
    primary=cases['500']['fits']['50km:0,0']
    result=dict(status='PASS',source_dtm_sha256=dsig,independent_hydrography_sha256=wsig,
        cases=cases,primary=primary,
        use='Regional gradient magnitude from 2 km terrestrial medians and robust planes. Site and scale transfer to LP are engineering assumptions.',
        exclusions='All mapped wet polygons, polygon holes conservatively excluded, 100 or 500 m offset. Small works, unmapped water and regional geological differences remain possible.',
        terrain_inputs='LP receives no Earth absolute heights, direction, coordinates or raster texture.')
    (out/'REGIONAL_GRADE.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for k in ('root','work','out'):
        parser.add_argument('--'+k,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    run(args.out)
