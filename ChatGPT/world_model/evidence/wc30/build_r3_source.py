"""Build the wet coastal strip of the native northeastern drawn drain at the existing bank grid spacing."""
import argparse
import heapq
import json
import os
import traceback
from pathlib import Path
import numpy as np
from scipy import ndimage
from world_model.obligations import declared
from world_model.safe_io import load_json, file_identity
from world_model.lp_district_window import grid_window, INPUTS
from census import HERE, EV, POLICY, REGION

SY, SX = 45, 29
ORIGIN = np.array([2332,7104])
BOX = [2325,7095,2376,7140]


def interpolate(z,y,x):
    """Planar triangles split from northwest to southeast, the signed diagonal used by these receivers."""
    i,j = np.floor(y).astype(int), np.floor(x).astype(int)
    u,v = y-i,x-j
    return ((1-np.maximum(u,v))*z[i,j]+np.maximum(u-v,0)*z[i+1,j]+
            np.maximum(v-u,0)*z[i,j+1]+np.minimum(u,v)*z[i+1,j+1])


def restore_known(z, rows, cols, source, controlled):
    """Carry the installed bank through its full extent, blending its correction over the next half-cell."""
    old = np.zeros(z.shape,bool)
    valid = np.isfinite(source)
    ii,jj=np.where(valid)
    i=rows[ii]; j=cols[jj]
    old[i,j]=True
    delta=np.zeros(z.shape)
    delta[i,j]=source[valid]-z[i,j]
    dist,near=ndimage.distance_transform_edt(~old,sampling=(1/SY,1/SX),return_indices=True)
    weight=np.maximum(0.,1-2*dist)
    correction=weight*delta[tuple(near)]
    correction[controlled & ~old]=0.
    z+=correction
    z[i,j]=source[valid]
    return old


def drain_water(stage, wet, salt, fixed):
    """Minimum lifts on editable water to give each cell a descending, wet-sided connection to the sea."""
    h,w=stage.shape
    result=np.full((h,w),np.inf)
    result[salt]=stage[salt]
    queue=[(float(stage[y,x]),int(y),int(x)) for y,x in np.argwhere(salt)]
    heapq.heapify(queue)
    while queue:
        value,y,x=heapq.heappop(queue)
        if result[y,x]!=value:
            continue
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
            i,j=y+dy,x+dx
            if i<0 or i>=h or j<0 or j>=w or not wet[i,j]:
                continue
            if dy and dx and not (wet[y,j] and wet[i,x]):
                continue
            original=stage[i,j]
            lowest=max(original,value+1e-8)
            if (fixed[i,j] and lowest>original) or lowest>=result[i,j]:
                continue
            result[i,j]=lowest
            heapq.heappush(queue,(lowest,i,j))
    if not np.isfinite(result[wet]).all():
        raise ValueError(f'{np.count_nonzero(wet&~np.isfinite(result))} wet samples have no outlet with the fixed stages')
    assert np.array_equal(result[wet&fixed],stage[wet&fixed])
    lift=result[wet]-stage[wet]
    assert np.all(lift>=0)
    result[~wet]=np.nan
    return result,dict(changed=int((lift>0).sum()),maximum_m=float(lift.max()))


def build(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    declared.require_inside('lp',REGION,root=data)
    root=Path(load_json(POLICY)['destination'])
    rel=load_json(root/'releases/24-74-absolute-water-001.json')
    bank=load_json(root/'releases/24-74-inland-bank-001.json')
    for files in (rel['files'],bank['files']):
        for name,ident in files.items(): assert file_identity(root/name)==ident
    with np.load(root/'water/24-74/absolute-channel-network.npz') as f:
        graph=dict(zip(map(tuple,f['native_yx']),map(tuple,f['receiver_yx'])))
        stages=dict(zip(map(tuple,f['native_yx']),f['water_surface_m']))
        terminals=set(map(tuple,f['marine_contacts_yx']))
    with np.load(root/'water/24-74/absolute-channel-stations-50m.npz') as f:
        seeds=set(map(tuple,f['source_yx']))
    selected=set(seeds)
    for p in seeds:
        while graph[p] not in selected and graph[p] not in terminals:
            p=graph[p]
            selected.add(p)
    outlets={graph[p] for p in selected if graph[p] in terminals}
    local=lambda p: (int(p[0]-BOX[0]),int(p[1]-BOX[1]))
    classes=grid_window(data/INPUTS['partition'][0],'cls',BOX)
    with np.load(root/'drainage/northeastern-lake/regional-base.npz') as f:
        b=f['native_bbox_yx']
        region=f['regional_ground_m'][BOX[0]-b[0]:BOX[2]-b[0],BOX[1]-b[1]:BOX[3]-b[1]]
    ground=(classes==12)&np.isfinite(region)
    near=ndimage.distance_transform_edt(~ground,sampling=(SY*49.915,SX*46.78),return_distances=False,return_indices=True)
    local_plain=region[tuple(near)].astype(float)
    raw=np.full(classes.shape,np.nan)
    owner=np.zeros(classes.shape,bool)
    for p,h in stages.items():
        i,j=local(p)
        if 0<=i<raw.shape[0] and 0<=j<raw.shape[1]:
            assert classes[i,j]==3
            raw[i,j]=h
    raw[classes==0]=0.
    for p in selected|outlets:
        i,j=local(p)
        assert 1<=i<raw.shape[0]-1 and 1<=j<raw.shape[1]-1
        owner[i,j]=True
    # Extrapolate the water surface behind dry boundaries solely to interpolate on signed water.
    indices=ndimage.distance_transform_edt(~np.isfinite(raw),return_distances=False,return_indices=True)
    water=raw[tuple(indices)]
    commit_path=Path('restart/24-74/inland-bank/journal/commit-000001.json')
    packet=(commit_path.parent/load_json(root/commit_path)['blob']['path']).as_posix()
    with np.load(root/packet) as saved:
        old_stage=saved['water_surface_m'];old_bed=saved['channel_bed_m']
        known_floor=saved['river_floor_m'][::SY]; old_lat=saved['latitude'];old_lon=saved['longitude']
    depth_at_control=float(old_stage[0,0]-known_floor[0])
    # Follow the previous bank's R12-3 method. A positive inlet depth is available from that actual bank.
    # Preserve the three constructed valley-floor controls and allow greater incision downstream.
    depth=np.maximum(depth_at_control,water-local_plain+30.)
    fixed={(2332+i,7104):float(water[local((2332+i,7104))]-h) for i,h in enumerate(known_floor)}
    for p,d in fixed.items():depth[local(p)]=d
    for p in sorted(selected,key=stages.__getitem__,reverse=True):
        target=graph[p]
        if target in fixed:
            assert depth[local(target)]+1e-8>=depth[local(p)]
        else:
            depth[local(target)]=max(depth[local(target)],depth[local(p)])
    # Odd subdivision centres put all native centres on fine grid and land/water faces between centres.
    rc=np.array(list(selected|outlets))
    lo=rc.min(axis=0); hi=rc.max(axis=0)
    ysteps=np.arange((lo[0]-BOX[0])*SY-SY//2,(hi[0]-BOX[0])*SY+SY//2+1)
    xsteps=np.arange((lo[1]-BOX[1])*SX-SX//2,(hi[1]-BOX[1])*SX+SX//2+1)
    y=ysteps[:,None]/SY; x=xsteps[None,:]/SX
    iy=np.floor(y+.5).astype(int); ix=np.floor(x+.5).astype(int)
    wet=owner[iy,ix]; salt=classes[iy,ix]==0
    stage=interpolate(water,y,x)
    # Bring the final half-cell grade to the actual marine face. The twelve marine recipients are exactly zero.
    fine_classes=classes[iy,ix]
    marine_distance=ndimage.distance_transform_edt(~salt,sampling=(1/SY,1/SX))
    stage*=np.clip(2*marine_distance,0.,1.)
    stage[salt]=0.
    dy_m,dx_m=49.915,46.78
    # Native cells without padding at the fine rectangle margin can have unobserved banks. Recover
    # their distance by querying an extended native partition on this identical fine grid.
    pad_y=SY;pad_x=SX
    ry=(np.arange(ysteps[0]-pad_y,ysteps[-1]+pad_y+1)[:,None]/SY+.5).astype(int)
    rx=(np.arange(xsteps[0]-pad_x,xsteps[-1]+pad_x+1)[None,:]/SX+.5).astype(int)
    strip=np.isin(classes[ry,rx],(0,3))
    bank_dist=ndimage.distance_transform_edt(strip,sampling=(dy_m,dx_m))[pad_y:-pad_y,pad_x:-pad_x]
    shore=np.maximum(0.,bank_dist-.5*dx_m)
    cross=1.-np.maximum(0.,1-shore/(.5*SX*dx_m))**2
    bed=stage-interpolate(depth,y,x)*cross
    # Projected native control positions and the original three-station bank are numerical boundary data.
    rows=(ORIGIN[0]-BOX[0])*SY-ysteps[0]+np.arange(len(old_lat))
    cols=(ORIGIN[1]-BOX[1])*SX-xsteps[0]+np.arange(len(old_lon))
    centres=((ysteps[:,None]%SY)==0)&((xsteps[None,:]%SX)==0)
    on_bank=restore_known(stage,rows,cols,old_stage,centres)
    restore_known(bed,rows,cols,old_bed,centres)
    assert np.all(wet[on_bank]) and not np.any(on_bank&salt)
    # Cells outside the mapped corridor and all unclaimed dry terrain carry NoData.
    stage[~wet]=np.nan; bed[~wet]=np.nan
    raw_stage=stage.copy()
    stage,repair=drain_water(raw_stage,wet,salt&wet,on_bank|centres|salt)
    assert repair['maximum_m']<.20,repair
    bed[wet]+=stage[wet]-raw_stage[wet]
    assert np.array_equal(np.isfinite(bed),wet) and np.all(stage[wet]>bed[wet])
    assert np.all(stage[wet&salt]==0.) and np.all(stage[wet&~salt]>0.)
    for p in selected|outlets:
        j=(p[0]-BOX[0])*SY-ysteps[0],(p[1]-BOX[1])*SX-xsteps[0]
        assert stage[j]==stages.get(p,0.), (p,stage[j],stages.get(p,0.))
    frame=load_json(root/'restart/24-74/inland-bank/physical-frame.json')['frame']
    yy=old_lat[0]-(ysteps-(ORIGIN[0]-BOX[0])*SY)*frame['dlat_deg']
    xx=old_lon[0]+(xsteps-(ORIGIN[1]-BOX[1])*SX)*frame['dlon_deg']
    new=out/'CHANNEL.npz'
    np.savez_compressed(new,bed_m=bed,water_m=stage,salt=wet&salt,retained_bank=on_bank,
                        latitude=yy,longitude=xx,native_origin_yx=BOX[:2],
                        fine_steps_y=ysteps,fine_steps_x=xsteps,native_subdivisions=[SY,SX],
                        source_yx=sorted(selected),receiver_yx=[graph[p] for p in sorted(selected)])
    doc=dict(registry=declared.record()['registry_sha256'],files=file_identity(new),bank_sha256=bank['files'][packet]['sha256'],
             shape=list(stage.shape),regional_datum=rel['summary']['regional_datum_sha256'],native_edges=len(selected),
             prior_edges=len(seeds),marine_controls=len(outlets),water_grade_repair=repair,wet=int(wet.sum()),marine=int((wet&salt).sum()),
             bank_exact=int(on_bank.sum()),wet_bounds_yxyx=[*lo.tolist(),*(hi+1).tolist()],
             depth_m=[float(np.nanmin(stage-bed)),float(np.nanmax(stage-bed))])
    (out/'BUILD.json').write_text(json.dumps(doc,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:
        build(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
