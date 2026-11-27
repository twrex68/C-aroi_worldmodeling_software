"""Reassemble cropped panels, follow raw drops, and test the signed bed, stages and dry terrain."""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile
import traceback

import numpy as np
import cearoi_metric_v1 as planet
from world_model.district_carver import LEVEL_PLAIN_PROFILE,LEVEL_PLAIN_PROFILE_SHA256
from world_model.district_descriptors_v5 import generated_metric_summary
from world_model.lp_district_window import grid_window,INPUTS
from world_model.lp_drawn_channel_stages import NETWORK,NETWORK_SHA256
from world_model.lp_inland_bank import execute,REG,PLAN,PLAN_SHA,CROP
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[3]
JOURNAL=HERE/'build_r3/out/terrain/journal'


def read_split(blob,start,stop,out):
    with np.load(blob,allow_pickle=False) as f:
        arrays={k:f[k] if k in ('native_x','longitude') else f[k][start:stop] for k in f.files}
    np.savez_compressed(out,**arrays)


def verify(out,work):
    out.mkdir(parents=True,exist_ok=True)
    work.mkdir(parents=True,exist_ok=True)
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',CROP,root=root)
    plan=load_json(PLAN)
    checked_sha(PLAN,PLAN_SHA)
    checked_sha(NETWORK,NETWORK_SHA256)
    doc=load_json(JOURNAL/'commit-000001.json');state=doc['state']
    digest=file_identity(JOURNAL/'commit-000001.json')['sha256']
    blob=JOURNAL/doc['blob']['path']
    assert file_identity(blob)['sha256']==doc['blob']['sha256']
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        scratch=Path(tmp)
        shutil.copytree(JOURNAL,scratch/'journal')
        assert execute(root,scratch,resume=True)==state
        assert file_identity(scratch/'journal/commit-000001.json')['sha256']==digest
    middle=state['joined_row']
    h,w=state['frame']['H'],state['frame']['W']
    a=out/'NORTH.npz';b=out/'SOUTH.npz'
    read_split(blob,0,middle+1,a)
    read_split(blob,middle,h,b)
    arr={}
    with np.load(a,allow_pickle=False) as one,np.load(b,allow_pickle=False) as two,np.load(blob,allow_pickle=False) as master:
        for key in one.files:
            if key in ('longitude','native_x'):
                assert np.array_equal(one[key],two[key]);arr[key]=one[key]
            else:
                assert np.array_equal(one[key][-1],two[key][0],equal_nan=True)
                arr[key]=np.concatenate((one[key],two[key][1:]),axis=0)
            assert np.array_equal(arr[key],master[key],equal_nan=True)
    land=arr['land_height_m'];stage=arr['water_surface_m'];bed=arr['channel_bed_m']
    wet=np.isfinite(stage);dry=np.isfinite(land)
    assert (dry^wet).all() and np.array_equal(np.isfinite(bed),wet) and np.all(bed[wet]<stage[wet])
    assert np.array_equal(np.isfinite(arr['land_stage_sensitivity']),dry)
    netpath=root/INPUTS['partition'][0];checked_sha(netpath,INPUTS['partition'][1])
    classes=grid_window(netpath,'cls',CROP)
    iy,ix=arr['native_y']-CROP[0],arr['native_x']-CROP[1]
    nc=classes[iy[:,None],ix]
    assert np.array_equal(wet,nc==3) and np.array_equal(dry,nc==12)
    with np.load(NETWORK,allow_pickle=False) as n:
        fractions={tuple(p):float(v) for p,v in zip(n['native_yx'],n['stage_fraction'])}
        targets={tuple(p):tuple(q) for p,q in zip(n['native_yx'],n['receiver_yx'])}
        sea=set(map(tuple,n['marine_contacts_yx']))
    lake=state['source_lake_stage_m']
    lat,lon=arr['latitude'],arr['longitude']
    frame=state['frame']
    dx=np.cos(np.radians(lat))*frame['dlon_deg']*planet.KM_PER_DEG*1000
    dy=frame['dlat_deg']*planet.KM_PER_DEG*1000
    assert 45<dy<=50.000001 and np.all((45<dx)&(dx<=50.000001))
    c=state['bank_crest_col']
    stops=np.array([fractions[y,7104] for y in range(2332,2335)])
    head=np.interp(np.arange(h),[0,middle,h-1],stops)
    assert np.allclose(stage[:,0],lake*head,rtol=0,atol=2e-12)
    assert (np.diff(stage[:,0])<0).all() and (np.diff(arr['river_floor_m'])<0).all()
    raw_floor=arr['local_plain_m']-30
    assert np.all(arr['river_floor_m']<=raw_floor+2e-12)
    np.testing.assert_allclose(arr['river_floor_m'],stage[:,0]+np.minimum.accumulate(raw_floor-stage[:,0]),rtol=0,atol=2e-12)
    water_native_path=[(2334,7104)]
    while water_native_path[-1] not in sea:
        key=water_native_path[-1]
        target=targets[key]
        assert target in sea or fractions[key]>fractions[target]
        water_native_path.append(target)
    # Take the unmodified saved heights, find each physically steepest D8 receiver and follow
    # them to either the wet strip or a checked downstream dryland handoff.
    zz=np.where(dry,land,stage)
    pad=np.pad(zz,1,constant_values=np.nan)
    ids=np.arange(zz.size).reshape(h,w)
    dest=ids.copy();best=np.zeros_like(zz)
    exits=np.zeros_like(wet);exits[:,-1]=True
    for ry in (-1,0,1):
        for rx in (-1,0,1):
            if ry==rx==0:continue
            diff=(zz-pad[1+ry:1+ry+h,1+rx:1+rx+w])/np.hypot(dy*ry,dx[:,None]*rx)
            use=(diff>best)&dry&~exits
            dest[use]=ids[use]+ry*w+rx
            best[use]=diff[use]
    assert np.all(best[dry&~exits]>0)
    rr=dest.ravel()
    for _ in range(zz.size.bit_length()):rr=rr[rr]
    routed=wet.ravel()[rr].reshape(h,w)
    assert np.all((wet|exits).ravel()[rr])
    assert np.all(routed[:,:c][dry[:,:c]]),'A raw bank route did not reach the drawn channel'
    with np.load(REG/'REGIONAL_BASE.npz',allow_pickle=False) as d:
        regional=d['regional_ground_m'][CROP[0]-1720:CROP[2]-1720,CROP[1]-6120:CROP[3]-6120].copy()
    receiving={}
    for row,path in enumerate(state['eastern_handoffs_by_row']):
        nodes=np.array(path)
        assert len(nodes)>1 and np.all(np.abs(np.diff(nodes[:,:2],axis=0)).sum(1)==1)
        assert land[row,-1]>nodes[0,2] and np.all(np.diff(nodes[:,2])<0)
        for py,px,val in path[:-1]:
            assert val==float(regional[py-CROP[0],px-CROP[1]])
        y,x,z=path[-1]
        if classes[y-CROP[0],x-CROP[1]]==0:
            assert z==0
        else:
            assert z==fractions[y,x]*lake
        receiving[y,x]=z
    profile=REPO/LEVEL_PLAIN_PROFILE
    checked_sha(profile,LEVEL_PLAIN_PROFILE_SHA256)
    refs=load_json(profile)['referee_ranges']
    core=np.zeros_like(dry)
    core[21:-21,c+21:-21]=True
    scores=generated_metric_summary(land,core,frame)['metrics']
    metrics={k:scores[k] for k in refs}
    passed={k:v is not None and refs[k][0]<=v<=refs[k][1] for k,v in metrics.items()}
    # Rebuild the dry bank at a +1 m source head independently using the profile.
    cols=np.arange(w)/plan['native_steps_yx'][1]
    bb=np.flatnonzero((cols>.5)&(np.arange(w)<c))
    ss=(cols[bb]-.5)/(cols[c]-.5)
    fraction=ss**2*(3-2*ss)
    replacement=(lake+1)*head[:,None]+(arr['crest_height_m'][:,None]-(lake+1)*head[:,None])*fraction
    np.testing.assert_allclose(replacement,land[:,bb]+arr['land_stage_sensitivity'][:,bb],rtol=0,atol=1e-11)
    return dict(schema='lp-24-74-inland-bank-verification-v1',status='PASS' if all(passed.values()) else 'BANK_PASS_PLAIN_CLASS_HELD',
                native_bbox=state['native_bbox'],frame=frame,grid_pitch_m=[dy,float(dx.min()),float(dx.max())],
                scoped_native_mask_exact=True,exact_fresh_resume=True,joined_shared_cells=w,joined_all_fields_exact=True,
                distinct_land_cells=int(dry.sum()),distinct_water_cells=int(wet.sum()),dry_area_km2=float((dry*dx[:,None]*dy).sum()/1e6),
                bank_river_draining_dry=int((dry[:,:c]&routed[:,:c]).sum()),other_plain_river_draining=int((dry[:,c:]&routed[:,c:]).sum()),
                dry_east_descending_to_native=int((dry&~routed).sum()),east_terminal_ocean_or_drawn=[[*k,v] for k,v in receiving.items()],
                water_stage_up_down_m=[float(stage[0,0]),float(stage[-1,0])],bed_up_down_m=[float(bed[0,0]),float(bed[-1,0])],
                connected_native_route_to_zero=[list(map(int,t)) for t in water_native_path],absolute_source_lake_stage_m=lake,
                signed_plain_core_cells=int(core.sum()),plain_metrics=metrics,plain_in_range=passed,
                replacement_datum_1m_error_max=float(np.max(abs(replacement-land[:,bb]-arr['land_stage_sensitivity'][:,bb]))),
                journal=JOURNAL.relative_to(REPO).as_posix(),commit_sha256=digest,blob=blob.relative_to(REPO).as_posix(),
                blob_sha256=doc['blob']['sha256'],blob_bytes=doc['blob']['bytes'],split_raster_sha256={p.name:file_identity(p)['sha256'] for p in (a,b)})


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True);p.add_argument('--work',type=Path,required=True)
    args,_=p.parse_known_args()
    try:
        report=verify(args.out,args.work)
        (args.out/'CHECK.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
