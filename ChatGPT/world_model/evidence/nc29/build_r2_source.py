"""Restartable production of geographically indexed 50 m fine fjord beds and free surfaces."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import time
from zipfile import ZipFile
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_fjord_terrain import BLOCK,GROUP,CRS,Segments
from world_model.lp_fjord_atlas import Hydrography,ROLES,save_array,read_array,tile_arrays
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json,resolve_asset
from screen import HERE,MODEL,POLICY
from index import FRAME

def get_inputs(preview=False):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    profile=store/'drainage/fjords/s13/carve-profiles-v1.npz'
    if preview:profile=profile.with_name('carve-profiles-preview-v1.npz')
    ident=file_identity(profile)
    tr=NativeTransform.from_json(root/FRAME)
    with np.load(profile,allow_pickle=False) as z:
        p={k:z[k] for k in ['native_yx','feature_offsets','width_m','floor_m','stage_m','parent_index','root_index','status','plate','order']}
        # This branch intersects the later D120 bank. Its local terrain is dispatched
        # separately so a ruling on the entrance never invalidates the other four plates.
        selected=np.flatnonzero(z['feature_id']=='LP_trunk_795')
        if len(selected)!=1:raise ValueError('Missing revised-bank branch')
        p['status'][p['root_index']==selected[0]]=9
    seg=Segments(p,tr)
    ledger=load_json(MODEL/'obligations/records/out/LEDGER.json')['inputs']['partition']
    source=resolve_asset(root,ledger['path'])
    if file_identity(source)['sha256']!=ledger['sha256']:raise ValueError('Partition fingerprint')
    with np.load(source) as z:cls,lake=z['cls'],z['lake_id']
    boxes=load_json(HERE/'screen_r1/out/SCREEN.json')['exclusions']['r135_clear_sea_boxes']
    water=Hydrography(store,cls,lake,tr,boxes)
    h=hashlib.sha256()
    for path in [Path(__file__),MODEL/'lp_fjord_atlas.py',MODEL/'lp_fjord_terrain.py',profile,root/FRAME]:
        h.update(bytes.fromhex(file_identity(path)['sha256']))
    h.update(bytes.fromhex(ledger['sha256']))
    return store,policy,seg,water,p,ident,h.hexdigest()[:14]

def region_name(y,x):return f'r{y:+04d}c{x:+04d}'.replace('+','p').replace('-','m')
def tile_region(path,region,p,seg,water):
    ry,rx=region;counts=np.zeros(7,np.int64);area=np.zeros(7,np.float64)
    installed=Counter();offered=Counter();by_plate=np.zeros(6,np.int64);pairs=Counter()
    written=[];extreme=[float('inf'),-float('inf')]
    with ZipFile(path,'w',allowZip64=True) as archive:
        for iy in range(GROUP):
            for ix in range(GROUP):
                by,bx=ry*GROUP+iy,rx*GROUP+ix
                members=seg.members(by,bx)
                if not len(members):continue
                bed,win,other,alt,hits=seg.render(by,bx)
                for i in np.flatnonzero(hits):offered[int(seg.owner[members[i]])]+=int(hits[i])
                if not np.any(win>=0):continue
                roles,owners,z,labels=water.roles(by,bx,bed,win,other,alt,seg.stage)
                yy,xx,cl,f,comp=labels
                cc=np.bincount(cl,minlength=7);counts+=cc
                if len(z):
                    if not np.all(np.isfinite(z)&(z<seg.stage[owners])):raise ValueError('Invalid bed')
                    extreme=[min(extreme[0],float(z.min())),max(extreme[1],float(z.max()))]
                    slots,num=np.unique(owners,return_counts=True)
                    installed.update(dict(zip(map(int,slots),map(int,num))))
                    by_plate+=np.bincount(p['plate'][owners].astype(int),minlength=6)
                # Exact inverse-grid scale at row and column: stores true spherical area separately from nominal grid area.
                from world_model.lp_fjord_terrain import inverse,project
                lat,lon=inverse(by*BLOCK+yy+.5,bx*BLOCK+xx+.5)
                scale=project(lat,lon)[2]
                area+=np.bincount(cl,weights=.0025/scale**2,minlength=7)
                differing=(cl==4)&(comp>=0)
                if differing.any():
                    links=np.sort(np.stack((f[differing],comp[differing]),axis=1),axis=1)
                    ids,num=np.unique(links[:,0].astype(np.int64)*len(seg.stage)+links[:,1],return_counts=True)
                    pairs.update(dict(zip(map(int,ids),map(int,num))))
                tag=f'{iy}_{ix}/'
                save_array(archive,tag+'role',roles);save_array(archive,tag+'feature',owners);save_array(archive,tag+'bed_m',z)
                written.append((iy,ix))
        saved=np.array(sorted(installed),dtype=np.int32)
        for name,v in [('blocks',np.array(written,dtype=np.uint8).reshape(-1,2)),('stage_slots',saved),('stage_m',seg.stage[saved]),('physical_counts',np.array([installed[int(i)] for i in saved],np.int64)),('offered_slots',np.array(sorted(offered),np.int32)),('offered_counts',np.array([offered[i] for i in sorted(offered)],np.int64)),('conflicting_pairs',np.array(sorted(pairs),np.int64)),('pair_cells',np.array([pairs[i] for i in sorted(pairs)],np.int64)),('grid_region_yx',np.array(region)),('role_counts',counts),('role_area_km2',area),('plate_counts',by_plate)]:
            save_array(archive,name,v)
    # Reopen the compressed region independently; a corrupt member or missing surface is a hard failure.
    readcounts=np.zeros_like(counts);readdry=0
    with ZipFile(path) as archive:
        stages=read_array(archive,'stage_m');ids=read_array(archive,'stage_slots')
        for y,x in read_array(archive,'blocks'):
            role,z,f=tile_arrays(archive,y,x);mask=role==1
            readcounts+=np.bincount(role[role>0],minlength=7)
            if np.any(mask):
                loc=np.searchsorted(ids,f[mask]);assert np.array_equal(ids[loc],f[mask])
                assert np.all(np.isfinite(z[mask])&(z[mask]<stages[loc]))
    np.testing.assert_array_equal(readcounts,counts)
    return dict(region=list(region),written_blocks=len(written),role_counts=counts.tolist(),role_area_km2=area.tolist(),plate_samples=by_plate.tolist(),min_max_elevation_m=(extreme if installed else None))

def main(work,out):
    t0=time.monotonic();out.mkdir(exist_ok=True,parents=True);work.mkdir(exist_ok=True,parents=True)
    preview=out.parent.name.startswith('pilot')
    store,policy,seg,water,p,ident,key=get_inputs(preview)
    regions=seg.regions();records=[]
    prefix=f'terrain/fjords/s13/atlas-{key}'
    if preview:
        choices=[]
        for k in range(1,6):
            matches=np.flatnonzero(p['plate'][seg.owner]==k)
            for candidate in matches[:min(len(matches),10000):79]:
                y,x,*_=seg.vertices[seg.start[candidate]]
                r=int(y//(BLOCK*GROUP)),int(x//(BLOCK*GROUP))
                if r not in choices:choices.append(r);break
        regions=choices
    for region in regions:
        name=region_name(*region);release=f'fjord-atlas-{key}-{name}'
        if not preview and (store/f'releases/{release}.json').exists():continue
        path=work/(name+'.npz')
        rec=tile_region(path,region,p,seg,water);rec['tile']=f'{prefix}/{name}.npz'
        if not preview:
            result=publish(store,release,{rec['tile']:(path,file_identity(path))},rec,policy,work)
            rec['manifest']=result['manifest']
        path.unlink();records.append(rec)
        (out/'BUILD.json').write_text(json.dumps(dict(sample_pitch_m=50,source=ident,atlas=key,total_regions=len(regions),preview=preview,completed=records,wall_seconds=time.monotonic()-t0),indent=2))
        if not preview and time.monotonic()-t0>370:break
    if not records:
        (out/'BUILD.json').write_text(json.dumps(dict(source=ident,atlas=key,total_regions=len(regions),preview=preview,completed=[])))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for k in ('out','work'):parser.add_argument('--'+k,type=Path,required=True)
    args,_=parser.parse_known_args();main(args.work,args.out)
