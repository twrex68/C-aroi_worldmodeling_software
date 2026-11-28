"""Trace the legacy 50 m wet component from the chosen bank down its branch and trunk onto native ocean."""
import os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window
from scipy import ndimage as nd
from pyproj import Transformer
from cearoi_native_geom_v1 import NativeTransform
from geography import SR,TRANSFORM
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent
PART='v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz'

def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination']);site=load_json(HERE/'choose_r2/out/RECEIVER.json')['selected']
    atlas=load_json(HERE.parent/'fc35/arcgis_r2/out/ARCGIS.json');master=store/atlas['source']
    assert file_identity(master)==atlas['identity']
    tr=NativeTransform.from_json(root/TRANSFORM);lat,lon=tr.latlon(0,0);lat1,lon1=tr.latlon(1,1)
    with np.load(root/PART) as f: water=(f['cls']<=1)&(f['lake_id']==0)
    cc,_=nd.label(water);ocean=cc==np.bincount(cc.ravel())[1:].argmax()+1;del cc,water
    path=store/'drainage/fjords/s13/carve-profiles-v1.npz'
    with np.load(path) as f:q={k:f[k] for k in ('feature_id','feature_offsets','native_yx','chainage_m','parent_index','parent_station_m','source_role','status','stage_m')}
    i=int(np.flatnonzero(q['feature_id']==site['name']).item());current=np.array(site['recipient']);route=[current];traces=[]
    while i>=0:
        begin,end=q['feature_offsets'][i:i+2];points=q['native_yx'][begin:end];station=q['chainage_m'][begin:end]
        j=int(np.argmin(np.linalg.norm(current-points,axis=1)))
        assert q['stage_m'][i]==0 and q['status'][i]==0
        traces.append(dict(feature=str(q['feature_id'][i]),starting_chainage_m=float(station[j]),parent_station_m=float(q['parent_station_m'][i])))
        route.extend(points[:j+1][::-1]);current=points[0];new=int(q['parent_index'][i])
        if new<0 or new==i:break
        assert len(traces)<12
        i=new
    assert traces[-1]['feature']==site['root']
    route=np.array(route);p0=route[0];last=route[-1]
    declared.require_inside('lp',[*(np.floor(route.min(axis=0))-10).astype(int).tolist(),*(np.ceil(route.max(axis=0))+11).astype(int).tolist()],root=root)
    size=256
    with rasterio.open(master) as ds:
        tf=Transformer.from_crs(SR,ds.crs,always_xy=True);rev=Transformer.from_crs(ds.crs,SR,always_xy=True);t=ds.transform
        xx,yy=tf.transform(lon+(lon1-lon)*route[:,1],lat+(lat1-lat)*route[:,0])
        rc=np.column_stack(((yy-t.f)/t.e,(xx-t.c)/t.a));xy=np.floor(rc[0]).astype(int);rad=1
        samples=[]
        for a,b in zip(rc,rc[1:]):
            gap=np.linalg.norm(b-a);samples.extend(np.linspace(a,b,max(2,int(np.ceil(gap/90))+1)))
        middle=np.unique(np.floor(np.array(samples)/size).astype(int),axis=0)
        tiles={tuple(v+[a,b]) for v in middle for a in range(-rad,rad+1) for b in range(-rad,rad+1)}
        valid_tiles={(i,j) for i,j in tiles if min(i,j)>=0 and (i+1)*size<=ds.height and (j+1)*size<=ds.width}
        blocks={};parents=[];sea_components=[];startid=-1
        def rootid(n):
            while parents[n]!=n:
                parents[n]=parents[parents[n]];n=parents[n]
            return n
        def union(a,b):
            a=rootid(int(a));b=rootid(int(b))
            if a!=b:parents[a]=b
        for i,j in sorted(valid_tiles):
            r0=i*size;c0=j*size
            d=ds.read(window=Window(c0,r0,size,size),masked=True).astype('float64').filled(np.nan)
            wet=(d[1]==0)&(d[0]<0)
            ids,n=nd.label(wet);offset=len(parents);parents.extend(range(offset,offset+n))
            ids=np.where(ids>0,ids+offset-1,-1)
            if r0<=xy[0]<r0+size and c0<=xy[1]<c0+size:startid=int(ids[tuple(xy-[r0,c0])])
            if n:
                rng=np.argwhere(wet)
                X=t.c+(c0+rng[:,1]+.5)*t.a;Y=t.f+(r0+rng[:,0]+.5)*t.e
                x,y=rev.transform(X,Y);naty=np.rint((y-lat)/(lat1-lat)).astype(int);natx=np.rint((x-lon)/(lon1-lon)).astype(int)
                nat=ocean[naty,natx]
                if nat.any():sea_components.extend(np.unique(ids[tuple(rng[nat].T)]))
            if (i-1,j) in blocks:
                pairs=np.column_stack((blocks[i-1,j][2],ids[0]));shared=pairs[(pairs>=0).all(axis=1)]
                for a,b in np.unique(shared,axis=0):union(a,b)
            if (i,j-1) in blocks:
                pairs=np.column_stack((blocks[i,j-1][3],ids[:,0]));shared=pairs[(pairs>=0).all(axis=1)]
                for a,b in np.unique(shared,axis=0):union(a,b)
            blocks[i,j]=[ids[0].copy(),ids[:,0].copy(),ids[-1].copy(),ids[:,-1].copy()]
    matched=startid>=0 and any(rootid(int(i))==rootid(startid) for i in sea_components)
    write(args.out/'OUTLET.json',dict(status='PASS' if matched else 'HELD',registered_branch=site['name'],route=traces,native_receiver=p0.tolist(),
         root_seaward_endpoint=last.tolist(),wet_four_connected_to_original_open_ocean=matched,source_50m_tiles=len(valid_tiles),
         connected_original_ocean_components=int(len(set(rootid(int(s)) for s in sea_components))),existing_wet_component_at_receiver=startid,
         source_identity=file_identity(master),source_profile=file_identity(path),scope='One common finite 0 m water surface and strictly submerged bed. Exact cardinal cell connectivity across every read tile face.'))
if __name__=='__main__':dispatch(main)
