"""Stream independently drained 50 m inland terrain to immutable, restartable releases."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import time
import traceback

import numpy as np
from world_model.lp_plain_catchment import raw_receivers
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from world_model.evidence.la33.relief import ShapeLimit
from world_model.evidence.la33.alluvium import west as build_surface
from world_model.evidence.la33.location import HERE, EV, POLICY, WHOLE, write


def sample_count(site):
    a,b,c,d=site['owner']
    sy,sx=site['sub']
    return int((c-a)*(d-b)*sx*sy)


def plan_groups(sites):
    # The first release includes short and broad real parcels; later releases are bounded by samples.
    ordered=sorted(sites,key=lambda r:(sample_count(r),r['id']))
    mid=len(ordered)//2
    first=[ordered[0],ordered[mid]]
    first_ids={r['id'] for r in first}
    groups=[first]
    group=[]
    count=0
    for site in (r for r in ordered if r['id'] not in first_ids):
        n=sample_count(site)
        if group and (count+n>1_450_000 or len(group)>=15):
            groups.append(group)
            group=[]
            count=0
        group.append(site)
        count+=n
    if group:
        groups.append(group)
    return groups


def carve_task(args, surface_constructor=build_surface):
    site,temp,store=args
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',site['owner'],root=root)
    p=site['source'];coast=site['coast']
    assert file_identity(store/'releases'/p['manifest'])['sha256']==p['manifest_sha']
    assert file_identity(store/p['receiver_and_restart'])['sha256']==p['restart_sha']
    assert file_identity(store/coast['receiver_and_restart'])==coast['packet_identity']
    folder=temp/site['id']
    folder.mkdir()
    with np.load(store/p['receiver_and_restart']) as q, np.load(store/coast['receiver_and_restart']) as o:
        coast_land,coast_stage=o['land_height_m'],o['water_surface_m']
        coast_rec=o['receiver']
        old=q['land_height_m']
        old_rec=q['receiver_in_join']
        latitude=q['latitude']
        coast_height=np.where(np.isfinite(coast_land),coast_land,coast_stage)
        assert np.array_equal(latitude,o['latitude']) and np.all(old[:,-1]>old[:,-2])
        old_lon=q['longitude']
    try:
        dry,frame,panels,metrics,dy,dx=surface_constructor(site,old[:,-1],latitude,p['frame'])
    except ShapeLimit as exc:
        return dict(id=site['id'],block=site['block'],status='MORPHOLOGY_HELD',reason=str(exc),planned_cells=sample_count(site))
    coastal_width=coast_height.shape[1]
    downstream_width=coastal_width+old.shape[1]
    surface=np.column_stack([coast_height,old,dry])
    h,width=surface.shape
    active=np.ones_like(surface,bool)
    active[:,:coastal_width]=~np.isfinite(coast_stage)
    rec=raw_receivers(surface,active,dy,dx)
    assert np.isfinite(surface).all() and np.all(rec[active]>=0)
    def resized(old_index,w):
        return np.where(old_index>=0,(old_index//w)*width+old_index%w,-1)
    assert np.array_equal(rec[:,:coastal_width],resized(coast_rec,coastal_width))
    assert np.array_equal(rec[:,coastal_width:downstream_width],resized(old_rec,downstream_width))
    ids=np.arange(rec.size).reshape(rec.shape)
    dest=np.where(active,rec,ids).ravel()
    for _ in range(rec.size.bit_length()):
        dest=dest[dest]
    terminal=dest.reshape(rec.shape)[:,downstream_width:]
    assert np.all(terminal%width<coastal_width)
    ocean_id=(terminal//width*coastal_width+terminal%width).astype(np.int32)
    assert np.all(coast_stage.ravel()[ocean_id]==0.)
    next_row,next_col=np.divmod(rec[:,downstream_width:],width)
    source_cols=downstream_width+np.arange(dry.shape[1])[None,:]
    crosses=next_col<downstream_width
    assert crosses.any() and not crosses[:,1:].any()
    longitude=old_lon[-1]+np.arange(1,dry.shape[1]+1)*frame['dlon_deg']
    packet=folder/'terrain.npz'
    np.savez_compressed(packet,land_height_m=dry,water_surface_m=np.full_like(dry,np.nan),
        latitude=latitude,longitude=longitude,receiver_delta_row=(next_row-np.arange(h)[:,None]).astype(np.int8),
        receiver_delta_col=(next_col-source_cols).astype(np.int8),terminal_in_coast=ocean_id,inherited_edge_m=old[:,-1])
    item=dict(id=site['id'],status='VERIFIED',continuous_relief_version=2,native_bbox=site['owner'],block=site['block'],district=p['district'],
        prior_terrain=p['terrain'],prior_restart=p['receiver_and_restart'],coastal_terrain=coast['terrain'],
        coastal_restart=coast['receiver_and_restart'],prior_release=p['manifest'],prior_release_sha=p['manifest_sha'],
        source_sha256=p['restart_sha'],coast_packet=coast['packet_identity'],source_tile=p['tile'],
        frame=frame,subdivision_yx=site['sub'],dry_samples=dry.size,dry_area_km2=float(dry.shape[1]*dx.sum()*dy/1e6),
        dry_range_m=[float(dry.min()),float(dry.max())],panels=panels,measures=metrics,source_rows=h,
        original_unchanged_receivers=downstream_width*h,receiving_face_crossings=int(crosses.sum()),
        fixed_sea_outlets=len(np.unique(ocean_id)),packet=file_identity(packet),native_distance_support_km=site['coast_km'],
        sample_pitch_m=[float(min(dx.min(),dy)),float(max(dx.max(),dy))], registry=declared.record()['registry_sha256'])
    write(folder/'construction.json',item)
    return dict(id=site['id'],status='VERIFIED',block=site['block'],samples=dry.size,area_km2=item['dry_area_km2'])


def main(work,out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=data)
    assert load_json(HERE/'fixtures_r8/out/FIXTURES.json')['status']=='PASS'
    store=Path(load_json(POLICY)['destination'])
    inventory=load_json(HERE/'survey_r1/out/CONTACTS.json')
    assert inventory['registry']==declared.record()['registry_sha256']
    river_screen=load_json(HERE/'corridors_r1/out/COURSES.json')
    groups=plan_groups(inventory['contacts'])
    gis=data/'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'
    work.mkdir(exist_ok=True,parents=True)
    state=[]
    start=time.monotonic()
    witness=load_json(HERE/'POLISH_GATE.json')
    assert load_json(HERE/witness['readback'])['status']=='PASS' and file_identity(HERE/'alluvium.py')['sha256']==witness['source']
    assert file_identity(HERE/'alluvial_contacts.py')['sha256']==witness['contacts_source']
    for index in [10]+[i for i in range(len(groups)) if i!=10]:
        group=groups[index]
        key=f'plain-interior-v2-la33-{index+1:03d}'
        release=store/'releases'/(key+'.json')
        if release.exists():
            record=load_json(release)
            assert record['summary']['planned']==[r['id'] for r in group]
            continue
        # One committed release is a durable restart unit. Each process has two bounded constructors.
        with tempfile.TemporaryDirectory(dir=work) as scratch:
            scratch=Path(scratch)
            with ProcessPoolExecutor(max_workers=3) as pool:
                safe=[s for s in group if s['id'] not in river_screen['within_one_native_cell']]
                outcomes=list(pool.map(carve_task,[(s,scratch,store) for s in safe]))
                outcomes.extend(dict(id=s['id'],block=s['block'],status='RIVER_CONTACT_HELD',reason='Realized river course or its protected approach') for s in group if s['id'] in river_screen['within_one_native_cell'])
            snapshot=out.parent.parent/(out.parent.name+'_source.py')
            write(scratch/'work.json',dict(key=key,planned=[s['id'] for s in group],outcomes=outcomes,
                  snapshot=snapshot.relative_to(EV.parents[2]).as_posix()))
            result=subprocess.run([str(gis),'-B',str(HERE/'install.py'),str(scratch)],capture_output=True)
            if result.returncode:
                (out/'GIS_ERROR.txt').write_bytes(result.stdout+result.stderr)
                raise RuntimeError('GIS verification stopped; see GIS_ERROR.txt')
            check=load_json(release)
            assert check['summary']['planned']==[r['id'] for r in group]
            state.append(dict(batch=key,samples=check['summary']['dry_samples'],outcomes=check['summary']['outcomes'],
                              release=file_identity(release),dry_area_km2=check['summary']['dry_area_km2']))
            write(out/'PUBLISHED.json',dict(group_count=len(groups),batches=state))
        # Persist one small initial proof immediately; then stream work until a fresh owner is needed.
        if index==10 or time.monotonic()-start>275:
            break
    if not state:
        write(out/'PUBLISHED.json',dict(group_count=len(groups),batches=[],all_groups_present=True))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['work','out']:
        p.add_argument('--'+k,type=Path,required=True)
    args,_=p.parse_known_args();args.out.mkdir(exist_ok=True,parents=True)
    try:main(args.work,args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
