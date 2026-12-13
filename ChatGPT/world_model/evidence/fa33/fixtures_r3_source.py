"""Two-sized coastal rock and immutable coarse-shelf joins at their native/50 m boundary."""
import tempfile
from pathlib import Path
import os
import json
import numpy as np
import rasterio
from rasterio.transform import from_origin
from world_model.obligations import declared
from world_model.safe_io import file_identity
from regional_support import CHARTS, coastal_strip, shelf
from sites import dispatch,save
from batches import save_group,durable_groups
from faces import towards_face
from join import reconcile

def run(a):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    crs='+proj=lcc +lat_0=70 +lat_1=70 +lon_0=68 +R=10512070 +units=m +no_defs'
    records=[]
    with tempfile.TemporaryDirectory(dir=a.work) as dest:
        root=Path(dest)
        for i,(manifest,name) in enumerate(CHARTS):
            path=root/name;path.parent.mkdir(parents=True)
            datum=np.full((2,8,8),-9999.,np.float32)
            datum[0,1:4,2:6]=-170.-np.arange(12).reshape(3,4)
            datum[1,1:4,2:6]=0.
            with rasterio.open(path,'w',driver='GTiff',crs=crs,transform=from_origin(8000.*i,0.,250.,250.),
                count=2,height=8,width=8,dtype='float32',nodata=-9999.) as ds:ds.write(datum)
            m=root/manifest;m.parent.mkdir(exist_ok=True)
            save(m,dict(files={name:file_identity(path)}))
        for n in (80,110):
            aff=from_origin(-1000.,1000.,50.,50.)
            z=shelf(root,aff,(n,n),crs)
            assert np.sum(z[0]!=-9999.)==300
            assert set(z[1].ravel())=={-9999.,0.}
            for ry in range(3):
                for cx in range(4):
                    sy=20+5*(1+ry);sx=20+5*(2+cx)
                    assert np.all(z[0,sy:sy+5,sx:sx+5]==-170.-ry*4-cx)
            y,x=np.indices((n,n));bay=(x<20)&(y>0);wet=bay.copy();reserved=x==35
            strip=coastal_strip(wet,bay,np.full(x.shape,500.,float),reserved)
            assert not np.any(strip&reserved) and not np.any(strip&wet)
            assert np.all(strip[15,20:35]) and not strip[15,50]
            # All four orientations constrain the same physical eight-column
            # continuation while preserving independent fixed points.
            for side in ('north','south','east','west'):
                terrain=(np.indices((n,n)).sum(axis=0)-n).astype('float32')
                initial=np.stack([terrain,np.where(terrain<0.,0.,-9999.).astype('float32')])
                view=towards_face(initial,side)
                ghost=view[:,:,:32].copy();ghost[0]+=1.
                ghost[1]=np.where(ghost[0]<0.,0.,-9999.)
                pinned=np.zeros((n,n),bool);pinned[n//2,3]=True
                z0=view[:,n//2,3].copy();far=view[:,:,31].copy()
                reconcile(ghost,view,pinned)
                np.testing.assert_array_equal(view[:,n//2,3],z0)
                np.testing.assert_array_equal(view[:,:,31],far)
            records.append(dict(size=n,native_shelf_samples=12,display_samples=int((z[0]!=-9999.).sum()),
                fixed_water_stage=0.,dry_strip_covers_1500_m=True))
        store=root/'manufactured-installation';store.mkdir()
        folder=root/'scratch';folder.mkdir()
        payloads={};records_for_store=[]
        for n in (1,2):
            local=folder/f'input{n}.bin';local.write_bytes(bytes([32,n]))
            rel=f'terrain/test/{n}.bin';ident=file_identity(local)
            payloads[rel]=(local,ident)
            records_for_store.append(dict(tile=[5,n],identity=ident,terrain=rel))
        policy=dict(cap_bytes=10000000,min_free_bytes=0,audit_interval_bytes=10000000)
        first=save_group(store,folder,payloads,records_for_store,'analytic',policy)
        second=save_group(store,folder,payloads,records_for_store,'analytic',policy)
        assert first==second==durable_groups(store,'analytic')
        assert len(list((store/'releases').glob('*.json')))==1
    save(a.out/'FIXTURES.json',dict(status='PASS',charts=records))
if __name__=='__main__':
    dispatch(run)
