"""Reconcile the original R13 mouth openings to today's LP partition and publish masked 250 m controls."""
import argparse
import json
import os
from pathlib import Path
import tempfile
import time
import traceback

import numpy as np
from PIL import Image
from scipy import ndimage

from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent
MODEL = HERE.parents[1]
RF = 'v3_new_world/modeling/intermediates/rf1/'
BASE = Path('ChatGPT/world_model/evidence')
NATIVE = RF+'partition_20260924_v17d_lp/lp_partition.npz'
T = RF+'c1/refit_drymatched_20260918/lp/candidate_transform.json'
GLACIAL = RF+'glacial_20261030_native_downstream_v12_lp/'
HISTORY = RF+'glacial_overlay_20260920_v1/lp_glacial.npz'
REVIEW = 'Review/overlays and ai output/LP_suitability_review_20261018/'
POLICY = HERE.parent/'rg28/EXTERNAL_RETENTION.json'
PITCH = 250


def save(path, item):
    path.write_text(json.dumps(item, indent=2, allow_nan=False)+'\n',encoding='utf-8')


def sources(round_id):
    report = load_json(HERE.parent/round_id/'checkpoint/RETENTION.json')
    return {Path(row['path']).as_posix(): row['sha256'] for row in report['files']}


def body_files(body):
    head = BASE/'fm22'
    if body == 1:
        return head/'build_r1/out', head/'build_r3/out', head/'build_r2/out'
    return (head/'build_r5/out'/name for name in ('grade','bed','receiver'))


def region_names(data):
    result = {}
    for sea, name in [('libera','P1c_libera'),('kunis','P1e_kunis')]:
        doc = load_json(data/REVIEW/(name+'_boundary_registration.json'))['candidate_fill']
        result[sea] = doc
    return result


def region_at(data, locs, transform, names):
    result = {}
    wy, wx = transform.world_yx(locs[...,0],locs[...,1])
    for name, d in names.items():
        a,b,c,e = d['bbox_world_xyxy']
        valid = (wx>=a-.5)&(wx<c+.5)&(wy>=b-.5)&(wy<e+.5)
        found = np.zeros(locs.shape[:-1],bool)
        if valid.any():
            path = data/d['mask_path']
            assert file_identity(path)['sha256']==d['mask_sha256']
            with Image.open(path) as img:
                clip = np.array(img.crop((a,b,c+1,e+1)).convert('L'))
            yy,xx = np.floor(wy[valid]+.5).astype(int)-b, np.floor(wx[valid]+.5).astype(int)-a
            found[valid] = clip[yy,xx] > 0
        result[name] = int(found.sum())
    return result


def run(args):
    args.work.mkdir(parents=True,exist_ok=True)
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    registry = Registry(str(data),str(MODEL/'obligations/REGISTRY.json'))
    ledger = load_json(MODEL/'obligations/records/out/LEDGER.json')['inputs']['partition']
    assert ledger['path']==NATIVE and file_identity(data/NATIVE)['sha256']==ledger['sha256']
    old = load_json(HERE.parent/'mp22/map_r6/out/CONTACT.json')['sources']['partition']
    assert old['sha256']==ledger['sha256']
    with np.load(data/NATIVE) as z:
        cls,lake = z['cls'],z['lake_id']
    trans = NativeTransform.from_json(data/T)
    assert file_identity(data/T)['sha256']=='c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'
    glac = np.load(data/GLACIAL/'lp_glacial_touched.npy',mmap_mode='r')
    with np.load(data/HISTORY) as z:
        glacial_blocks = z['glacial']
    report = load_json(data/GLACIAL/'report.json')
    assert report['gates']['land_above_sea'] and report['inputs']['partition']=='partition_20260924_v17d_lp'
    fm, cb = sources('fm22'),sources('cb23')
    lookups = {}
    def signed(path, inventory):
        key = Path(path).as_posix()
        val = file_identity(data/path)['sha256']
        assert val==inventory[key], key
        lookups[key] = val
        return data/path
    names = region_names(data)
    policy = load_json(POLICY)
    assert policy['destination']==r'F:\LP-terrain'
    outputs=[]
    for body in (1,2):
        grade, walls, shelf = body_files(body)
        g = load_json(signed(grade/'GRADE.json',fm))
        w = load_json(signed(walls/'WALLS.json',fm))
        s = load_json(signed(shelf/'SHELF.json',fm))
        with np.load(signed(grade/'mouth_96_on.npz',fm)) as z:
            native = {k:z[k] for k in ('origin_yx','native_class','marine_stage_m','new_channel','protected')}
        with np.load(signed(walls/'sill_24.npz',fm)) as z:
            fixture = {k:z[k] for k in ('channel_250','stage_250','bed_250')}
        fresh_path = BASE/f'cb23/check_r2/out/tiles/r13_{body}_fresh_controls.npz'
        with np.load(signed(fresh_path,cb)) as z:
            fresh = {k:z[k] for k in ('native_yx','station_m','authored_bed_m','stage_m')}
        assert np.all(fresh['stage_m']==0) and fresh['authored_bed_m'][0]==-170 and np.isnan(fresh['authored_bed_m'][1:]).all()
        face = np.asarray(s['face_yx'])
        np.testing.assert_array_equal(fresh['native_yx'][0],face)
        y0,x0 = native['origin_yx']
        box = np.s_[y0:y0+96,x0:x0+96]
        np.testing.assert_array_equal(native['native_class'], cls[box])
        assert not (native['new_channel'] & (native['protected']|(lake[box]!=0))).any()
        axis = np.arange(-12000,12001,PITCH)
        across,along = np.meshgrid(axis,axis,indexing='ij')
        center=np.array(w['chart_center_yx'])
        affine=np.array(w['native_to_along_across_m'])
        yx = np.stack((along,across),axis=-1) @ np.linalg.inv(affine)+center
        y,x = np.floor(yx+.5).astype(int).transpose(2,0,1)
        wet = (cls[y,x]<=1)|(native['new_channel'][y-y0,x-x0])
        channel = native['new_channel'][y-y0,x-x0]
        np.testing.assert_array_equal(wet,np.isfinite(fixture['stage_250']))
        np.testing.assert_array_equal(channel,fixture['channel_250'])
        bed = fixture['bed_250']
        assert np.array_equal(np.isfinite(bed), channel) and -170==float(np.nanmin(bed)) and np.nanmax(bed)<=0.
        assert not (wet & (lake[y,x]!=0)).any()
        stage = np.where(wet,0.,np.nan)
        bbox = [int(y.min()),int(x.min()),int(y.max()+1),int(x.max()+1)]
        hits = registry.check({'bbox':bbox})
        relevant = [row['obligation_id'] for row in hits['hits'] if '117' in row['obligation_id'] or 'R13' in row['obligation_id'] or 'D110' in row['obligation_id']]
        assert any('117' in item for item in relevant)
        # Sample two mouth-widths down the original mouth heading on current ocean, measured from its original native face.
        # The dimensionless U-section represents a comparison of possible planforms without assigning offshore heights.
        width = g['width_km']*1000.
        downstream, sideways = np.meshgrid(np.arange(PITCH,2*width,PITCH),np.arange(-width,width+PITCH,PITCH),indexing='xy')
        test_yx = np.stack((downstream,sideways),axis=-1) @ np.linalg.inv(affine)+face
        ty,tx=np.floor(test_yx+.5).astype(int).transpose(2,0,1)
        marine=cls[ty,tx]==0
        envelope = np.clip(1.-(2*sideways/width)**2,0.,1.)
        potential = marine & (envelope>0)
        islands, n = ndimage.label(potential)
        seeds=np.unique(islands[:,0]); seeds=seeds[seeds!=0]
        attached = np.isin(islands,seeds)
        assert attached.any()
        ice=glac[ty,tx]
        block_history = glacial_blocks[ty//96,tx//96]
        mlat,mlon = trans.latlon(*face)
        center_latlon=list(map(float,trans.latlon(*center)))
        np.testing.assert_allclose(w['chart_center_latlon'],center_latlon,atol=.00001,rtol=0)
        source_names = region_at(data, test_yx[marine], trans, names)
        complete = dict(body=body,width_km=g['width_km'],chart_center_latlon=center_latlon,
            outlet_face_yx=face.tolist(),outlet_face_latlon=[float(mlat),float(mlon)],grid_samples=wet.size,
            marine_or_fjord=int(wet.sum()),fixed_channel_bed=int(channel.sum()),
            unsounded_wet=int((wet & ~channel).sum()),wet_stage_m=0.,sill_m=-170.,
            finite_wall_samples=int(np.count_nonzero(channel&(bed>-170.))), current_native_classes_exact=True,
            old_ocean_beds_admitted=0,diagnostic_reference_route_samples_omitted=len(fresh['station_m'])-1,
            review_strip_length_km=float(downstream.max()/1000),review_strip_ocean_samples=int(marine.sum()),
            ordinary_shelf_candidate_samples=int(marine.sum()),
            connected_trough_footprint_samples=int(attached.sum()), glacial_legacy_touched_in_test_water=int(ice[marine].sum()),
            glacial_district_overlay_in_test_water=int(np.count_nonzero(block_history[marine])),
            glacial_legacy_touched_known_land=int(glac[box][cls[box]>=4].sum()),
            nominal_trough_area_km2=round(float(attached.sum())*.0625,4),
            ordinary_shelf_imposed_trough_area_km2=0., special_sea_review_overlap=source_names,
            locator_obligations=relevant, source_sha256=dict(lookups))
        metadata=dict(schema='lp-r13-fresh-mouth-controls-250m-v1',datum='planet_mean_sea_level',
            extent_m=24000,spacing_m=PITCH,axes='rows across mouth, columns along mouth, coordinates at sample centres',
            native_to_along_across_m=affine.tolist(),native_center_yx=center.tolist(),
            explicit_face_position_yx=face.tolist(),face_fixed_bed_m=-170,face_fixed_stage_m=0.,
            provenance=complete,interpretation='Mouth depth only in the sanctioned opened channel. Other marine and existing fjord bed depths remain unassigned.',
            registry_sha256=declared.record()['registry_sha256'])
        with tempfile.TemporaryDirectory(dir=args.work) as tmp:
            folder=Path(tmp)
            tile=folder/'mouth.npz'; doc=folder/'grid.json'
            np.savez_compressed(tile,across_m=axis,along_m=axis,native_y=yx[...,0],native_x=yx[...,1],
                native_class=cls[y,x],opened_channel=channel,wet=wet,stage_m=stage,bed_m=bed,
                face_native_yx=face,face_bed_m=np.array(-170.),face_stage_m=np.array(0.))
            save(doc,metadata)
            files={f'water/fjords/r13-{body}/mouth-controls-250m.npz':tile,f'restart/fjords/r13-{body}/grid.json':doc}
            files={name:(p,file_identity(p)) for name,p in files.items()}
            for retry in range(60):
                try:
                    release=publish(Path(policy['destination']),f'fjord-mouth-r13-{body}-250m',files,
                        dict(body=body,role='fresh marine controls',fixed_bed_samples=int(channel.sum()),fixed_water_samples=int(wet.sum())),policy,args.work)
                except OSError as exc:
                    if getattr(exc,'winerror',None) not in (32,33) or retry==59:
                        raise
                    time.sleep(.2)
                else:
                    break
            complete['release']={k:release[k] for k in ('manifest','sha256')}
        np.savez_compressed(args.out/f'alternatives-{body}.npz',native_y=test_yx[...,0],native_x=test_yx[...,1],
            ocean=marine,ordinary_shelf_eligible=marine,possible_connected_trough=attached,
            comparison_relative_incision_weight=np.where(attached,envelope,0.),pitch_m=np.array(PITCH))
        outputs.append(complete)
    save(args.out/'BUILD.json',dict(status='PASS',mouths=outputs,eligibility='Ordinary shelf substrate is applicable seaward of each fjord; an ice stream crossing the shelf and a sediment source require spatial evidence. Dimensional offshore bed profiles remain unassigned.'))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
