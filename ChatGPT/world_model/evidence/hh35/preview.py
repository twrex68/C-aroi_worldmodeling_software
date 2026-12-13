"""Inspect the signed hill interior at native resolution, including a narrow side valley and its coast."""
import os
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image
from rasterio.windows import Window
from scipy import ndimage
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    packed=max(HERE.glob('refine_r*/out/TERRAIN.npz'),key=lambda p:int(p.parents[1].name.split('_r')[-1]))
    with np.load(packed) as f:
        heights=f['height'];positions=f['coords'];sea=f['marine'];h,w=f['subdivision'];low=positions.min(axis=0)
        lat0,lon0,dy,dx=map(float,(f['lat'],f['lon'],f['dy'],f['dx']))
    bycoord={tuple(q):i for i,q in enumerate(positions)}
    with np.load(HERE/'survey_r1/out/GEOGRAPHY.npz') as f:
        bbox=f['bbox'];ground=f['dry'];signed=f['signed'];share=f['hill_share'];path=f['course']
    dist=ndimage.distance_transform_edt(ground);centres=[]
    for target in (.18,.52,.81):
        inset=np.hypot(316/(2*h),380/(2*w))+1.
        choices=np.argwhere(signed&(dist>inset))
        assert len(choices)>0
        position=(choices[:,1]-choices[:,1].min())/max(1.,np.ptp(choices[:,1]))
        diff=np.abs(position-target)
        if centres:
            nearest=np.minimum.reduce([np.hypot(*(choices-c).T) for c in centres])
            diff+=.12*np.maximum(0.,1.-nearest/22.)
        centres.append(choices[np.argmin(diff)])
    down=path[int(len(path)*.69)]-bbox[:2]
    centres.append(down)
    records=[]
    for i,c in enumerate(centres):
        size=(316,380) if i!=3 else (224,224)
        abs_native=c+bbox[:2]
        py,px=(abs_native-low)*[h,w]+[h//2,w//2]
        win=Window(int(px-size[1]//2),int(py-size[0]//2),size[1],size[0])
        Y,X=np.indices(size);F=Y+int(win.row_off);G=X+int(win.col_off)
        coord_y=low[0]+F//h;coord_x=low[1]+G//w
        code=np.full(size,-1,int)
        for ry in range(int(coord_y.min()),int(coord_y.max())+1):
            for rx in range(int(coord_x.min()),int(coord_x.max())+1):
                k=bycoord.get((ry,rx))
                if k is not None and not sea[k]:code[(coord_y==ry)&(coord_x==rx)]=k
        valid=code>=0;z=np.where(valid,heights[code,F%h,G%w],np.nan)
        assert valid.any()
        if i<3:assert valid.all()
        nearest=ndimage.distance_transform_edt(~valid,return_distances=False,return_indices=True)
        land=z[tuple(nearest)]
        from affine import Affine
        tf=Affine(dx,0,lon0+(low[1]*w-w*.5+win.col_off)*dx,0,-dy,lat0-(low[0]*h-h*.5+win.row_off)*dy)
        lat=(tf.f+tf.e*(np.arange(size[0])+.5))[:,None]
        ew=10512070*np.cos(np.radians(lat))*np.radians(tf.a);ns=10512070*np.radians(-tf.e)
        zm,zn=np.gradient(land);gy=3*zm/ns;gx=3*zn/ew
        lighting=(.579228*gx-.579228*gy+.573576)/np.sqrt(1.+gx*gx+gy*gy)
        stops=np.percentile(z[valid],[0,20,50,78,100])
        pal=np.array([[143,153,122],[159,167,135],[177,178,148],[192,188,160],[209,200,177]])
        rgb=np.stack([np.interp(land,stops,ch) for ch in pal.T],axis=-1)
        rgb=np.clip(rgb*(1+.95*(lighting-.573576))[:,:,None],0,255).astype('uint8')
        rgb[~valid]=[239,239,235]
        name=['western-hills','central-hills','eastern-hills','route-plain'][i]+'.png'
        Image.fromarray(rgb).save(args.out/name)
        smooth=ndimage.gaussian_filter(land,4.)-ndimage.gaussian_filter(land,16.)
        s1,s2=np.gradient(smooth)
        cov=np.cov(np.stack((s1[valid],s2[valid])))
        ev=np.linalg.eigvalsh(cov)
        records.append(dict(native_yx=abs_native.tolist(),source_extent=[tf.c,tf.f+tf.e*size[0],tf.c+tf.a*size[1],tf.f],source_shape=list(size),
            native_share=float(share[tuple(c)]),true_z_m=[float(z[valid].min()),float(z[valid].max())],file=name,
            fine_gradient_axis_ratio=float(np.sqrt(ev[1]/ev[0])),elevation_png=file_identity(args.out/name)))
    write(args.out/'RELIEF.json',dict(status='PASS',packed=packed.parent.parent.name,source=file_identity(packed),
                reference='D-126, FV32',vertical_exaggeration=3.,native_windows=records))
if __name__=='__main__':dispatch(main)
