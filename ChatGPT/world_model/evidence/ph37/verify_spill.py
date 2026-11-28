"""Check which steep pixels in the eastern spill view have actual neighbouring ground."""

import os
from pathlib import Path
import tempfile

import numpy as np
import rasterio
from rasterio.windows import from_bounds
from scipy import ndimage as nd

from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json


HERE=Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    report=load_json(HERE/'partialview_r1/out/CHECK.json')
    atlas=load_json(HERE/'export_r4/out/PUBLISHED.json');assert report['terrain']==atlas['terrain']
    packet=store/atlas['restart'];assert file_identity(packet)==atlas['restart_identity']
    with np.load(packet) as f:
        chart=f['chart'];box=f['bbox'];h,w=map(int,f['subdivision']);p=f['coords'];z=f['height'];code=f['codes']
    declared.require_inside('lp',box.tolist(),root=root)
    frame=next(r for r in report['previews'] if r['preview'].endswith('/rounded-east-spill.png'))
    lat,lon=frame['latlon']; dy,dx=chart[2:]; d=180
    with rasterio.open(store/atlas['terrain']) as ds:
        view=from_bounds(lon-d*dx,lat-d*dy,lon+d*dx,lat+d*dy,ds.transform).round_offsets().round_lengths()
        raw=ds.read(1,window=view,boundless=True,masked=True).filled(np.nan)
        transform=ds.window_transform(view)
    valid=np.isfinite(raw);neighbors=nd.binary_erosion(valid,structure=np.ones((3,3)))
    near=nd.distance_transform_edt(~valid,return_indices=True,return_distances=False)
    filled=raw[tuple(near)];dy_m=10512070.*np.radians(dy);dx_m=10512070.*np.radians(dx)*np.cos(np.radians(lat))
    n,e=np.gradient(filled);n/=dy_m;e/=dx_m
    slope=np.degrees(np.arctan(np.hypot(n,e)))
    disp=np.unravel_index(np.argmax(slope),slope.shape)
    worker=np.unravel_index(np.argmax(np.where(neighbors,slope,-np.inf)),slope.shape)
    yy,xx=worker; rx,ry=transform*(xx+.5,yy+.5)
    y=(chart[0]-ry)/(h*dy);x=(rx-chart[1])/(w*dx)
    native=np.rint([y,x]).astype(int);fr,fc=np.floor((np.asarray([y,x])-native+.5)*[h,w]).astype(int)
    k=int(np.flatnonzero((p==native).all(axis=1)).item())
    local=raw[yy-1:yy+2,xx-1:xx+2];assert np.isfinite(local).all()
    assert abs(float(local[1,1])-float(z[k,fr,fc]))<1.e-10
    across=np.r_[np.abs(np.diff(local,axis=0)).ravel(),np.abs(np.diff(local,axis=1)).ravel()]
    strong=neighbors & (slope>20.)
    labels,count=nd.label(strong)
    hit=int(labels[worker]); patch_size=int(np.sum(labels==hit)) if hit else 0
    r0=max(0,yy-48);c0=max(0,xx-48);r1=min(raw.shape[0],yy+49);c1=min(raw.shape[1],xx+49)
    record=dict(source_frame=frame['preview'],previous_display_slope_degrees=float(slope[disp]),
       display_peak_has_nine_ground_neighbours=bool(neighbors[disp]),maximum_real_stencil_slope_degrees=float(slope[worker]),
       slope_p90_p99_on_valid_ground_degrees=np.percentile(slope[neighbors],[90,99]).tolist(),
       maximum_valid_native_yx=native.tolist(),maximum_valid_fine_rc=[int(fr),int(fc)],
       maximum_valid_nine_heights_m=local.tolist(),maximum_orthogonal_step_m=float(across.max()),
       strict_receiver_code=int(code[k,fr,fc]),connected_pixels_above_20_degrees=patch_size,
       total_components_above_20_degrees=count)
    light=(.7071+.5*(e-n))/np.sqrt(1.+n*n+e*e)
    tone=np.clip(1.+1.75*(light-.7071),.31,1.42)
    rgb=np.clip(tone[...,None]*[165,173,143],0,255).astype('uint8');rgb[~valid]=[239,235,223]
    image=rgb[r0:r1,c0:c1]
    with tempfile.TemporaryDirectory(dir=args.work) as tmp:
        scratch=Path(tmp);png=scratch/'actual-east-spill-slope.png'
        with rasterio.open(png,'w',driver='PNG',width=image.shape[1],height=image.shape[0],count=3,dtype='uint8') as dst:
            dst.write(np.moveaxis(image,2,0))
        path=Path(atlas['terrain']).parent.as_posix()+'/qa/'+png.name
        ident=file_identity(png);receipt=publish(store,'lp-d111-ordinary-east-spill-slope-'+ident['sha256'][:12],
            {path:(png,ident)},record,policy,scratch)
    write(args.out/'SPILL_SHAPE.json',dict(status='PASS',**record,preview=path,preview_release=receipt))


if __name__=='__main__':dispatch(main)
