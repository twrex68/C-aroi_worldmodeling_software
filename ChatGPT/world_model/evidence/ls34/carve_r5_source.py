"""Carve meridional interior parcels in bounded resumable batches."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import os
from pathlib import Path
import subprocess
import tempfile
import time
import traceback
import numpy as np
import cearoi_metric_v1 as planet
from world_model.lp_plain_catchment import raw_receivers
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.evidence.ln33.location import HERE,WHOLE,POLICY,write
from world_model.evidence.la33.alluvium import meridional as build_surface
from world_model.evidence.la33.relief import ShapeLimit


def groups(sites):
    def size(s):
        a,b,c,d=s['owner'];return (c-a)*(d-b)*s['sub'][0]*s['sub'][1]
    north=sorted((s for s in sites if s['shore']=='N'),key=lambda s:(size(s),s['id']))
    south=sorted((s for s in sites if s['shore']=='S'),key=lambda s:(size(s),s['id']))
    first=[north[0],south[0],north[len(north)//2],south[len(south)//2]]
    done={r['id'] for r in first}
    result=[first];q=[];cost=0
    for s in sorted((s for s in sites if s['id'] not in done),key=lambda s:(size(s),s['id'])):
        n=size(s)
        if q and (n+cost>1_400_000 or len(q)>=16):result.append(q);q=[];cost=0
        q.append(s);cost+=n
    if q:result.append(q)
    return result


def build_one(site,scratch,store,surface_constructor=build_surface):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',site['owner'],root=data)
    p=site['source'];c=site['coast'];north=site['shore']=='N'
    assert file_identity(store/'releases'/p['manifest'])['sha256']==p['manifest_sha']
    assert file_identity(store/p['receiver_and_restart'])['sha256']==p['restart_sha']
    assert file_identity(store/c['receiver_and_restart'])==c['packet_identity']
    with np.load(store/p['receiver_and_restart']) as old,np.load(store/c['receiver_and_restart']) as shore:
        coast=shore['land_height_m'];stage=shore['water_surface_m'];coast_rec=shore['receiver']
        coast=np.where(np.isfinite(coast),coast,stage)
        prior=old['land_height_m'];prior_rec=old['receiver_in_join']
        olat=old['latitude'];clat=shore['latitude'];lon=old['longitude']
        np.testing.assert_allclose(lon,shore['longitude'],rtol=0,atol=2.e-12)
    edge=prior[-1 if north else 0]
    try:
        z,fr,lat,panels,measures,dy,dx=surface_constructor(site,edge,p['frame'])
    except ShapeLimit as exc:
        return dict(id=site['id'],status='MORPHOLOGY_HELD',reason=str(exc),block=site['block'])
    hc,hp,hn=coast.shape[0],prior.shape[0],len(z);w=z.shape[1]
    old_y,coast_y,new_y=(hc,0,hc+hp) if north else (hn,hn+hp,0)
    zjoin=np.vstack([coast,prior,z] if north else [z,prior,coast])
    latitude=np.r_[clat,olat,lat] if north else np.r_[lat,olat,clat]
    np.testing.assert_allclose(np.diff(latitude),-fr['dlat_deg'],rtol=0,atol=3.e-12)
    wet=np.zeros_like(zjoin,bool);wet[coast_y:coast_y+hc]=np.isfinite(stage)
    dxall=fr['dlon_deg']*planet.KM_PER_DEG*1000*np.cos(np.radians(latitude))
    rec=raw_receivers(zjoin,~wet,dy,dxall)
    assert (rec[~wet]>=0).all()
    assert np.array_equal(rec[coast_y:coast_y+hc],np.where(coast_rec>=0,coast_rec+coast_y*w,-1))
    # The receiving packet already addresses the original two-raster join.
    shift=0 if north else hn*w
    assert np.array_equal(rec[old_y:old_y+hp],prior_rec+shift)
    ids=np.arange(rec.size,dtype=np.int32).reshape(rec.shape)
    dest=np.where(wet,ids,rec).ravel()
    for _ in range(rec.size.bit_length()):dest=dest[dest]
    assert wet.ravel()[dest].all()
    sl=np.s_[new_y:new_y+hn]
    marine=dest.reshape(rec.shape)[sl]-coast_y*w
    assert (marine>=0).all() and (marine<stage.size).all() and np.all(stage.ravel()[marine]==0)
    rr,cc=np.divmod(rec[sl],w)
    crossings=(rr>=old_y)&(rr<old_y+hp)
    assert crossings.any() and not np.any(crossings[1:] if north else crossings[:-1])
    path=scratch/'terrain.npz'
    np.savez_compressed(path,land_height_m=z,water_surface_m=np.full_like(z,np.nan),latitude=lat,longitude=lon,
        receiver_delta_row=(rr-(new_y+np.arange(hn)[:,None])).astype(np.int8),receiver_delta_col=(cc-np.arange(w)).astype(np.int8),
        terminal_in_coast=marine.astype(np.int32),inherited_edge_m=edge)
    sample_area=float(w*dx.sum()*dy/1.e6)
    b=dict(id=site['id'],shore=site['shore'],native_bbox=site['owner'],block=site['block'],district=p['district'],
        source_tile=p['tile'],prior_restart=p['receiver_and_restart'],prior_terrain=p['terrain'],prior_release=p['manifest'],
        prior_release_sha=p['manifest_sha'],coastal_restart=c['receiver_and_restart'],coastal_terrain=c['terrain'],
        source_sha256=p['restart_sha'],coast_packet=c['packet_identity'],frame=fr,subdivision_yx=site['sub'],
        dry_samples=z.size,dry_area_km2=sample_area,dry_range_m=[float(z.min()),float(z.max())],panels=panels,measures=measures,
        original_unchanged_receivers=(hc+hp)*w,receiving_face_crossings=int(crossings.sum()),fixed_sea_outlets=len(np.unique(marine)),
        packet=file_identity(path),native_distance_support_km=site['coast_km'],sample_pitch_m=[float(min(dx.min(),dy)),float(max(dx.max(),dy))],
        continuous_relief_version=2,registry=declared.record()['registry_sha256'])
    write(scratch/'construction.json',b)
    return dict(id=site['id'],status='VERIFIED',block=site['block'],samples=z.size,area_km2=sample_area)


def task(args):
    site,tmp,store=args
    declared.require_inside('lp',site['owner'],root=Path(os.environ['CEAROI_ROOT']))
    scratch=tmp/site['id'];scratch.mkdir()
    return build_one(site,scratch,store)


def main(work,out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=root)
    assert load_json(HERE/'fixtures_r4/out/FIXTURES.json')['status']=='PASS'
    plan=load_json(HERE/'survey_r1/out/CONTACTS.json');rivers=load_json(HERE/'corridors_r1/out/COURSES.json')
    assert plan['registry']==declared.record()['registry_sha256']
    store=Path(load_json(POLICY)['destination'])
    batches=groups(plan['contacts'])
    witness=load_json(HERE.parent/'la33/POLISH_GATE.json')
    assert load_json(HERE.parent/'la33'/witness['readback'])['status']=='PASS' and file_identity(HERE.parent/'la33/alluvium.py')['sha256']==witness['source']
    assert file_identity(HERE.parent/'la33/alluvial_contacts.py')['sha256']==witness['contacts_source']
    work.mkdir(exist_ok=True,parents=True)
    gis=root/'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'
    start=time.monotonic();status=[]
    for index,cohort in enumerate(batches):
        key=f'plain-interior-v2-ln33-{index+1:03d}';mf=store/'releases'/(key+'.json')
        ids=[r['id'] for r in cohort]
        if mf.exists():
            assert load_json(mf)['summary']['planned']==ids
            continue
        with tempfile.TemporaryDirectory(dir=work) as tmp:
            tmp=Path(tmp)
            safe=[r for r in cohort if r['id'] not in rivers['within_one_native_cell']]
            with ProcessPoolExecutor(max_workers=2) as pool:
                outcomes=list(pool.map(task,[(r,tmp,store) for r in safe]))
            outcomes.extend(dict(id=r['id'],block=r['block'],status='RIVER_CONTACT_HELD',reason='Realized waterway approaches footprint')
                            for r in cohort if r['id'] in rivers['within_one_native_cell'])
            snapshot=out.parent.parent/(out.parent.name+'_source.py')
            write(tmp/'work.json',dict(key=key,planned=ids,outcomes=outcomes,
                  snapshot=snapshot.relative_to(HERE.parents[3]).as_posix()))
            result=subprocess.run([str(gis),'-B',str(HERE/'install.py'),str(tmp)],capture_output=True)
            if result.returncode:
                (out/'GIS_ERROR.txt').write_bytes(result.stdout+result.stderr)
                raise RuntimeError('GIS readback failed; see GIS_ERROR.txt')
            s=load_json(mf)['summary']
            status.append(dict(batch=key,samples=s['dry_samples'],outcomes=s['outcomes'],release=file_identity(mf),dry_area_km2=s['dry_area_km2']))
            write(out/'PUBLISHED.json',dict(group_count=len(batches),batches=status))
        if index==0 or time.monotonic()-start>260:break
    if not status:write(out/'PUBLISHED.json',dict(group_count=len(batches),batches=[],all_groups_present=True))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('work','out'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
