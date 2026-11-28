"""Trace the saved coastal-water elevations and compare the former bank and every original native datum."""
import argparse
import json
import os
import traceback
from pathlib import Path
import numpy as np
from scipy import ndimage
from cearoi_metric_v1 import gc_km
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from census import HERE,POLICY,REGION


def trace(surface,wet,salt,dy,dx):
    z=np.pad(np.where(wet,surface,np.inf),1,constant_values=np.inf)
    h,w=wet.shape
    ids=np.arange(h*w,dtype=np.int32).reshape(h,w)
    target=ids.copy()
    grade=np.zeros_like(surface)
    for y,x in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)):
        other=z[1+y:1+y+h,1+x:1+x+w]
        mask=wet & ~salt & np.isfinite(other)
        if y and x:
            mask &= np.isfinite(z[1+y:1+y+h,1:1+w]) & np.isfinite(z[1:1+h,1+x:1+x+w])
        g=(surface-other)/np.hypot(dy*y,dx*x)
        use=mask&(g>grade)
        target[use]=ids[use]+y*w+x
        grade[use]=g[use]
    flat=(target==ids)&wet&~salt
    dest=target.ravel()
    for _ in range(int(np.ceil(np.log2(wet.sum())))+1):
        jump=dest[dest]
        if np.array_equal(jump,dest):break
        dest=jump
    reached=salt.ravel()[dest].reshape(wet.shape)
    return target,flat,wet & ~reached


def check(folder,out):
    declared.require_inside('lp',REGION,root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination'])
    info=load_json(folder/'BUILD.json')
    assert file_identity(folder/'CHANNEL.npz')==info['files']
    with np.load(folder/'CHANNEL.npz') as f:
        stage=f['water_m'];bed=f['bed_m'];salt=f['salt'];on_bank=f['retained_bank']
        ys=f['fine_steps_y'];xs=f['fine_steps_x']; lat=f['latitude'];lon=f['longitude']
        origin=f['native_origin_yx'];sy,sx=f['native_subdivisions']
        rows=f['source_yx'];receivers=f['receiver_yx']
    def at(p):
        return (p[0]-origin[0])*sy-ys[0],(p[1]-origin[1])*sx-xs[0]
    with np.load(store/'water/24-74/absolute-channel-network.npz') as f:
        stages=dict(zip(map(tuple,f['native_yx']),f['water_surface_m']))
    with np.load(store/'water/24-74/absolute-channel-stations-50m.npz') as f:
        assert set(map(tuple,f['source_yx'])).issubset(map(tuple,rows))
    old=load_json(store/'releases/24-74-inland-bank-001.json')
    commit=store/'restart/24-74/inland-bank/journal/commit-000001.json'
    blob=commit.parent/load_json(commit)['blob']['path']
    assert file_identity(blob)==old['files'][blob.relative_to(store).as_posix()]
    with np.load(blob) as f:
        i=np.argmin(abs(lat-f['latitude'][0]));j=np.argmin(abs(lon-f['longitude'][0]))
        old_stage=f['water_surface_m'];oldbed=f['channel_bed_m'];supported=np.isfinite(old_stage)
        sl=np.s_[i:i+supported.shape[0],j:j+supported.shape[1]]
        assert np.array_equal(stage[sl][supported],old_stage[supported])
        assert np.array_equal(bed[sl][supported],oldbed[supported])
        assert np.allclose(lat[i:i+len(f['latitude'])],f['latitude'],rtol=0,atol=1e-12)
        assert np.allclose(lon[j:j+len(f['longitude'])],f['longitude'],rtol=0,atol=1e-12)
    assert on_bank.sum()==supported.sum()
    wet=np.isfinite(stage)
    assert np.array_equal(wet,np.isfinite(bed)) and np.all(stage[wet]>bed[wet])
    assert salt.any() and np.array_equal(stage[wet]==0,salt[wet])
    dx=1000*gc_km(lat[[0,-1]],lon[0],lat[[0,-1]],lon[1])
    dy=1000*gc_km(lat[0],lon[0],lat[1],lon[0])
    assert 0<dy<=50.000001 and np.all((dx>0)&(dx<=50.000001))
    bad_native_bed=[]; marine_ids=set()
    graph=dict(zip(map(tuple,rows),map(tuple,receivers)))
    for p,q in graph.items():
        assert stage[at(p)]==stages[p] and stage[at(q)]==stages.get(q,0.)
        assert stage[at(p)]>stage[at(q)]
        if stage[at(q)]==0:marine_ids.add(q)
        if bed[at(p)]<=bed[at(q)]:bad_native_bed.append([list(map(int,p)),list(map(int,q))])
    p=(2332,7104);course=[]
    while p in graph:
        course.append(p)
        p=graph[p]
    course.append(p)
    length=np.sum([1000*gc_km(lat[at(a)[0]],lon[at(a)[1]],lat[at(b)[0]],lon[at(b)[1]]) for a,b in zip(course,course[1:])])
    assert p==(2356,7130) and len(marine_ids)==12
    target,flat,stranded=trace(stage,wet,salt,dy,float(max(dx)))
    coord=np.argwhere(flat)
    coords=[[int(i),int(j),float(stage[i,j]),bool(on_bank[i,j])] for i,j in coord[:15]]
    details=dict(build_sha256=info['files']['sha256'],native_water_controls_exact=len(rows),sea_outlets=len(marine_ids),
                 previous_bank_exact=int(on_bank.sum()),fresh=int((wet&~salt).sum()),marine=int(salt.sum()),
                 worst_pitch_m=float(max(dy,max(dx))),fresh_strict_local_minima=len(coord),
                 unreached_fresh_samples=int(stranded.sum()),first_minima=coords,
                 native_bed_rises=bad_native_bed,through_course_km=float(length/1000),
                 through_course_bed_head_m=float(bed[at(course[0])]),through_course_bed_at_sea_m=float(bed[at(p)]))
    details['status']='PASS' if not stranded.any() and not bad_native_bed else 'REVIEW'
    (out/'CHECK.json').write_text(json.dumps(details,indent=2)+'\n',encoding='utf-8')
    if details['status']=='PASS':
        np.savez_compressed(out/'ROUTES.npz',receiver=np.where(wet,target,-1).astype(np.int32))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:
        folder=next(d/'out' for d in sorted(HERE.glob('build_r*'),reverse=True) if d.is_dir() and (d/'out/BUILD.json').exists())
        check(folder,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
