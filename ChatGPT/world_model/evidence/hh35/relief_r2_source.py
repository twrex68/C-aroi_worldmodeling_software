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
    store=Path(load_json(POLICY)['destination'])
    pub=load_json(sorted(HERE.glob('export_r*/out/PUBLISHED.json'))[-1])
    manifest=load_json(store/pub['release']['manifest'])
    source=store/pub['vrt']
    assert file_identity(source)==manifest['files'][pub['vrt']]
    packet=next(store/p for p in manifest['files'] if p.endswith('/geography.npz'))
    with np.load(packet) as f:
        bbox=f['bbox'];ground=f['dry'];signed=f['signed'];share=f['hill_share'];path=f['course']
    restart=next(store/p for p in manifest['files'] if p.endswith('/terrain-and-drainage.npz'))
    with np.load(restart) as f:h,w=f['subdivision'];low=f['coords'].min(axis=0)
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
    with rasterio.open(source) as ds:
        for i,c in enumerate(centres):
            size=(316,380) if i!=3 else (224,224)
            abs_native=c+bbox[:2]
            py,px=(abs_native-low)*[h,w]+[h//2,w//2]
            win=Window(int(px-size[1]//2),int(py-size[0]//2),size[1],size[0])
            z=ds.read(1,window=win);valid=np.isfinite(z)
            assert valid.any()
            if i<3:assert valid.all()
            nearest=ndimage.distance_transform_edt(~valid,return_distances=False,return_indices=True)
            land=z[tuple(nearest)]
            tf=ds.window_transform(win)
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
            records.append(dict(native_yx=abs_native.tolist(),source_extent=ds.window_bounds(win),source_shape=list(size),
                native_share=float(share[tuple(c)]),true_z_m=[float(z[valid].min()),float(z[valid].max())],file=name,
                fine_gradient_axis_ratio=float(np.sqrt(ev[1]/ev[0])),elevation_png=file_identity(args.out/name)))
    write(args.out/'RELIEF.json',dict(status='PASS',vrt=pub['vrt'],source=file_identity(source),
                reference='D-126, FV32',vertical_exaggeration=3.,native_windows=records))
if __name__=='__main__':dispatch(main)
