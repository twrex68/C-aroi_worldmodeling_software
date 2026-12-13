"""Dispatch complete fractional-grid east-facing plains and their unchanged original coastal outlets."""
import argparse,os,subprocess,tempfile,time,traceback
from pathlib import Path
import numpy as np
from world_model.evidence.la33.location import WHOLE,EV,POLICY,write
from world_model.evidence.la33.relief import ShapeLimit
from world_model.evidence.lc34.repair import adjust
from world_model.lp_plain_catchment import raw_receivers
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from east import construct
HERE=Path(__file__).resolve().parent

def batches(sites):
    ranked=sorted(sites,key=lambda s:(s['fine_samples'],s['id']))
    proof=[ranked[0],ranked[len(ranked)//2],ranked[-1]]
    todo=[r for r in ranked if r not in proof];result=[proof];running=[];total=0
    for r in todo:
        if running and (total+r['fine_samples']>1350000 or len(running)>=14):
            result.append(running);running=[];total=0
        running.append(r);total+=r['fine_samples']
    if running:result.append(running)
    return result

def build(r,tmp,store,gis):
    s=r['source'];name=r['id'];folder=tmp/name;folder.mkdir()
    declared.require_inside('lp',r['owner'],root=Path(os.environ['CEAROI_ROOT']))
    blob=store/s['blob'];assert file_identity(blob)==s['identity']
    with np.load(blob) as f:
        old=f['land_height_m'];water=f['water_surface_m'];saved=f['receiver'];latitude=f['latitude'];old_lon=f['longitude']
    z0=np.where(np.isfinite(old),old,water);ow=z0.shape[1]
    try:
        dry,fr,dx,dy,metrics,scale=construct(r,old,latitude)
        write(folder/'site.json',r)
        subprocess.run([str(gis),'-B',str(EV/'lc34/contacts.py'),str(folder)],check=True)
        faces=load_json(folder/'faces.json')
        with np.load(folder/'controls.npz') as controls:
            if faces:dry,metrics,report=adjust(dry,fr,'E',faces,controls)
            else:report=metrics
    except ShapeLimit as e:
        return dict(id=name,block=r['block'],status='MORPHOLOGY_HELD',reason=str(e))
    h,w=dry.shape
    both=np.column_stack([dry,z0]);drymask=np.ones(both.shape,bool);drymask[:,w:]=np.isfinite(old)
    rec=raw_receivers(both,drymask,dy,dx);oldraw=raw_receivers(z0,np.isfinite(old),dy,dx)
    prior=np.where(oldraw>=0,(oldraw//ow)*(ow+w)+w+oldraw%ow,-1)
    assert np.array_equal(rec[:,w:],prior)
    source_ids=np.arange(old.size).reshape(old.shape)
    archival=np.where(np.isfinite(old),saved,source_ids).ravel()
    physical=np.where(np.isfinite(old),oldraw,source_ids).ravel()
    assert (archival>=0).all() and (physical>=0).all()
    for _ in range(old.size.bit_length()):
        archival=archival[archival];physical=physical[physical]
    mismatch=int(np.count_nonzero(archival!=physical))
    if mismatch:
        return dict(id=name,block=r['block'],status='HISTORICAL_OUTLET_HELD',
                    reason=f'{mismatch} archived coastal assignments differ from the original raster at the measured latitude')
    assert np.all(rec[drymask]>=0)
    ids=np.arange(rec.size).reshape(rec.shape);dest=np.where(drymask,rec,ids).ravel()
    for _ in range(rec.size.bit_length()):dest=dest[dest]
    assert not drymask.ravel()[dest].any()
    terminal=dest.reshape(rec.shape)[:,:w]
    marine=(terminal//(w+ow)*ow+terminal%(w+ow)-w).astype(np.int32)
    assert np.all(water.ravel()[marine]==0.)
    next_y,next_x=np.divmod(rec[:,:w],w+ow)
    longitude=fr['lon_w']+(np.arange(w)+.5)*fr['dlon_deg']
    np.testing.assert_allclose(longitude[-1]+fr['dlon_deg'],old_lon[0],atol=3e-12,rtol=0)
    np.savez_compressed(folder/'terrain.npz',land_height_m=dry,water_surface_m=np.full_like(dry,np.nan),
        latitude=latitude,longitude=longitude,receiver_delta_row=(next_y-np.arange(h)[:,None]).astype(np.int8),
        receiver_delta_col=(next_x-np.arange(w)[None,:]).astype(np.int8),terminal_in_coast=marine)
    area=float(w*dy*dx.sum()/1e6)
    desc=dict(id=name,native_bbox=r['owner'],block=r['block'],district=s['district'],frame=fr,source_tile=name,source_terrain=s['terrain'],
            source_packet=s['blob'],source_identity=s['identity'],dry_samples=dry.size,dry_area_km2=area,pitch_m=[float(min(dx.min(),dy)),float(max(dx.max(),dy))],
            windows=metrics,contacts=faces,repair=report,scale=scale,old_receivers_unchanged=oldraw.size,
            legacy_receiver_comparable=bool(np.array_equal(saved,oldraw)),historical_terminal_differences=mismatch,
            original_pointer_differences=int(np.count_nonzero(saved!=oldraw)),marine_outlets=int(len(np.unique(marine))),
            maximum_primary_step_m=float(np.max(abs(dry[:,-1]-old[:,0]))),fine_footprint='west of and exactly contiguous with original coastal raster; ownership measured from geographic cell edges',
            registry=declared.record()['registry_sha256'])
    write(folder/'construction.json',desc)
    return dict(id=name,block=r['block'],status='VERIFIED',area_km2=area,samples=dry.size)

def main(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=root)
    plan=load_json(HERE/'survey_r1/out/CONTACTS.json');course=load_json(HERE/'survey_r1/out/COURSES.json')
    assert plan['registry']==declared.record()['registry_sha256']
    gis=root/'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe';store=Path(load_json(POLICY)['destination'])
    work.mkdir(parents=True,exist_ok=True);groups=batches(plan['contacts']);new=[];start=time.monotonic()
    for i,group in enumerate(groups):
        key=f'plain-interior-east-{i+1:03d}';manifest=store/'releases'/(key+'.json')
        ids=[s['id'] for s in group]
        if manifest.exists():
            assert load_json(manifest)['summary']['planned']==ids;continue
        with tempfile.TemporaryDirectory(dir=work) as tmp:
            tmp=Path(tmp);results=[]
            for s in group:
                if s['id'] in course['within_one_native_cell']:
                    results.append(dict(id=s['id'],block=s['block'],status='RIVER_CONTACT_HELD',reason='Realized mandatory river enters the geographic reservation'));continue
                results.append(build(s,tmp,store,gis))
            write(tmp/'work.json',dict(key=key,planned=ids,outcomes=results))
            run=subprocess.run([str(gis),'-B',str(HERE/'install.py'),str(tmp)],capture_output=True)
            if run.returncode:
                (out/'GIS_ERROR.txt').write_bytes(run.stdout+run.stderr);raise RuntimeError('GIS export stopped')
            new.append(dict(batch=key,planned=ids,manifest=file_identity(manifest)))
            write(out/'PUBLISHED.json',dict(batches=new,group_count=len(groups)))
        if i==0 or time.monotonic()-start>240:break
    if not new:write(out/'PUBLISHED.json',dict(batches=[],all_groups_present=True,group_count=len(groups)))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['work','out']:p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
