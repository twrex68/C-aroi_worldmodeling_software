"""Verify geometric custody, separate water and land, independent drainage and all D-113 measures."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import shutil
import tempfile
import traceback

import numpy as np
from scipy import ndimage
import cearoi_metric_v1 as planet
from world_model.district_carver import LEVEL_PLAIN_PROFILE, LEVEL_PLAIN_PROFILE_SHA256
from world_model.district_descriptors_v5 import generated_metric_summary
from world_model.lp_district_window import grid_window
from world_model.lp_coastal_ground import CoastalGround
from world_model.lp_reviewed_coast import CENSUS, TILES_SHA, FACES_SHA, SEED, ReviewedCoasts
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
CHECKOUT=HERE.parents[3]


def overlap(a,b):
    return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]


def sea_destinations(raw,wet,pitch):
    h,w=wet.shape
    z=raw.ravel()
    pad=np.pad(raw,1,constant_values=np.nan)
    idx=np.arange(z.size).reshape(h,w)
    dest=idx.copy()
    best=np.zeros_like(raw)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if dy==dx==0:
                continue
            neighbor=pad[1+dy:1+dy+h,1+dx:1+dx+w]
            fall=(raw-neighbor)/np.hypot(50.*dy,pitch[:,None]*dx)
            use=(fall>best)&~wet
            dest[use]=idx[use]+dy*w+dx
            best[use]=fall[use]
    assert (best[~wet]>0).all(), 'Unintended raw sink'
    dest=dest.ravel()
    for _ in range(z.size.bit_length()):
        dest=dest[dest]
    assert wet.ravel()[dest].all(), 'A raw drainage route misses marine water'
    return len(np.unique(dest[~wet.ravel()]))


def verify(row,tile,ranges,faces,models,work):
    root=Path(os.environ['CEAROI_ROOT'])
    box=tile['native_bbox']
    declared.require_inside('lp',box,root=root)
    journal=CHECKOUT/row['journal']
    doc=load_json(journal/'commit-000001.json')
    assert row['commit_sha256']==file_identity(journal/'commit-000001.json')['sha256'] and row['exact_resume']
    blob=journal/doc['blob']['path']
    ident=file_identity(blob)
    assert ident['sha256']==doc['blob']['sha256']==row['blob_sha256'] and ident['bytes']==doc['blob']['bytes']
    state=doc['state']
    model=models['lp_coastal_ground.py' in state['code_sha256']]
    # Run the public resume entry in this fresh process on the original
    # bytes in a scratch journal. Historical owner directories stay read-only.
    with tempfile.TemporaryDirectory(dir=work) as scratch:
        scratch=Path(scratch)
        shutil.copytree(journal,scratch/'journal')
        assert model.execute(tile['id'],scratch,resume=True)==state
        assert file_identity(scratch/'journal/commit-000001.json')['sha256']==row['commit_sha256']
        assert file_identity(scratch/'journal'/doc['blob']['path'])==ident
    assert state['native_bbox']==box and state['request']['id']==tile['id'] and state['source_sha256']['shore_contacts']==FACES_SHA
    assert state['request']['seed']==SEED + tile['frontage_yx'][0]*8192 + tile['frontage_yx'][1]
    with np.load(blob,allow_pickle=False) as arr:
        z,sea,receivers,lat,lon,y,x=[arr[k] for k in ('land_height_m','water_surface_m','receiver','latitude','longitude','native_y','native_x')]
    dry=np.isfinite(z)
    wet=np.isfinite(sea)
    assert list(z.shape)==tile['shape'] and (dry^wet).all() and dry[:,:-1].all() and wet[:,-1].all()
    assert (sea[wet]==0).all() and (z[dry]>0).all() and int(dry.sum())==tile['dry_cells']==state['land_cells']
    assert [int(y.min()),int(x.min()),int(y.max())+1,int(x.max())+1]==box
    original=grid_window(model.partition,'cls',box)[y-box[0],x-box[1]]
    exclusions=model.accepted.window(box)[0]
    assert np.all(original[dry]==12) and np.all(original[wet]==0)
    assert not np.any(exclusions['reserved_level_plain'][y[dry]-box[0],x[dry]-box[1]])
    assert set(zip(y[:,-2],x[:,-2],y[:,-1],x[:,-1])) <= faces
    full=np.where(dry,z,sea)
    assert np.all(receivers[wet]<0)
    parents=receivers.ravel().copy()
    land=np.flatnonzero(dry.ravel())
    assert np.all((parents[land]>=0)&(parents[land]<full.size))
    assert np.all(full.ravel()[parents[land]]<full.ravel()[land])
    sea_idx=np.flatnonzero(wet.ravel())
    parents[sea_idx]=sea_idx
    for _ in range(full.size.bit_length()):
        parents=parents[parents]
    assert wet.ravel()[parents].all()
    frame=state['frame']
    np.testing.assert_allclose(lat,frame['lat_n']-(np.arange(len(lat))+.5)*frame['dlat_deg'],rtol=0,atol=3e-13)
    np.testing.assert_allclose(lon,frame['lon_w']+(np.arange(len(lon))+.5)*frame['dlon_deg'],rtol=0,atol=3e-13)
    np.testing.assert_allclose(-np.diff(lat)*planet.KM_PER_DEG*1000,50.,rtol=0,atol=1e-7)
    pitch=frame['dlon_deg']*np.cos(np.radians(lat))*1000*planet.KM_PER_DEG
    assert np.max(abs(pitch-50))<.15, 'Unsupported east-west stretch'
    exits=sea_destinations(full,wet,pitch)
    core=dry.copy()
    core[:21]=False
    core[-21:]=False
    core[:,:21]=False
    core[:,-21:]=False
    metrics=generated_metric_summary(full,core,frame)['metrics']
    measured={k:metrics[k] for k in ranges}
    outside=[k for k,v in measured.items() if v is None or not np.isfinite(v) or not ranges[k][0]<=v<=ranges[k][1]]
    return dict(id=tile['id'],block=tile['block'],district=tile['district'],native_bbox=box,shape=tile['shape'],
                journal=row['journal'],commit_sha256=row['commit_sha256'],blob=blob.relative_to(CHECKOUT).as_posix(),
                blob_sha256=ident['sha256'],blob_bytes=ident['bytes'],frame=frame,land_cells=state['land_cells'],
                marine_stage_cells=len(sea_idx),area_km2=float(np.sum(dry*pitch[:,None])*50./1.e6),
                range_m=[float(np.min(z[dry])),float(np.max(z[dry]))],seed=state['request']['seed'],
                pitch_x_range_m=[float(pitch.min()),float(pitch.max())],raw_sea_outlets=exits,
                all_raw_and_saved_receivers_reach_zero_sea=True,measured_core_cells=int(core.sum()),
                measures=measured,outside=outside,exact_resume=True,fresh_worker_resume=True)


def check(out,work):
    root=Path(os.environ['CEAROI_ROOT'])
    models={False:ReviewedCoasts(root),True:CoastalGround(root)}
    work.mkdir(parents=True,exist_ok=True)
    planpath=CENSUS/'TILES.json'
    checked_sha(planpath,TILES_SHA)
    checked_sha(CENSUS/'COAST.json',FACES_SHA)
    coast=load_json(CENSUS/'COAST.json')
    faces={tuple(f) for f in coast['faces']}
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    with np.load(models[False].partition,allow_pickle=False) as archive:
        classes=archive['cls']
    start=np.zeros(classes.shape,bool)
    start[tuple(coast['marine_anchor'])]=True
    connected=ndimage.binary_propagation(start,structure=ndimage.generate_binary_structure(2,1),mask=classes==0)
    for y,x,v,u in faces:
        assert classes[y,x]==12 and v==y and u==x+1 and connected[v,u]
    assert int(connected.sum())==coast['marine_component_cells']
    del classes,connected,start
    plan=load_json(planpath)
    tiles={r['id']:r for r in plan['tiles']}
    boxes=[p['box'] for p in plan['existing']]
    for tile in tiles.values():
        assert not any(overlap(tile['native_bbox'],box) for box in boxes),'Overlapping ownership'
        boxes.append(tile['native_bbox'])
    profile=CHECKOUT/LEVEL_PLAIN_PROFILE
    checked_sha(profile,LEVEL_PLAIN_PROFILE_SHA256)
    ranges=load_json(profile)['referee_ranges']
    report=dict(schema='lp-reviewed-coastal-export-v1',planned=len(tiles),tile_plan_sha256=TILES_SHA,
                coast_faces_sha256=FACES_SHA,scalar_sha256=LEVEL_PLAIN_PROFILE_SHA256,
                independently_traced_marine_faces=len(faces),marine_component_cells=coast['marine_component_cells'],
                geographic_frame='north and west outer edges in Cëaroi degrees, positive angular step, row index southward',
                raster_fields=dict(land_height_m='metres above planet mean sea level; NaN on mapped sea',
                                   water_surface_m='0 m on mapped sea; NaN on land',
                                   latitude='row sample centres, degrees',longitude='column sample centres, degrees'),
                dry_area_unit='km2 on the project sphere',batches=[],tiles=[],outside_class=[],failed=[],pending=[])
    seen=set()
    construction_errors={}
    for batch in sorted(HERE.glob('build_r*/out/BUILD.json')):
        if batch.parent.parent.name=='build_r1':
            continue
        doc=load_json(batch)
        assert len(doc['built'])+len(doc['failed'])==doc['planned'], 'An owned batch is still running'
        report['batches'].append(dict(job=batch.parent.parent.name,summary_sha256=file_identity(batch)['sha256']))
        for rec in doc['failed']:
            construction_errors[rec['id']]=rec
        for row in doc['built']:
            key=row['id']
            assert key not in seen
            seen.add(key)
            try:
                detail=verify(row,tiles[key],ranges,faces,models,work)
                group='outside_class' if detail['outside'] else 'tiles'
                report[group].append(detail)
            except Exception:
                report['failed'].append(dict(id=key,traceback=traceback.format_exc()))
    report['recovered_construction_failures']=sorted(set(construction_errors)&seen)
    report['failed'].extend(construction_errors[key] for key in sorted(set(construction_errors)-seen))
    report['pending']=sorted(set(tiles)-seen-set(construction_errors))
    report['summary']=dict(eligible=len(tiles),independently_passed=len(report['tiles']),outside_class=len(report['outside_class']),
                           failed=len(report['failed']),pending=len(report['pending']),blocks=len({r['block'] for r in report['tiles']}),
                           unique_land_cells=sum(r['land_cells'] for r in report['tiles']),
                           unique_marine_stage_cells=sum(r['marine_stage_cells'] for r in report['tiles']),
                           unique_land_area_km2=sum(r['area_km2'] for r in report['tiles']),
                           rejected_metrics=dict(Counter(k for r in report['outside_class'] for k in r['outside'])))
    out.mkdir(parents=True,exist_ok=True)
    (out/'READY.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--work',type=Path,required=True)
    a,_=p.parse_known_args()
    try:
        check(a.out,a.work)
    except Exception:
        a.out.mkdir(parents=True,exist_ok=True)
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
