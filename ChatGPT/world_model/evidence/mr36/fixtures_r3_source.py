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
    coords=[]
    for i in (0,1):
        with np.load(store/f'restart/{asset}/terrain-{i}.npz') as f:
            coords.append(f['coords']);lat,lon,dy,dx=f['transform'];div=f['subdivisions']
    coords=np.vstack(coords)
    outputs=[]
    with rasterio.open(store/source['vrt']) as ds,np.load(store/f'drainage/{asset}/fitted-grade.npz') as grade:
        for branch,label in enumerate(['ink06','ink07']):
            xy=grade['yx'+str(branch)];s=grade['station'+str(branch)];w=grade['stage'+str(branch)];scale=grade['scale'+str(branch)];b=int(grade['shore_id'+str(branch)])
            p=xy*scale;du=p-np.roll(p,12,axis=0);dv=np.roll(p,-12,axis=0)-p
            theta=np.degrees(np.arccos(np.clip((du*dv).sum(1)/np.maximum(1.e-9,np.linalg.norm(du,axis=1)*np.linalg.norm(dv,axis=1)),-1,1)))
            theta[:12]=np.nan;theta[-12:]=np.nan
            valid=(s>16000.)&(s<s[b]-16000.)
            choices=[('mountain-head' if branch==0 else 'foothill-head',0,None),('inland-bend',int(np.argmax(np.where(valid,theta,-1.))),None),('lake-contact',b,None)]
            built=load_json(sorted(HERE.glob('build_r*/out/BUILD.json'))[-1])
            approaches=built['edges'][branch].get('saddle_erosion',{}).get('passes',[])
            if '/ink-06-07-v3/' in source['vrt']:
                earlier=load_json(HERE/'fixtures_r1/out/VIEWS.json')['panels']
                labels={'inland-bend':'former-square-bend','saddle-after':'former-saddle'}
                for item in earlier:
                    if item['edge']!=label or item['label'] not in labels:continue
                    center=np.array(item['native_yx'])
                    q=int(np.argmin(np.sum(((center-xy)*scale)**2,axis=1)))
                    choices.append((labels[item['label']],q,center))
            if approaches:
                gully=approaches[0]
                center=np.array(gully['basin_native_yx'])+(np.array(gully['local_source_fine_yx'])-div//2)/div
                i=int(np.argmin(np.sum(((center-xy)*scale)**2,axis=1)))
                choices.extend([('saddle-before',i,center),('saddle-after',i,center)])
            for title,i,alternate in choices:
                center=xy[i] if alternate is None else alternate;name=label+'-'+title
                lo=coords.min(axis=0)
                iy,ix=np.floor((center-lo+.5)*div).astype(int)
                size=np.array([362,512]);start=[iy-size[0]//2,ix-size[1]//2]
                window=Window(start[1],start[0],size[1],size[0])
                if title=='saddle-before':
                    with rasterio.open(store/source['vrt'].replace('/ink-06-07-v3/','/ink-06-07-v1/').replace('/ink-06-07-v2/','/ink-06-07-v1/')) as earlier:
                        z,water=earlier.read(window=window,boundless=True,fill_value=np.nan)
                else:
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
                  edge=label,km_downstream_from_source=float(s[i]/1000.),angular_turn_over_about_one_km_degrees=(float(theta[i]) if np.isfinite(theta[i]) else None),
                  raw_pitch_m=[float(ns),float(ew)],raw_wet=int(wet.sum()),raw_dry=int((finite&~wet).sum()),
                  height_range_m=[float(z[finite].min()),float(z[finite].max())],file=png.name,identity=file_identity(png)))
    write(args.out/'VIEWS.json',dict(status='PASS',raw_terrain=source['vrt'],vertical_exaggeration=2.0,panels=outputs))
if __name__=='__main__':dispatch(main)
