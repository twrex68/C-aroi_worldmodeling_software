"""Inspect the worst separated interior bends and the mapped ocean face on the retained native GIS terrain."""
import os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window
from PIL import Image
from scipy import ndimage
from world_model.obligations import declared
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination']);source=load_json(sorted(HERE.glob('export_r*/out/PUBLISHED.json'))[-1])
    asset=source['vrt'].split('/',1)[1].rsplit('/',1)[0]
    with np.load(store/f'drainage/{asset}/fitted-grade.npz') as f:
        xy=f['yx'];s=f['measure'];w=f['water'];scale=f['scale'];a,b=f['shore_idx']
    with np.load(store/f'restart/{asset}/terrain.npz') as f:
        coords=f['coords'];lat,lon,dy,dx=f['transform'];div=f['subdivisions']
    p=xy*scale;before=p-np.roll(p,12,axis=0);after=np.roll(p,-12,axis=0)-p
    theta=np.degrees(np.arccos(np.clip((before*after).sum(axis=1)/np.maximum(1.e-9,np.linalg.norm(before,axis=1)*np.linalg.norm(after,axis=1)),-1.,1.)))
    possible=(s>10000.)&(s<s[b]-10000.)
    first=int(np.argmax(np.where(possible,theta,-1)))
    second=int(np.argmax(np.where(possible&(abs(s-s[first])>100000.),theta,-1)))
    choices=[('Tightest bend',first),('Second separated bend',second),('Ocean contact',b)]
    fmt=['tightest-bend','second-bend','ocean-contact'];outputs=[]
    old=load_json(HERE/'bends_r1/out/VIEWS.json')['panels']
    for k,rec in enumerate(old[:2]):
        i=int(np.argmin(np.abs(s/1000.-rec['km_from_lake'])))
        choices.append((f'V1 raw comparison {k+1}',i));fmt.append(f'same-window-{k+1}')
    with rasterio.open(store/source['vrt']) as ds:
        for name,(title,i) in zip(fmt,choices):
            center=xy[i];lo=coords.min(axis=0)
            if name.startswith('same-window'):
                center=np.array(old[int(name[-1])-1]['native_yx'])
            iy,ix=np.floor((center-lo+.5)*div).astype(int)
            size=np.array([362,512]);start=[iy-size[0]//2,ix-size[1]//2]
            window=Window(start[1],start[0],size[1],size[0])
            z,water=ds.read(window=window,boundless=True,fill_value=np.nan)
            finite=np.isfinite(z);wet=np.isfinite(water)
            # Nearest-value padding serves only the derivative along no-data margins.
            r,c=ndimage.distance_transform_edt(~finite,return_distances=False,return_indices=True)
            real=np.where(finite,z,z[r,c])
            ew=10512070*np.cos(np.radians(lat+center[0]*dy))*np.radians(dx/div[1])
            ns=10512070*np.radians(-dy/div[0]);gy,gx=np.gradient(real,ns,ew)
            norm=np.sqrt(1.+(2.*gx)**2+(2.*gy)**2)
            light=(-.61*2.*gx+.48*2.*gy+.63)/norm
            ht=z-w[i];height=np.clip((ht+8.)/78.,0.,1.);height=np.nan_to_num(height)
            land=np.stack((147.+54*height,155.+34*height,119.+30*height),axis=-1)
            shade=np.clip(1.+.88*(light-.63),.66,1.25)
            color=land*shade[:,:,None]
            d=np.where(wet,np.maximum(water-z,0.),0.)
            ting=1.-np.exp(-d/9.)
            blues=np.stack((99.-73*ting,179.-89*ting,192.-63*ting),axis=-1)
            color[wet]=(blues*shade[:,:,None])[wet]
            color[~finite]=[234,233,227]
            pixels=np.uint8(np.clip(color,0,255));png=args.out/(name+'.png')
            Image.fromarray(pixels).save(png)
            with Image.open(png) as image:np.testing.assert_equal(np.asarray(image),pixels)
            outputs.append(dict(label=title,source_pixel_window=[int(v) for v in (*start,*size)],native_yx=center.tolist(),
              km_from_lake=float(s[i]/1000.),angular_turn_over_about_one_km_degrees=float(theta[i]),
              raw_pitch_m=[float(ns),float(ew)],raw_wet=int(wet.sum()),raw_dry=int((finite&~wet).sum()),
              height_range_m=[float(z[finite].min()),float(z[finite].max())],file=png.name,identity=file_identity(png)))
    write(args.out/'VIEWS.json',dict(status='PASS',source=source['vrt'],raw_elevations=True,resampling='none',vertical_exaggeration=2.,
          selection='Largest change of bearing using a half-kilometre support on either side, centers at least 100 km apart and 10 km from the shores; additional raw crop at the ocean contact.',panels=outputs))


if __name__=='__main__':dispatch(main)
