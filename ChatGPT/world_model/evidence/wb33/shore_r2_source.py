"""Count actual smooth river shore faces touching new banks, earlier terrain and missing ground."""
import os
from pathlib import Path
from collections import Counter
import numpy as np
import rasterio
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.evidence.wa33.common import POLICY,prior,write,dispatch

HERE=Path(__file__).resolve().parent
WATER='northeastern-drawn-river/lake-to-estuary-v1'
BANK='northeastern-drawn-river/river-banks-v1'


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination'])
    wu='northeastern-lake-to-existing-estuary-50m-v1';bl='northeastern-river-dry-banks-v1'
    with np.load(prior(store,wu,f'restart/{WATER}/terrain-controls.npz')) as f:
        p=f['coords'];w=f['water_m'];sy,sx=f['native_subdivisions'];salt=f['sea_block']
        lat=float(f['latitude_at_y0']);lon=float(f['longitude_at_x0']);dy=float(f['dlat_deg']);dx=float(f['dlon_deg'])
    with np.load(prior(store,bl,f'restart/{BANK}/banks.npz')) as f:
        bp=f['coords'];z=f['height']
    wi={tuple(pt):i for i,pt in enumerate(p)}
    bi={tuple(pt):i for i,pt in enumerate(bp)}
    yn,xn=np.indices((sy,sx))
    dst=[];fresh=[];joined=[]
    for k,pt in enumerate(p):
        valid=np.isfinite(w[k])
        if salt[k]:continue
        for dr,dc in ((0,1),(0,-1),(1,0),(-1,0)):
            gy=yn+dr;gx=xn+dc
            row,col=gy%sy,gx%sx
            lookup=np.array([[wi.get((pt[0]+a,pt[1]+b),-1) for b in (-1,0,1)] for a in (-1,0,1)])
            other=lookup[gy//sy+1,gx//sx+1]
            face=valid&((other<0)|~np.isfinite(w[other,row,col]))
            if not face.any():continue
            banks=np.array([[bi.get((pt[0]+a,pt[1]+b),-1) for b in (-1,0,1)] for a in (-1,0,1)])
            slot=banks[gy//sy+1,gx//sx+1]
            with_bank=(slot>=0)&np.isfinite(z[slot,row,col])
            dest=np.array([pt[0]*sy+gy[face]-sy//2,pt[1]*sx+gx[face]-sx//2]).T
            src=dest-np.array([dr,dc])
            dst.append(dest);fresh.append(src);joined.append(with_bank[face])
    dst=np.concatenate(dst);src=np.concatenate(fresh);new=np.concatenate(joined)
    dlat=lat-dst[:,0]*dy;dlon=lon+dst[:,1]*dx
    slat=lat-src[:,0]*dy;slon=lon+src[:,1]*dx
    historical=np.zeros(len(new),bool);conflict=np.zeros(len(new),bool);sources={}
    blocks=sorted({f'{(a//sy)//96}-{(b//sx)//96}' for a,b in dst})
    for block in blocks:
        for path in sorted((store/'terrain'/block).rglob('*.tif')):
            with rasterio.open(path) as ds:
                names=ds.descriptions
                bounds=ds.bounds
                def overlap(la,lo):
                    return np.flatnonzero((lo>=bounds.left)&(lo<bounds.right)&(la>bounds.bottom)&(la<=bounds.top))
                dryq=overlap(dlat,dlon);wetq=overlap(slat,slon)
                if not len(dryq)+len(wetq):continue
                if 'land_height_m' in names:
                    mask=np.isfinite(ds.read(names.index('land_height_m')+1))
                elif ds.count==1:
                    mask=np.isfinite(ds.read(1))
                else:
                    raise ValueError(f'Unclassified terrain bands in {path}: {names}')
                hits=[]
                for hits_at,la,lo,flag in ((dryq,dlat,dlon,historical),(wetq,slat,slon,conflict)):
                    c,r=(~ds.transform)*(lo[hits_at],la[hits_at])
                    assert np.all((c>=0)&(c<ds.width)&(r>=0)&(r<ds.height))
                    support=mask[r.astype(int),c.astype(int)]
                    flag[hits_at[support]]=True;hits.append(int(support.sum()))
                sources[path.relative_to(store).as_posix()]=dict(dry_face_hits=hits[0],wet_side_conflicts=hits[1])
    with np.load(HERE/'survey_r1/out/NATIVE.npz') as f:
        top,left=f['box'][:2];clsok=f['accepted'];owned=f['existing'];allow=f['eligible'];river=f['river']
    y=(dst[:,0]+sy//2)//sy-top;x=(dst[:,1]+sx//2)//sx-left
    reason=np.full(len(y),'unruled_here',dtype='<U40')
    reason[~clsok[y,x]]='different_or_reserved_dry_class'
    reason[river[y,x]]='subcell_margin_of_mapped_channel'
    reason[allow[y,x]]='eligible_but_regional_crest_or_fringe'
    reason[owned[y,x]]='older_or_reserved_footprint'
    reason[historical]='existing_dry_terrain'
    reason[new]='new_dry_bank'
    is_ns=src[:,0]!=dst[:,0]
    length=np.where(is_ns,10512.070*np.deg2rad(dx)*np.cos(np.deg2rad((slat+dlat)/2)),10512.070*np.deg2rad(dy))
    metrics={val:dict(faces=int(np.sum(reason==val)),edge_km=float(length[reason==val].sum())) for val in np.unique(reason)}
    assert not np.any(new & historical) and not conflict.any(),(int(np.sum(new & historical)),int(conflict.sum()))
    from scipy import ndimage
    root=Path(os.environ['CEAROI_ROOT'])
    partition=root/'v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz'
    assert file_identity(partition)['sha256']=='6c1a2c01bce5cd41e06374ed5f52843feb4af416e8b450ce0fa4fa474ad10ab1'
    rows,cols=clsok.shape
    with np.load(partition) as f:
        cls=f['cls'][top:top+rows,left:left+cols]
        lake=f['lake_id'][top:top+rows,left:left+cols]
    dry=(cls>=4)&(lake==0)
    nearest=ndimage.distance_transform_edt(~dry,sampling=(2246,1356),return_distances=False,return_indices=True)
    ly,lx=nearest[:,y,x]
    native_blocks=load_json(store/'restart/whole-LP/work-windows.json')['windows']
    blocks={r['block']:r for r in native_blocks}
    remaining=(~new)&(~historical)
    classes=Counter()
    for a,b in zip(ly[remaining],lx[remaining]):
        key=f'{(top+a)//96}/{(left+b)//96}'
        owner=blocks[key]
        classes[(key,owner['instance'],owner['class_id'],int(cls[a,b]))]+=1
    owners=[dict(block=k[0],district=k[1],district_class=k[2],native_class=k[3],unjoined_faces=count)
            for k,count in sorted(classes.items(),key=lambda pair:-pair[1])]
    write(args.out/'SHORE.json',dict(status='PASS',all_digital_wet_frontier_faces=len(new),units='four-neighbour pixel faces, includes limits at the lake and omitted shore terrain',
          new_faces=int(new.sum()),prior_face_samples=int(historical.sum()),new_old_dry_overlaps=int(np.sum(new & historical)),
          old_dry_at_new_wet_shore=int(conflict.sum()),by_reason=metrics,checked_older_terrain=sources,
          remaining_by_nearest_signed_dry_owner=owners,
          mask='Native signed class plus neighboring continuous banks. Remaining dry areas include distinct district terrain.',
          water_release=wu,dry_release=bl,registry=declared.record()['registry_sha256']))


if __name__=='__main__':
    dispatch(main)
