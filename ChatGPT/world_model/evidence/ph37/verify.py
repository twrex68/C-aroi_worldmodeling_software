"""Independently read back every GIS elevation and its strict receiver through the existing fjord."""

import os
from pathlib import Path
import tempfile

import numpy as np
import rasterio
from rasterio.windows import from_bounds
from scipy import ndimage as nd

from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent
R = 10512070.
MOVES = np.array([[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[-1,1],[1,-1],[1,1]])


def check_all(p,index,lower,height,codes,ns,ew,tid,tr,tc):
    count=0; minimum=np.inf
    h,w=height.shape[1:]; rr,cc=np.indices((h,w))
    shifts={tuple(v):(v[0]+rr,v[1]+cc) for v in MOVES}
    for j,(y,x) in enumerate(p-lower):
        if j==tid:continue
        best=np.zeros((h,w)); want=np.zeros((h,w),np.uint8); valid_sides={}
        for m,(ay,bx) in enumerate(MOVES):
            r,c=shifts[ay,bx]; to=index[y+r//h,x+c//w]; safe=np.maximum(0,to)
            target=height[safe,r%h,c%w]
            valid=(to>=0)&np.isfinite(target)
            if ay and bx:valid &= valid_sides[ay,0]&valid_sides[0,bx]
            else:valid_sides[ay,bx]=valid
            drop=height[j]-target
            slope=np.where(valid,drop/np.hypot(ay*ns,bx*(ew[j]+ew[safe])*.5),-np.inf)
            change=slope>best;want[change]=m+1;best=np.maximum(best,slope)
            step=codes[j]==m+1
            if step.any():minimum=min(minimum,float(drop[step].min()))
        np.testing.assert_array_equal(want,codes[j]); assert np.all(want)
        count+=h*w
    if np.count_nonzero(np.isfinite(height[tid]))!=1 or not np.isfinite(height[tid,tr,tc]) or np.any(codes[tid]):
        raise ValueError('Only the inherited terminal may end a route')
    return count,minimum


def trace_inherited(store, downstream):
    release=downstream['current_release']
    assert file_identity(store/release['manifest'])['sha256']==release['sha256']
    with np.load(store/downstream['inherited_restart']) as f:
        p=f['coords']; h,w=map(int,f['subdivision']); z=f['height']; code=f['codes']
        wet=f['terminal_wet']; terminal=int(f['terminal_index'])
    addresses={tuple(q):i for i,q in enumerate(p)}
    at=addresses[tuple(downstream['native_yx'])]
    y,x=downstream['fine_rc']
    assert z[at,y,x]==downstream['terminal_ground_m']
    length=0
    while code[at,y,x]>0:
        a,b=MOVES[code[at,y,x]-1]; prior=z[at,y,x]
        row,y=divmod(y+a,h); col,x=divmod(x+b,w)
        at=addresses[tuple(p[at]+[row,col])]
        assert z[at,y,x]<prior
        length+=1
    assert at==terminal and wet[y,x] and z[at,y,x]==0.
    return dict(existing_fine_steps=length, marine_native_yx=p[at].tolist(), marine_fine_rc=[int(y),int(x)], stage_m=0.)


def read_tiles(store,manifest,p,z,tid,chart,division):
    count=0; files=0
    h,w=division; lat,lon,dy,dx=chart
    for name in manifest['files']:
        if not name.endswith('.tif'):continue
        with rasterio.open(store/name) as ds:
            matches=np.isin(p[:,0],np.arange(round((lat-ds.transform.f)/(dy*h)+.5),round((lat-ds.transform.f)/(dy*h)+.5)+ds.height//h))
            img=ds.read()
            assert ds.crs and abs(ds.transform.a-dx)<1.e-12 and abs(ds.transform.e+dy)<1.e-12
            tile_total=0
            for i in np.flatnonzero(matches):
                if i==tid:continue
                py,px=p[i]
                y=round((lat-(py-.5)*h*dy-ds.transform.f)/ds.transform.e)
                x=round((lon+(px-.5)*w*dx-ds.transform.c)/ds.transform.a)
                if not (0<=y<=ds.height-h and 0<=x<=ds.width-w):continue
                np.testing.assert_array_equal(img[0,y:y+h,x:x+w],z[i])
                tile_total+=h*w
            assert np.isfinite(img[0]).sum()==tile_total and np.isnan(img[1]).all()
            count+=tile_total;files+=1
    return count,files


def preview(point, chart, division, ds, output):
    lat,lon,dy,dx=chart; h,w=division
    yy=lat-point[0]*h*dy; xx=lon+point[1]*w*dx
    d=180
    window=from_bounds(xx-d*dx,yy-d*dy,xx+d*dx,yy+d*dy,ds.transform).round_offsets().round_lengths()
    raw=ds.read(1,window=window,boundless=True,masked=True).filled(np.nan)
    valid=np.isfinite(raw)
    assert valid.any()
    near=nd.distance_transform_edt(~valid,return_indices=True,return_distances=False)
    z=raw[tuple(near)]
    gy,gx=np.gradient(z)
    gy/=R*np.radians(dy);gx/=R*np.radians(dx)*np.cos(np.radians(yy))
    light=(.7071+.5*(gx-gy))/np.sqrt(1+gx**2+gy**2)
    tone=np.clip(1+1.75*(light-.7071),.31,1.42)
    rgb=np.clip(tone[...,None]*[165,173,143],0,255).astype('uint8')
    rgb[~valid]=[239,235,223]
    with rasterio.open(output,'w',driver='PNG',width=rgb.shape[1],height=rgb.shape[0],count=3,dtype='uint8') as dst:
        dst.write(np.moveaxis(rgb,2,0))
    return dict(preview=output.name,native=point.tolist(),latlon=[yy,xx],native_points=int(valid.sum()),
                central_1km_relief_m=float(np.ptp(z[d-10:d+11,d-10:d+11])),maximum_local_slope_degrees=float(np.degrees(np.arctan(np.hypot(gy,gx))).max()))


def land_metrics(z, mask, ns, ew):
    """Measure local relief in three full one-kilometre windows per selected native cell."""
    h,w=z.shape[1:]; hr=int(500./ns)
    relief=[]; slopes=[]
    for k in np.flatnonzero(mask):
        rock=z[k]; wr=int(500./ew[k]); col=w//2
        assert hr<=h//4 and (3*h//4)+hr<h and wr<=col and col+wr<w
        for row in (h//4,h//2,3*h//4):
            relief.append(float(np.ptp(rock[row-hr:row+hr+1,col-wr:col+wr+1])))
        n=(rock[2:,1:-1]-rock[:-2,1:-1])/(2*ns)
        e=(rock[1:-1,2:]-rock[1:-1,:-2])/(2*ew[k])
        slopes.append(np.degrees(np.arctan(np.hypot(n,e))).ravel())
    points=np.concatenate(slopes)
    return dict(percentiles=[10,50,90,99], kilometre_window_count=len(relief),
                kilometre_relief_m=np.percentile(relief,[10,50,90,99]).tolist(),
                slope_samples=len(points),slope_degrees=np.percentile(points,[10,50,90,99]).tolist())


def main(args):
    root=Path(os.environ['CEAROI_ROOT']); declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY); store=Path(policy['destination'])
    charts={'verify_r1':'export_r1','verify_r2':'export_r2','verify_r3':'export_r3'}
    chart_report=HERE/charts[args.out.parent.name]/'out/PUBLISHED.json'
    published=load_json(chart_report)
    geo=load_json(HERE/'bind_r1/out/SURVEY.json')
    raised=load_json(HERE/'seat_r1/out/R151_CORRECTION.json'); top=raised['effective']['peak_m']
    manifest_path=store/published['release']['manifest']
    assert file_identity(manifest_path)['sha256']==published['release']['sha256']
    manifest=load_json(manifest_path)
    for name,proof in manifest['files'].items():
        assert file_identity(store/name)==proof
    assert file_identity(store/published['restart'])==published['restart_identity']
    with np.load(store/published['restart']) as f:
        p=f['coords'];z=f['height'];code=f['codes'];box=f['bbox'];signed=f['signed'];stamp=f['stamp']
        tid=int(f['terminal_index']);tr,tc=map(int,f['terminal_rc']);h,w=map(int,f['subdivision']); chart=f['chart']
    declared.require_inside('lp',box.tolist(),root=root)
    count,tiles=read_tiles(store,manifest,p,z,tid,chart,(h,w))
    assert count==published['dry_samples'] and tiles==published['tile_count']
    receive=trace_inherited(store,geo['downstream_receiver'])
    direct=float(z[tid,tr,tc]); assert direct==geo['downstream_receiver']['terminal_ground_m']
    lo=p.min(axis=0)-1; hi=p.max(axis=0)+2
    index=np.full(hi-lo,-1,np.int32);index[tuple((p-lo).T)]=np.arange(len(p),dtype=np.int32)
    lat,_,dy,dx=chart; ew=R*np.radians(dx)*np.cos(np.radians(lat-p[:,0]*h*dy))
    north_step=R*np.radians(dy)
    raw,min_d=check_all(p,index,lo,z,code,north_step,ew,tid,tr,tc)
    assert raw==count and min_d>0
    peak=np.asarray(geo['control']['peak_yx'])
    assert float(np.nanmax(z))==top
    assert int(np.count_nonzero(z==top))==1
    windows=[]
    west=p[signed==58];east=p[signed==59];slope=p[stamp & (p[:,0] < peak[0]-10)]
    closure=np.array(load_json(HERE/'closure_r1/out/CLOSURE.json')['largest'][0]['start_yx'])
    terrain_folder=Path(published['terrain']).parent.as_posix()
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder); frames={}
        with rasterio.open(store/published['terrain']) as ds:
            for name,q in [('western-hills',west[len(west)//2]),('eastern-hills',east[len(east)//2]),
                           ('mountain-summit',peak),('mountain-ravines',slope[len(slope)//3]),
                           ('largest-closure',closure)]:
                src=tmp/(name+'.png'); out=f'{terrain_folder}/qa/{name}.png'
                measured=preview(q,chart,(h,w),ds,src)
                windows.append(measured|dict(preview=out))
                frames[out]=(src,file_identity(src))
        if charts[args.out.parent.name]!='export_r1':
            reference=load_json(HERE/'export_r1/out/PUBLISHED.json')['terrain']
            src=tmp/'largest-closure-before.png';out=f'{terrain_folder}/qa/{src.name}'
            with rasterio.open(store/reference) as ds:
                measured=preview(closure,chart,(h,w),ds,src)
            windows.append(measured|dict(preview=out))
            frames[out]=(src,file_identity(src))
        release=publish(store,f'lp-d111-paired-hills-qa-{published["release"]["sha256"][:12]}',frames,
                        dict(terrain=published['terrain'],charts=published['release']),policy,tmp)
        assert all(file_identity(store/name)==ident for name,(_,ident) in frames.items())
    relief={label:land_metrics(z,mask,north_step,ew) for label,mask in [('19/58',signed==58),('19/59',signed==59),('stamp133',stamp)]}
    write(args.out/'CHECK.json',dict(status='PASS',terrain=published['terrain'],verified_dry_samples=count,verified_tile_count=tiles,
        strict_local_receivers=raw,minimum_drop_m=float(min_d),inherited_final_receiver=receive,exact_handoff_height_m=direct,
        one_summit=top,source_and_effective_seat=raised,dry_area_km2=published['dry_area_km2'],physical_blocks=published['physical_blocks'],
        native_relief=relief,previews=windows,qa_release=release))


if __name__=='__main__':
    dispatch(main)
