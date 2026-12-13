"""Render native-resolution relief in the interior of the full 35/65 hill-country tile."""
import argparse
import hashlib
import json
import os
import tempfile
import traceback
from pathlib import Path

import numpy as np
from PIL import Image
import rasterio
from rasterio.enums import ColorInterp
from rasterio.windows import Window
from scipy.ndimage import distance_transform_edt

from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent



def main(work,out,centre_override=None):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    versions=load_json(HERE/'QUALITY_SOURCES.json')['hill_versions']
    receipt=load_json(store/versions[next(reversed(versions))])
    src=store/receipt['summary']['terrain']
    assert file_identity(src)==receipt['files'][receipt['summary']['terrain']]
    restart=next(name for name in receipt['files'] if name.endswith('terrain-and-drainage.npz'))
    assert file_identity(store/restart)==receipt['files'][restart]
    with np.load(store/restart,allow_pickle=False) as packet:
        coords=packet['coords']
        selected=packet['ruled']
        centre=np.min(coords,axis=0)
        mask=np.zeros(coords.max(axis=0)-centre+1,bool)
        mask[tuple((coords[selected]-centre).T)]=True
        coverage=distance_transform_edt(np.pad(mask,1))[1:-1,1:-1]
        at=np.asarray(np.unravel_index(coverage.argmax(),coverage.shape))
        if centre_override is not None:
            at=np.array(centre_override)-centre
            assert mask[tuple(at)]
        sy,sx=packet['subdivision']
    size=(448,512)
    y0,x0=np.floor((at+.5)*[sy,sx]-np.array(size)/2).astype(int)
    clip=Window(x0,y0,size[1],size[0])
    ref=file_identity(src)
    folder=data/'LP-review-data/ArcGIS'/('LP-35-65-hill-country-'+ref['sha256'][:10])
    folder.mkdir(exist_ok=True,parents=True)
    render_id=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:8]
    location='' if centre_override is None else ' '+str(centre_override[0])+'-'+str(centre_override[1])
    png=folder/('35-65 native hill relief'+location+' '+render_id+'.png')
    rgb=png.with_suffix('.tif')
    with tempfile.TemporaryDirectory(dir=work) as tmp, rasterio.open(src) as dem:
        temp=Path(tmp)
        raw=dem.read(1,window=Window(x0-1,y0-1,size[1]+2,size[0]+2))
        assert raw.shape==(size[0]+2,size[1]+2) and np.isfinite(raw).all()
        assert np.isnan(dem.read(2,window=clip)).all()
        tf=dem.window_transform(clip)
        lat=(tf.f+tf.e*(np.arange(size[0])+0.5))[:,None]
        dx=np.deg2rad(tf.a)*10512070*np.cos(np.radians(lat))
        dy=np.deg2rad(-tf.e)*10512070
        dx_slope=(raw[1:-1,2:]-raw[1:-1,:-2])/(2*dx)
        dy_slope=(raw[2:,1:-1]-raw[:-2,1:-1])/(2*dy)
        z=raw[1:-1,1:-1]
        # NW light at 35 degrees. A threefold vertical exaggeration makes shallow slopes legible.
        gx=3.*dx_slope
        gy=3.*dy_slope
        light=(.579228*gx-.579228*gy+.573576)/np.sqrt(1+gx*gx+gy*gy)
        stops=np.percentile(z,[0,20,50,78,100])
        palette=np.array([[143,153,122],[159,167,135],[177,178,148],[192,188,160],[209,200,177]])
        colors=np.stack([np.interp(z,stops,col) for col in palette.T],axis=-1)
        result=np.clip(colors*(1+.95*(light-.573576))[:,:,None],0,255).astype('uint8')
        Image.fromarray(result).save(temp/png.name)
        with rasterio.open(temp/rgb.name,'w',driver='GTiff',count=3,dtype='uint8',width=size[1],height=size[0],
                           transform=tf,crs=dem.crs,tiled=True,compress='deflate',photometric='RGB') as dst:
            dst.write(result.transpose(2,0,1))
            dst.colorinterp=(ColorInterp.red,ColorInterp.green,ColorInterp.blue)
        with rasterio.open(temp/rgb.name) as check:
            np.testing.assert_array_equal(check.read(),result.transpose(2,0,1))
            assert check.transform==tf and check.crs==dem.crs
        with Image.open(temp/png.name) as im:
            np.testing.assert_array_equal(np.array(im),result)
        for target in (png,rgb):
            if not target.exists():os.replace(temp/target.name,target)
            else:assert file_identity(target)==file_identity(temp/target.name)
    record=dict(status='PASS',source=str(src),source_hash=ref,png=str(png),rgb=str(rgb),
                pixels_yx=list(size),pixel_size_m=[float(dy),float(dx.mean())],
                native_center_yx=(at+centre).tolist(),crop_source='Most interior signed native cell',
                height_range_m=[float(z.min()),float(z.max())],vertical_exaggeration=3.)
    if centre_override is not None:record['crop_source']='Fixed independent inspection site'
    (out/('RELIEF'+location+'.json')).write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('work','out'):p.add_argument('--'+key,type=Path,required=True)
    a,_=p.parse_known_args()
    a.work.mkdir(exist_ok=True,parents=True)
    a.out.mkdir(exist_ok=True,parents=True)
    try:
        main(a.work,a.out)
        for centre in load_json(HERE/'QUALITY_SOURCES.json')['hill_centres'][1:]:
            main(a.work,a.out,centre)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
