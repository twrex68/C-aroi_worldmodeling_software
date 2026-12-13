"""Independent checks of delivered 22/53 heights, drainage, signed relief and native GIS views."""
import os
from collections import defaultdict
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import from_bounds
from PIL import Image
from scipy import ndimage

from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
R = 10512070.
MOVES = np.array([[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[-1,1],[1,-1],[1,1]])


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0,0,7572,8192], root=root)
    store = Path(load_json(POLICY)['destination'])
    exported = load_json(HERE/'export_r1/out/PUBLISHED.json')
    report = load_json(HERE/'route_r1/out/TERRAIN.json')
    receipt = exported['release']
    manifest = load_json(store/receipt['manifest'])
    assert file_identity(store/receipt['manifest'])['sha256'] == receipt['sha256']
    for name, identity in manifest['files'].items():
        assert file_identity(store/name) == identity, name
    assert file_identity(store/report['restart']) == report['restart_identity']
    def product(suffix):
        return next(store/n for n in manifest['files'] if n.endswith(suffix))
    with np.load(store/report['restart']) as data:
        p=data['coords'];z=data['height'];codes=data['codes'];signed=data['ruled'];tid=int(data['terminal_index'])
        keep=data['terminal_valid'];wet=data['terminal_wet'];bed=data['terminal_bed']
        h,w=map(int,data['subdivision']);lat,lon,dy,dx=map(float,[data['lat'],data['lon'],data['dy'],data['dx']])
    with np.load(product('/receivers.npz')) as flow:
        np.testing.assert_array_equal(flow['coords'],p)
        np.testing.assert_array_equal(flow['codes'],codes)
        np.testing.assert_array_equal(flow['moves'][1:],MOVES)
    with np.load(product('/geography.npz')) as geo:
        box=geo['bbox'];background=geo['background'];original_signed=geo['signed'];regular=geo['dry'];marine=geo['marine']
    declared.require_inside('lp',box.tolist(),root=root)
    local=p-box[:2]
    np.testing.assert_array_equal(signed,original_signed[tuple(local.T)])
    assert signed.sum()==1812 and not signed[tid]
    assert np.all(z[tid,wet]==0.) and np.all(bed[wet]<0.)
    point_index={tuple(q):i for i,q in enumerate(p)}
    ys,xs=np.indices((h,w))
    valid=np.ones(z.shape,bool);valid[tid]=keep
    dry=valid.copy();dry[tid,wet]=False
    assert np.isfinite(z[valid]).all() and np.all(z[dry]>0.)
    assert np.all(codes[dry]>=1) and np.all(codes[dry]<=8)
    assert not np.any(codes[~dry])
    # Read each delivered geographic tile and compare every populated cell.
    verified=0;tile_count=0
    for name in manifest['files']:
        if not name.endswith('.tif'):
            continue
        with rasterio.open(store/name) as ds:
            assert ds.count==2 and ds.crs and abs(ds.transform.a-dx)<1.e-12 and abs(ds.transform.e+dy)<1.e-12
            image=ds.read(masked=True).astype(float).filled(np.nan)
            for k,q in enumerate(p):
                row=int(round((lat-(q[0]-.5)*h*dy-ds.transform.f)/ds.transform.e))
                col=int(round((lon+(q[1]-.5)*w*dx-ds.transform.c)/ds.transform.a))
                if row<0 or col<0 or row+h>ds.height or col+w>ds.width:
                    continue
                got=image[0,row:row+h,col:col+w]
                expected=z[k].copy()
                expected[~valid[k]]=np.nan
                if k==tid:
                    expected[wet]=bed[wet]
                    stage=image[1,row:row+h,col:col+w]
                    assert np.all(stage[wet]==0.) and np.all(np.isnan(stage[~wet]))
                np.testing.assert_array_equal(got,expected)
                verified+=int(valid[k].sum())
        tile_count+=1
    assert verified==int(valid.sum())
    # A strictly descending, valid neighbour for every dry vertex proves finite paths end at the wet set.
    # Recalculate the steepest local neighbour independently in ordinary NumPy.
    total=0;minimum_drop=float('inf');signed_residual=[]
    for k,q in enumerate(p):
        best=np.zeros((h,w));expected=np.zeros((h,w),np.uint8)
        for number,(a,b) in enumerate(MOVES,1):
            yr=ys+a;xr=xs+b
            target_q=np.stack([np.full((h,w),q[0])+np.floor_divide(yr,h),
                               np.full((h,w),q[1])+np.floor_divide(xr,w)],axis=-1)
            dest=np.full((h,w),-1,np.int32)
            for nq in np.unique(target_q.reshape(-1,2),axis=0):
                mask=np.all(target_q==nq,axis=-1)
                dest[mask]=point_index.get(tuple(nq),-1)
            inside=dest>=0
            dr=yr%h;dc=xr%w
            safe=np.maximum(dest,0)
            inside &= valid[safe,dr,dc]
            if a and b:
                for off_y,off_x in ((a,0),(0,b)):
                    sy=ys+off_y;sx=xs+off_x
                    side_index=np.full((h,w),-1,np.int32)
                    for nq in np.unique(np.stack((q[0]+sy//h,q[1]+sx//w),axis=-1).reshape(-1,2),axis=0):
                        mask=(q[0]+sy//h==nq[0])&(q[1]+sx//w==nq[1])
                        side_index[mask]=point_index.get(tuple(nq),-1)
                    inside &= (side_index>=0)&valid[np.maximum(side_index,0),sy%h,sx%w]
            ew0=R*np.radians(dx)*np.cos(np.radians(lat-q[0]*h*dy))
            ew1=R*np.radians(dx)*np.cos(np.radians(lat-p[safe,0]*h*dy))
            distance=np.hypot(a*R*np.radians(dy),b*(ew0+ew1)*.5)
            drop=z[k]-z[safe,dr,dc]
            slope=np.where(inside,drop/distance,-np.inf)
            better=slope>best
            expected[better]=number
            best=np.maximum(best,slope)
            chosen=dry[k]&(codes[k]==number)
            assert np.all(inside[chosen]) and np.all(drop[chosen]>0.)
            if chosen.any():
                minimum_drop=min(minimum_drop,float(drop[chosen].min()))
        expected[~dry[k]]=0
        np.testing.assert_array_equal(expected,codes[k])
        total+=int(dry[k].sum())
        if signed[k]:
            yy=(ys+.5)/h-.5+local[k,0]
            xx=(xs+.5)/w-.5+local[k,1]
            reference=ndimage.map_coordinates(background,[yy,xx],order=1)
            signed_residual.append((z[k]-reference).ravel())
    assert total==exported['dry']
    residual=np.concatenate(signed_residual)
    assert residual.min()>=-100.001 and residual.max()<=100.001
    areas=defaultdict(float);counts=defaultdict(int)
    for k,q in enumerate(p):
        upper=lat-(q[0]-.5)*h*dy-np.arange(h)*dy
        cell_area=R*R*np.radians(dx)*(np.sin(np.radians(upper))-np.sin(np.radians(upper-dy)))*1.e-6
        name=f'{q[0]//96}/{q[1]//96}'
        counts[name]+=int(dry[k].sum())
        areas[name]+=float(np.sum(cell_area[:,None]*dry[k]))
    for name,row in exported['physical_blocks'].items():
        assert counts[name]==row['samples']
        assert abs(areas[name]-row['area_km2'])<1.e-6
    # Native-size windows use the actual geographic elevation mosaic.
    previews=[]
    points=p[signed]
    chosen=[('western',points[np.argmin(points[:,1])]),('central',points[len(points)//2]),('eastern',points[np.argmax(points[:,1])]),
            ('fjord-entry',p[tid])]
    with rasterio.open(store/exported['vrt']) as ds:
        for label,q in chosen:
            center_y=lat-q[0]*h*dy;center_x=lon+q[1]*w*dx
            half=125
            window=from_bounds(center_x-half*dx,center_y-half*dy,center_x+half*dx,center_y+half*dy,ds.transform).round_offsets().round_lengths()
            actual=ds.read(1,window=window,boundless=True,masked=True).astype(float).filled(np.nan)
            stages=ds.read(2,window=window,boundless=True,masked=True).astype(float).filled(np.nan)
            finite=np.isfinite(actual)
            nearest=ndimage.distance_transform_edt(~finite,return_distances=False,return_indices=True)
            height=actual[tuple(nearest)]
            gy,gx=np.gradient(height)
            gy/=R*np.radians(dy)
            gx/=R*np.radians(dx)*np.cos(np.radians(center_y))
            light=(.7071+.5*(gx-gy))/np.sqrt(1+gx*gx+gy*gy)
            scale=np.clip(1+1.6*(light-.7071),.35,1.35)
            rgb=np.clip(scale[...,None]*np.array([168,176,139]),0,255).astype('uint8')
            rgb[~finite]=[240,239,231]
            rgb[np.isfinite(stages)]=[82,151,177]
            file=args.out/(label+'-native-relief.png')
            Image.fromarray(rgb).save(file)
            previews.append(dict(name=label,image=file.name,center_latlon=[float(center_y),float(center_x)],
                                 span_km=[float(actual.shape[0]*R*np.radians(dy)/1000),float(actual.shape[1]*R*np.radians(dx)*np.cos(np.radians(center_y))/1000)]))
    write(args.out/'CHECK.json',dict(status='PASS',registry=exported['registry'],release=receipt['manifest'],
        terrain=exported['vrt'],dry_samples=total,dry_area_km2=sum(areas.values()),physical_blocks=exported['physical_blocks'],
        signed_dry_samples=int(signed.sum())*h*w,signed_residual_range_m=[float(residual.min()),float(residual.max())],
        all_dry_have_strict_steepest_descent_to_fjord=total,minimum_drop_m=minimum_drop,
        fixed_existing_wet=int(wet.sum()),verified_tile_count=tile_count,all_populated_gis_samples=verified,previews=previews,
        scope='Physical terrain and native relief checked. Full F3 appearance acceptance remains with the author.'))

if __name__=='__main__':
    dispatch(main)
