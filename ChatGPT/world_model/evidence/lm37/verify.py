"""Read every delivered 16/25 sample and prove finite drainage independently."""
import os
from collections import defaultdict
from pathlib import Path
import numpy as np
import rasterio
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent
MOVES=np.array([[0,0],[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[-1,1],[1,-1],[1,1]])
R=10512070.

def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    pub=load_json(HERE/'export_r1/out/PUBLISHED.json')
    selection=load_json(HERE/'SELECTED_SURFACE.json')
    assert selection['physical_and_native_shape_checks_passed'] is True
    finished=load_json(HERE/selection['finished_report'])
    plan=load_json(HERE/'plan_r2/out/PLAN.json')
    manifest=load_json(store/pub['release']['manifest'])
    assert file_identity(store/pub['release']['manifest'])['sha256']==pub['release']['sha256']
    for name,identity in manifest['files'].items():assert file_identity(store/name)==identity,name
    assert file_identity(store/finished['restart'])==finished['identity']
    with np.load(store/finished['restart']) as f:
        p=f['coords'];z=f['height'];wet=f['wet'];codes=f['codes']
        signed=f['signed'];stamp=f['source_stamp'];h,w=map(int,f['subdivision'])
        lat,lon,south,east=map(float,f['transform'])
    with np.load(store/plan['geography']) as f:
        box=f['bbox'];regular=f['dry'];marine=f['marine'];original_signed=f['signed'];original_stamp=f['source_stamp']
    declared.require_inside('lp',box.tolist(),root=root)
    np.testing.assert_array_equal(p,np.argwhere(regular|marine)+box[:2])
    local=tuple((p-box[:2]).T)
    np.testing.assert_array_equal(signed,original_signed[local])
    np.testing.assert_array_equal(stamp,original_stamp[local])
    np.testing.assert_array_equal(wet[:,h//2,w//2],marine[local])
    assert signed.sum()==4944 and stamp.sum()==3707
    assert np.isfinite(z).all() and np.all(z[~wet]>0.) and np.all(z[wet]==0.)
    assert np.all((codes[~wet]>=1)&(codes[~wet]<=8)) and np.all(codes[wet]==0)
    target=plan['seat']['effective_core_target_m']
    k=np.flatnonzero(np.all(p==plan['seat']['native_core_yx'],axis=1)).item()
    assert z[k,h//2,w//2]==target and z.max()==target and np.count_nonzero(z==target)==1
    assert target<=plan['seat']['effective_tier_cap_m']<=8424.
    lookup={tuple(q):i for i,q in enumerate(p)}
    ys,xs=np.indices((h,w))
    min_drop=float('inf');verified_flow=0;cross_native=0
    for k,q in enumerate(p):
        moves=MOVES[codes[k]]
        yr=ys+moves[:,:,0];xr=xs+moves[:,:,1]
        neighbors=np.full((3,3),-1,dtype=int)
        for a in range(-1,2):
            for b in range(-1,2):neighbors[a+1,b+1]=lookup.get((q[0]+a,q[1]+b),-1)
        dest=neighbors[1+yr//h,1+xr//w]
        dry=~wet[k];assert np.all(dest[dry]>=0)
        for off_y,off_x in ((moves[:,:,0],0),(0,moves[:,:,1])):
            sy=ys+off_y;sx=xs+off_x
            side=neighbors[1+sy//h,1+sx//w]
            assert np.all(side[dry]>=0)
        drop=z[k]-z[np.maximum(dest,0),yr%h,xr%w]
        assert np.all(drop[dry]>0.)
        if dry.any():min_drop=min(min_drop,float(drop[dry].min()))
        verified_flow+=int(dry.sum())
        cross_native+=int((dry&(dest!=k)).sum())
    prefix=pub['vrt'].rsplit('/',1)[0]+'/'
    seen=np.zeros(len(p),bool);samples=0
    for tile in pub['tiles_info']:
        top=np.array(tile['native_top']);bottom=np.array(tile['native_bottom'])
        chosen=np.flatnonzero(np.all((p>=top)&(p<bottom),axis=1))
        assert not seen[chosen].any()
        with rasterio.open(store/(prefix+tile['name'])) as ds:
            assert ds.count==2 and ds.crs and ds.units==('m','m')
            assert abs(ds.transform.a-east/w)<1.e-12 and abs(ds.transform.e-south/h)<1.e-12
            image=ds.read()
            occupied=np.zeros(image.shape[1:],bool)
            for k in chosen:
                y,x=(p[k]-top)*[h,w];sl=np.s_[y:y+h,x:x+w]
                np.testing.assert_array_equal(image[0][sl],np.where(wet[k],np.nan,z[k]))
                np.testing.assert_array_equal(image[1][sl],np.where(wet[k],0.,np.nan))
                occupied[sl]=True
                seen[k]=True;samples+=h*w
            assert np.isnan(image[:,~occupied]).all()
        with rasterio.open(store/(prefix+tile['shade'])) as ds:
            rgba=ds.read()
            assert ds.count==4 and all(i=='uint8' for i in ds.dtypes)
            assert np.all(rgba[3,occupied]==255) and np.all(rgba[3,~occupied]==0)
    assert seen.all() and samples==z.size
    with rasterio.open(store/pub['vrt']) as ds:
        assert ds.count==2 and ds.crs
        assert float(ds.tags(1)['STATISTICS_MAXIMUM'])==target
    with np.load(store/pub['drainage']) as f:
        np.testing.assert_array_equal(f['coords'],p);np.testing.assert_array_equal(f['codes'],codes)
        np.testing.assert_array_equal(f['wet'],wet);np.testing.assert_array_equal(f['moves'],MOVES)
    counts=defaultdict(int);areas=defaultdict(float)
    for k,q in enumerate(p):
        upper=lat+(q[0]-.5)*south+np.arange(h)*south/h
        row_area=R*R*np.radians(east/w)*(np.sin(np.radians(upper))-np.sin(np.radians(upper+south/h)))*1.e-6
        name=f'{q[0]//96}/{q[1]//96}'
        counts[name]+=int((~wet[k]).sum());areas[name]+=float(np.sum(row_area[:,None]*(~wet[k])))
    for name,row in pub['physical_blocks'].items():
        assert counts[name]==row['samples'] and abs(areas[name]-row['area_km2'])<1.e-6
    assert sum(counts.values())==verified_flow==pub['dry_samples']
    assert abs(sum(areas.values())-pub['dry_area_km2'])<1.e-6
    write(args.out/'VERIFIED.json',dict(status='PASS',registry=pub['registry'],terrain=pub['vrt'],
        shaded=pub['shaded'],restart=finished['restart'],release=pub['release'],
        dry_samples=verified_flow,wet_samples=int(wet.sum()),numeric_samples_read=samples,
        area_km2=sum(areas.values()),physical_blocks=pub['physical_blocks'],
        signed_native=int(signed.sum()),original_core_native=int(stamp.sum()),
        unique_original_peak_m=target,minimum_strict_descent_m=min_drop,cross_native_steps=cross_native,
        scope='Every delivered sample and receiver checked. Physical release; author visual acceptance not inferred.'))
if __name__=='__main__':dispatch(main)
