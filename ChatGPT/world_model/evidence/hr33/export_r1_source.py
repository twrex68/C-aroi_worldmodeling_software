"""Install the refined hills in the exact V3 geographic frame and verify the three marine receivers."""
import os
from pathlib import Path
import tempfile

import numpy as np
import rasterio
from rasterio.windows import Window
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
HM=HERE.parent/'hm33'
OLD='lp-d111-hill-country-35-65-and-coast-v3'
NEW='lp-d111-hill-country-35-65-and-coast-v4'
MOVES=np.array([(0,0),(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)])


def term(z,code,p,sea):
    sy,sx=z.shape[1:]
    lookup={tuple(q):k for k,q in enumerate(p)}
    yr,xr=np.mgrid[:sy,:sx]
    ids=np.arange(z.size,dtype=np.int32).reshape(z.shape)
    for k,q in enumerate(p):
        if sea[k]:
            assert np.all(z[k]==0.) and (code[k]==0).all()
            continue
        dy,dx=MOVES[code[k]].transpose(2,0,1)
        y,x=yr+dy,xr+dx
        grid=np.array([[lookup.get((q[0]+a,q[1]+b),-1) for b in (-1,0,1)] for a in (-1,0,1)])
        t=grid[1+y//sy,1+x//sx]
        assert np.all(code[k]>0) and np.all(t>=0)
        corner=(dy!=0)&(dx!=0)
        assert (grid[1+y//sy,1][corner]>=0).all() and (grid[1,1+x//sx][corner]>=0).all()
        assert np.all(z[k]>z[t,y%sy,x%sx])
        ids[k]=(t*sy+y%sy)*sx+x%sx
    vector=ids.ravel()
    for _ in range(vector.size.bit_length()):
        hop=vector[vector]
        if np.array_equal(hop,vector):break
        vector=hop
    assert np.array_equal(vector,vector[vector])
    result=(vector//(sy*sx)).reshape(z.shape)
    assert sea[result].all()
    return result


def main(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(POLICY);store=Path(policy['destination'])
    prior=load_json(store/'releases'/(OLD+'.json'))
    last=load_json(HM/'readback_r4/out/READBACK.json')
    baseline=store/last['terrain']
    assert file_identity(baseline)==prior['files'][last['terrain']]
    old_restart=next(n for n in prior['files'] if n.endswith('terrain-and-drainage.npz'))
    assert file_identity(store/old_restart)==prior['files'][old_restart]
    refined=max(HERE.glob('refine_r*/out/HILLS.json'),key=lambda p:int(p.parents[1].name.split('_r')[1]))
    log=load_json(refined);packed=refined.parent/'HILLS.npz'
    assert log['packed']==file_identity(packed)
    with np.load(packed,allow_pickle=False) as f, np.load(store/old_restart,allow_pickle=False) as old:
        assert set(f.files)==set(old.files)
        for name in set(f.files)-{'height_m','receiver_code'}:np.testing.assert_array_equal(f[name],old[name])
        coords=f['coords'];z=f['height_m'];old_height=old['height_m'];sea=f['marine'];signed=f['ruled']
        sy,sx=f['subdivision'];codes=f['receiver_code']
        previous=term(old_height,old['receiver_code'],coords,sea)
        updated=term(z,codes,coords,sea)
        np.testing.assert_array_equal(updated,previous)
        np.testing.assert_array_equal(z[~signed],old_height[~signed])
    del previous,updated
    lo=coords.min(axis=0);hi=coords.max(axis=0)+1
    declared.require_inside('lp',[*map(int,lo),*map(int,hi)],root=data)
    num=int((~sea).sum()*sy*sx)
    assert num==last['dry_verified'] and int(sea.sum())==3
    with tempfile.TemporaryDirectory(dir=args.work) as d:
        d=Path(d);tif=d/'hills.tif'
        with rasterio.open(baseline) as src,rasterio.open(tif,'w',**src.profile) as dst:
            for band in (1,2):
                dst.set_band_description(band,src.descriptions[band-1]);dst.set_band_unit(band,src.units[band-1])
            dst.update_tags(**src.tags())
            for a in range(lo[0],hi[0],4):
                b=min(a+4,hi[0]);sl=Window(0,(a-lo[0])*sy,src.width,(b-a)*sy)
                bands=src.read(window=sl)
                for k in np.flatnonzero((coords[:,0]>=a)&(coords[:,0]<b)):
                    y=(coords[k,0]-a)*sy;x=(coords[k,1]-lo[1])*sx
                    band=1 if sea[k] else 0
                    np.testing.assert_array_equal(bands[band,y:y+sy,x:x+sx],old_height[k])
                    bands[band,y:y+sy,x:x+sx]=z[k]
                dst.write(bands,window=sl)
        prefix='hill-country/35-65-v4'
        dest=f'terrain/{prefix}/hills-and-coastal-join-50m.tif'
        dirs=d/'receivers.npz'
        np.savez_compressed(dirs,coords=coords,receiver_code=codes,sy_sx=[sy,sx],dy_dx=MOVES,
                            marine=sea,native_end=coords[sea])
        check=dict(status='PASS',registry=declared.record()['registry_sha256'],original=OLD,
              readback=last['manifest'],dry_verified=num,marine_stage_verified=last['marine_stage_verified'],
              physical_blocks=last['physical_blocks'],all_dry_km2=last['all_dry_km2'],
              cells_ending_at_same_marine_native=num,relative_to_previous=log['valley_refinement'],terrain=dest)
        write(d/'lineage.json',check)
        files={dest:tif,f'drainage/{prefix}/receivers.npz':dirs,f'restart/{prefix}/terrain-and-drainage.npz':packed,
               f'restart/{prefix}/verification.json':d/'lineage.json'}
        summary=dict(prior['summary'],terrain=dest,replaces=OLD)
        receipt=publish(store,NEW,{k:(v,file_identity(v)) for k,v in files.items()},summary,policy,d)
        for k,v in files.items():assert file_identity(store/k)==file_identity(v)
    write(args.out/'EXPORTED.json',dict(**check,release=receipt))


if __name__=='__main__':
    dispatch(main)
