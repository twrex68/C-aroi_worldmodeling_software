"""Apply both D120 native wet-mask rulings to the complete fjord-country sea-contact inventory."""
import argparse
import os
from pathlib import Path
import tempfile
import traceback

import numpy as np
from scipy import ndimage

from build import FRAME, HERE, MODEL, POLICY, save, ship
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json


def pairs(dry, wet):
    return set(map(tuple, np.column_stack((dry,wet)).tolist()))


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(POLICY)
    store=Path(policy['destination'])
    base='drainage/fjords/s13/shore-faces.npz'
    active='drainage/fjords/s13/shore-faces-d120.npz'
    index='restart/fjords/s13/network-d120.json'
    source_index='restart/fjords/s13/network.json'
    original=load_json(store/source_index)
    assert declared.record()['registry_sha256']==original['registry_sha256']
    ledger=load_json(MODEL/'obligations/records/out/LEDGER.json')['inputs']['partition']
    assert file_identity(data/ledger['path'])['sha256']==original['partition_sha256']
    with np.load(data/ledger['path']) as z:
        cls,lake=z['cls'],z['lake_id']
    with np.load(store/base) as z:
        previous={k:z[k] for k in z.files}
    wet=cls<=1
    affected=np.zeros(cls.shape,bool)
    blocks=[]
    for i in (1,2):
        desc=load_json(store/f'restart/fjords/r13-{i}/revised-grid.json')
        source=desc['products']['native']
        receipt=load_json(store/f'releases/r13-revised-shore-and-trough-{i}.json')
        assert file_identity(store/source)==receipt['files'][source]
        assert desc['registry_sha256']==original['registry_sha256']
        with np.load(store/source) as z:
            y,x=z['origin_yx'].astype(int)
            mask,changes=z['wet'],z['changed']
            h,w=mask.shape
            sl=np.s_[y:y+h,x:x+w]
            assert np.array_equal(cls[sl],z['source_class'])
            assert np.array_equal(wet[sl]!=mask,changes)
            assert not affected[sl].any() and not changes[[0,-1]].any() and not changes[:,[0,-1]].any()
            assert not (changes & (lake[sl]>0)).any()
            wet[sl]=mask
            affected[sl]=changes
        blocks.append(dict(id=i,origin_yx=[int(y),int(x)],shape=[h,w],source=source,
            source_sha256=receipt['files'][source]['sha256'],face=desc['face_native_yx'],
            release=f'releases/r13-revised-shore-and-trough-{i}.json',face_class_land_to_water=desc['native_blocker_cells_cleared'],
            face_class_water_to_land=desc['native_shore_cells_restored']))
    old_d=previous['dry_yx'];old_w=previous['wet_yx']
    keep=~(affected[tuple(old_d.T)]|affected[tuple(old_w.T)])
    contact=set()
    for y,x in np.argwhere(affected):
        for dy,dx in ((0,-1),(0,1),(-1,0),(1,0)):
            v,w=y+dy,x+dx
            if wet[v,w]==wet[y,x]:
                continue
            d,o=((v,w),(y,x)) if wet[y,x] else ((y,x),(v,w))
            if not lake[d] and (cls[d]>=4 or affected[d]):
                contact.add((*d,*o))
    new=np.array(sorted(contact),dtype=np.uint16)
    d,n=new[:,:2],new[:,2:]
    tr=NativeTransform.from_json(data/FRAME)
    y,x=d.T.astype(int)
    v,w=n.T.astype(int)
    lat,lon=tr.latlon((y+v)/2.,(x+w)/2.)
    sy,sx=tr.step_km(lat)
    water_class=np.where(cls[v,w]<=1,cls[v,w],255).astype(previous['water_class'].dtype)
    extra=dict(dry_yx=d,wet_yx=n,water_class=water_class,mid_lat_deg=lat,mid_lon_deg=lon,
               face_length_km=np.where(y==v,sy,sx))
    current={k:np.concatenate((previous[k][keep],extra[k])) for k in previous}
    current['wet_source_native_class']=cls[tuple(current['wet_yx'].T)]
    current['dry_source_native_class']=cls[tuple(current['dry_yx'].T)]
    current['source_d120_changed_edge']=np.r_[np.zeros(int(keep.sum()),bool),np.ones(len(new),bool)]
    active_faces=pairs(current['dry_yx'],current['wet_yx'])
    outside=pairs(old_d[keep],old_w[keep])
    assert len(active_faces)==len(current['dry_yx']) and active_faces - contact==outside and not contact&outside
    assert np.all(wet[tuple(current['wet_yx'].T)]) and not np.any(wet[tuple(current['dry_yx'].T)])
    for k in previous:
        assert np.array_equal(previous[k][keep],current[k][:int(keep.sum())])
    ocean=ndimage.label(wet)[0]
    border=np.unique(np.concatenate((ocean[0],ocean[-1],ocean[:,0],ocean[:,-1])))
    for block in blocks:
        f=np.floor(np.array(block['face'])+.5).astype(int)
        assert ocean[tuple(f)]!=0 and ocean[tuple(f)] in border
        y,x=block['origin_yx'];h,w=block['shape']
        dxy=np.stack(np.indices((h-2,w-2)),axis=-1)+[y+1,x+1]
        # Reconstruct every edited edge in the patch separately, this time enumerating
        # dry donors (not changed samples), then checking each wet neighbor.
        reconstructed=set()
        for dy,dx in ((0,1),(-1,0),(0,-1),(1,0)):
            yn=dxy[...,0];xn=dxy[...,1];vw=(yn+dy,xn+dx)
            keep_dry=(~wet[yn,xn])&(lake[yn,xn]==0)&((cls[yn,xn]>=4)|affected[yn,xn])
            match=keep_dry & wet[vw] & (affected[yn,xn]|affected[vw])
            dd=dxy[match]
            reconstructed.update(pairs(dd,dd+[dy,dx]))
        local={q for q in contact if y<=q[0]<y+h and x<=q[1]<x+w}
        assert reconstructed==local and local
        block['effective_edited_edges']=len(local)
        block['sill_has_four_connected_route_to_exterior_ocean']=True
    config=dict(schema='lp-fjord-network-production-d120-v1',active_geometry_index=source_index,
        geometry_index_sha256=file_identity(store/source_index)['sha256'],active_coast_faces=active,
        baseline_coast_faces=base,baseline_coast_sha256=file_identity(store/base)['sha256'],
        native_geometry='For shoreline and receiver occupancy, both native D120 wet masks take precedence over signed source classes within their respective windows. Other native cells retain their signed source occupancy. The active face inventory already applies both corrections.',
        face_fields='D120 wet edits carry marine occupancy. Existing marine receivers keep their original 0/1 subclass. The water_class code 255 marks revised wet receivers whose original cell was dry; wet_source_native_class records the exact prior class.',
        current_registry=original['registry_sha256'],native_patch_sources=blocks,original_faces=len(old_d),
        retained_both_endpoints_unchanged=int(keep.sum()),removed_changed_faces=int((~keep).sum()),
        replacement_changed_faces=len(new),effective_faces=len(current['dry_yx']),
        effective_coastline_km=float(current['face_length_km'].sum()),
        verification='All unedited faces and attributes are byte-exact. Independent two-sided enumeration of each edited coastline agrees. Both registered sills join the exterior sea by a four-connected native route.')
    with tempfile.TemporaryDirectory(dir=args.work) as t:
        folder=Path(t);c=folder/'coast.npz';j=folder/'active.json'
        np.savez_compressed(c,**current)
        config['active_coast_sha256']=file_identity(c)['sha256']
        save(j,config)
        receipt=ship('lp-fjord-network-active-d120-v1',{active:c,index:j},
            dict(effective_faces=config['effective_faces'],mouths_applied=2,current_index=index),policy,args.work)
    with np.load(store/active) as z:
        assert all(np.array_equal(v,z[k]) for k,v in current.items())
    assert load_json(store/index)==config
    save(args.out/'COAST.json',dict(**config,status='PASS',release=receipt['release'],sha256=receipt['release_sha256']))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    args.work.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
