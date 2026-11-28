"""Shade both native elevation grids of each eastern join at their own true geographic pitch."""
import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import rasterio
from rasterio.enums import ColorInterp
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

EV=Path(__file__).resolve().parents[1]
R=10512070.
def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    policy=load_json(POLICY);store=Path(policy['destination'])
    evidence=EV/'ec35/verify_r5/out/VERIFIED.json';doc=load_json(evidence)
    assert doc['status']=='PASS' and doc['registry']==declared.record()['registry_sha256']
    tag=hashlib.sha256((file_identity(evidence)['sha256']+file_identity(Path(__file__))['sha256']).encode()).hexdigest()[:12]
    prefix='terrain/eastern-coastal-joins/display-'+tag+'/'
    with TemporaryDirectory(dir=args.work) as temp:
        folder=Path(temp);tiles=[];files={}
        for row in doc['complete'].values():
            m=load_json(store/'releases'/row['manifest'])
            for i,chart in enumerate(row['charts'],1):
                src=store/chart['terrain'];assert file_identity(src)==m['files'][chart['terrain']]
                with rasterio.open(src) as ds:
                    z=ds.read(1);profile=ds.profile;aff=ds.transform;bounds=tuple(ds.bounds);crs=ds.crs
                assert np.isfinite(z).all()
                hx=R*np.deg2rad(aff.a)*np.cos(np.deg2rad(aff.f+(np.arange(len(z))+.5)*aff.e))
                hy=R*np.deg2rad(-aff.e)
                yy,xx=np.gradient(z.astype(float));yy*=15./hy;xx*=15./hx[:,None]
                light=(.573576+.579228*xx-.579228*yy)/np.sqrt(1.+xx*xx+yy*yy)
                scale=np.clip(1.+2.3*(light-.573576),.4,1.35)
                bands=np.stack([np.clip(scale*n,0,255).astype('uint8') for n in [173.,175.,147.]])
                name=row['site']+'-'+str(i)+'-shaded.tif';out=folder/name
                profile.update(driver='GTiff',count=3,dtype='uint8',photometric='RGB',compress='deflate',predictor=2)
                profile.pop('nodata',None)
                with rasterio.open(out,'w',**profile) as ds:
                    ds.write(bands);ds.colorinterp=(ColorInterp.red,ColorInterp.green,ColorInterp.blue)
                    ds.update_tags(vertical_exaggeration='15',numerical_grid=chart['terrain'],block=row['block'])
                with rasterio.open(out) as ds:
                    assert ds.crs==crs and ds.transform==aff and np.array_equal(ds.read(),bands)
                files[prefix+name]=(out,file_identity(out))
                tiles.append(dict(site=row['site'],block=row['block'],band=i,shade=prefix+name,terrain=chart['terrain'],bounds=bounds))
        assert len(tiles)==10
        release=publish(store,'five-eastern-coast-shaded-relief-'+tag,files,dict(grids=tiles,exaggeration=15),policy,folder)
    write(args.out/'DISPLAY.json',dict(status='PASS',grids=tiles,release=release,render_scale=15))

if __name__=='__main__':dispatch(main)
