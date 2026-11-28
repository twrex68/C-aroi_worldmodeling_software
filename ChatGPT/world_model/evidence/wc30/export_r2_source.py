"""Publish the checked northeastern river and its fine receivers on the D-117 volume."""
import argparse
import json
import os
import traceback
from pathlib import Path

import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.transform import Affine
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
from census import EV,HERE,POLICY,REGION

CRS_WKT='GEOGCS["Cearoi geographic",DATUM["Cearoi",SPHEROID["Cearoi sphere",10512070,0]],PRIMEM["Reference meridian",0],UNIT["degree",0.0174532925199433]]'

def latest(kind,record):
    ids=[(int(d.name.split('_r')[1]),d/'out') for d in HERE.glob(kind+'_r*')
         if d.is_dir() and (d/'out'/record).is_file()]
    return max(ids)[1]

def main(work,out):
    declared.require_inside('lp',REGION,root=Path(os.environ['CEAROI_ROOT']))
    source=latest('build','BUILD.json');checked=latest('check','CHECK.json')
    report=load_json(checked/'CHECK.json')
    assert report['status']=='PASS'
    meta=load_json(source/'BUILD.json')
    src=source/'CHANNEL.npz'
    assert meta['files']==file_identity(src)
    assert report['build_sha256']==meta['files']['sha256']
    policy=load_json(POLICY);store=Path(policy['destination'])
    folder='northeastern-drawn-river/24-74'
    height='water/'+folder+'/estuary-50m.tif'
    drain='drainage/'+folder+'/receivers.npz'
    state='restart/'+folder+'/terrain-controls.npz'
    info='restart/'+folder+'/build.json'
    receipt='restart/'+folder+'/verification.json'
    tif=work/'estuary.tif'
    work.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    with np.load(src) as data:
        bed,water,lat,lon=[data[k] for k in ('bed_m','water_m','latitude','longitude')]
        dx=lon[1]-lon[0];dy=lat[0]-lat[1]
        lon_w=lon[0]-dx/2;lat_n=lat[0]+dy/2
        area_rows=(10512.070**2)*np.radians(dx)*(np.sin(np.radians(lat+dy/2))-np.sin(np.radians(lat-dy/2)))
        area=float(area_rows @ np.isfinite(bed).sum(axis=1))
        with rasterio.open(tif,'w',driver='GTiff',count=2,height=len(lat),width=len(lon),dtype='float64',
                crs=CRS.from_wkt(CRS_WKT),transform=Affine(dx,0,lon_w,0,-dy,lat_n),
                nodata=np.nan,tiled=True,blockxsize=128,blockysize=128,compress='deflate',predictor=3) as dst:
            for band,(name,field) in enumerate((('Riverbed elevation',bed),('Water surface',water)),1):
                dst.write(field,band);dst.set_band_description(band,name);dst.set_band_unit(band,'m')
            dst.update_tags(vertical_datum='Cearoi mean sea level',upstream_lake_stage_m='258.0877533341884',
                            water_body='Northeastern lake drawn drain',registry_sha256=meta['registry'])
    files={height:tif,drain:checked/'ROUTES.npz',state:src,info:source/'BUILD.json',receipt:checked/'CHECK.json'}
    summary=dict(geotiff=height,drainage=drain,restart=state,verification=receipt,
                 geographic_window='24/74 and immediate upstream contact',water_area_km2=area,
                 fresh_samples=report['fresh'],marine_samples=report['marine'],verified_receiving_outlets=report['sea_outlets'],
                 continuous_water_to_sea=True,registry_sha256=meta['registry'],source_lake_stage_m=258.0877533341884,
                 main_bank_to_sea_km=report['through_course_km'],existing_bank_wet_overlap=meta['bank_exact'],
                 scope='Drawn east-coast receiver, twelve marine contacts, 50 m or finer. The navigable four-lake cargo route is separate.')
    rec=publish(store,'northeastern-river-24-74-estuary-v1',{n:(p,file_identity(p)) for n,p in files.items()},summary,policy,work)
    with rasterio.open(store/height) as read:
        from pyproj import CRS as Projection
        geo=Projection.from_wkt(read.crs.to_wkt())
        assert read.count==2 and geo.is_geographic
        assert geo.ellipsoid.semi_major_metre==geo.ellipsoid.semi_minor_metre==10512070.
        assert geo.prime_meridian.longitude==0. and all(a.unit_name.lower()=='degree' for a in geo.axis_info)
        np.testing.assert_equal(read.read(1),bed);np.testing.assert_equal(read.read(2),water)
        x,y=read.xy(len(lat)-1,len(lon)-1)
        assert abs(x-lon[-1])<3e-11 and abs(y-lat[-1])<3e-11
    for n,p in files.items():assert file_identity(p)==file_identity(store/n)
    (out/'PUBLISHED.json').write_text(json.dumps(dict(status='PASS',release=rec,**summary),indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('work','out'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try: main(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
