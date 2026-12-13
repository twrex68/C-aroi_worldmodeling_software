"""Bind the existing 106 mountain and its ruled apron to an unoccupied native marine approach."""
import csv
import hashlib
import os
import tempfile
from pathlib import Path

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from cearoi_metric_v1 import RADIUS_KM, plains_height_m
from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.hd35.survey import course
from world_model.evidence.ro28.region import RANGES, ROUGH, km, sphere
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_district_window import INPUTS, RF, grid_window
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_mega_rivers import REFERENCE, native_window
from world_model.lp_production_store import publish
from world_model.lp_river_meanders import TRANSFORM
from world_model.lp_terrain_bindings import LPGeologyMap, checked_sha
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
BOX=np.array([900,800,2400,3300])


def inset(target, source, source_box):
    top,left=np.maximum(source_box[:2],BOX[:2])
    bottom,right=np.minimum(source_box[2:],BOX[2:])
    if top>=bottom or left>=right:
        return
    target[top-BOX[0]:bottom-BOX[0],left-BOX[1]:right-BOX[1]]=source[
        top-source_box[0]:bottom-source_box[0],left-source_box[1]:right-source_box[1]]


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    catalogue=load_json(store/'restart/whole-LP/catalog-c83b7fb8984c/BUILD.json')
    declared.require_inside('lp',BOX.tolist(),root=root)
    part=root/INPUTS['partition'][0];checked_sha(part,INPUTS['partition'][1])
    cls=grid_window(part,'cls',BOX);lake=grid_window(part,'lake_id',BOX)
    rid=grid_window(root/RANGES,'range_id',BOX)
    rough=grid_window(root/ROUGH,'region_id',BOX)
    tr=NativeTransform.from_json(root/TRANSFORM)
    latitude,longitude=map(float,tr.latlon(0,0))
    south,east=np.array(tr.latlon(1,1))-[latitude,longitude]
    step=np.asarray(tr.mean_step_km(float(tr.latlon(1584,2448)[0])))
    source=EV/'hm33/survey_r1/out/16-25.npz'
    checked_sha(source,'921c1dc8862c6d409c2fdaa3021835bf85826dd3a170c4cbe2a9fa1877c9d6b8')
    with np.load(source) as f:
        original={k:f[k] for k in ('bbox','patch','stamp_id','classes','source_summit_m','base')}
    patch=np.zeros(cls.shape,bool);stamp=np.zeros_like(patch)
    inset(patch,original['patch'],original['bbox'])
    inset(stamp,(original['stamp_id']==106)&(original['classes']==5),original['bbox'])
    assert patch.sum()==4944 and stamp.sum()==3707 and not (patch&stamp).any()
    rows,cols=np.ogrid[BOX[0]:BOX[2],BOX[1]:BOX[3]]
    geology=LPGeologyMap.load().sample(rows,cols)
    held=(rid>0)|(geology>0)|(lake>0)
    level,_=AcceptedPlains().window(BOX.tolist())
    held|=level['accepted_level_plain'].astype(bool)
    guide=native_window(HERE.parents[3],REFERENCE,BOX.tolist())[0]['mega_river_guide']!=0
    held|=nd.binary_dilation(guide,iterations=6)
    registry=Registry(str(root))
    guards=[]
    for record in registry.rows:
        if record['status']!='CURRENT' or not record['obligation_id'].startswith(('OBL-R127-1-','OBL-R128-1-')):
            continue
        if record['locator'] is not None:
            mask=registry.locator_mask(record['locator'])
            held|=mask[BOX[0]:BOX[2],BOX[1]:BOX[3]]
            guards.append(record['obligation_id'])
    with (store/catalogue['land_coverage_table']).open(encoding='utf-8',newline='') as stream:
        occupied=[r['block'] for r in csv.DictReader(stream) if int(r['distinct_50m_dry_samples'])]
    for block in occupied:
        a,b=np.array(block.split('/'),int)*96
        top,left=np.maximum([a,b],BOX[:2]);bottom,right=np.minimum([a+96,b+96],BOX[2:])
        if top<bottom and left<right:
            held[top-BOX[0]:bottom-BOX[0],left-BOX[1]:right-BOX[1]]=True
    overlap=dict(signed=int(np.sum(held&patch)),core=int(np.sum(held&stamp)))
    assert not any(overlap.values()),overlap
    ordinary=np.isin(cls,[6,12])&(rough==0)&~held
    available=ordinary|patch|stamp
    components,_=nd.label((cls<=1)&(lake==0))
    wet_id=int(components[2200-BOX[0],1100-BOX[1]])
    assert wet_id>0
    sea=components==wet_id
    beach=sea&~held&nd.binary_dilation(ordinary)
    clearance=nd.distance_transform_edt(ordinary,sampling=step)
    price=1.+2.5*np.exp(-clearance/8.)
    native_path=course(available,beach,patch,price,*step)
    path=np.column_stack(np.unravel_index(native_path,cls.shape))
    collector=np.zeros_like(patch);collector[tuple(path[:-1].T)]=True
    from_patch=nd.distance_transform_edt(~patch,sampling=step)
    from_stamp=nd.distance_transform_edt(~stamp,sampling=step)
    from_route=nd.distance_transform_edt(~collector,sampling=step)
    land=(ordinary&((from_patch<=7.)|(from_stamp<=7.)|(from_route<=5.)))|patch|stamp
    contacts=beach&nd.binary_dilation(land)
    connected,_=nd.label(land|contacts)
    identity=int(connected[tuple(path[-1])])
    assert identity>0 and np.all(connected[patch|stamp]==identity)
    land&=connected==identity;contacts&=connected==identity
    assert not (land&held).any()
    # A cropped sea component can omit a closer real coast. The regional bed uses
    # the connected whole-sheet ocean, independently of the construction corridor.
    from world_model.evidence.hm33.survey import global_coast
    with np.load(part) as data:
        whole_water=(data["cls"]<=1)&(data["lake_id"]==0)
    labels,_=nd.label(whole_water)
    ocean=labels==np.argmax(np.bincount(labels.ravel())[1:])+1
    assert np.all(ocean[tuple((path+BOX[:2]).T)][-1:])
    coast_points=global_coast(ocean)
    del whole_water,labels,ocean
    tree=cKDTree(sphere(tr,*coast_points.T))
    coast=km(tree.query(sphere(tr,*np.broadcast_arrays(rows,cols)))[0])
    base=plains_height_m(coast)*np.minimum(coast/90.,1.)
    interior=nd.distance_transform_edt(stamp,sampling=step)
    core=np.unravel_index(np.argmax(interior),interior.shape)
    core_native=np.array(core)+BOX[:2]
    core_source=tuple(core_native-original['bbox'][:2])
    old_peak=float(original['source_summit_m'][core_source])
    old_base=float(original['base'][core_source])
    lift=float(base[core])-old_base
    assert np.isfinite([old_peak,old_base,base[core],lift]).all()
    assert old_peak-old_base>250.
    geom=load_json(root/(RF+'ranges_20260918_v3/lp_ranges.json'))
    thresholds=load_json(root/(RF+'lone_tier_thresholds_v1.json'))
    normalized=int(stamp.sum())/float(geom['characteristic_stamp_px'])
    tier=next((t for t,q in [('extreme','q95'),('large','q85'),('moderate','q60')] if normalized>=thresholds[q]),'normal')
    cap=load_json(root/(RF+'authored_lone_classes_v1.json'))['tiers_cap_m'][tier]
    points=(np.argwhere(stamp)-np.array(core))*step
    values,vectors=np.linalg.eigh(np.cov(points.T));major=vectors[:,1]
    axes=2.16*np.sqrt(values[::-1])
    if .39*np.sqrt(np.prod(axes))>interior[core]:
        axes*=interior[core]/(.39*np.sqrt(np.prod(axes)))
    seat=dict(id=106,native_core_yx=core_native.tolist(),source_summit_m=old_peak,
        effective_core_target_m=old_peak+lift,effective_tier_cap_m=cap+max(0.,lift),
        axes_km=axes.tolist(),bearing_rad=float(np.arctan2(major[1],major[0])),
        constructed_regional_base_m=float(base[core]),bed_lift_m=lift,tier=tier)
    coords=np.argwhere(land|contacts);lo=np.maximum(0,coords.min(axis=0)-3);hi=np.minimum(cls.shape,coords.max(axis=0)+4)
    cut=np.s_[lo[0]:hi[0],lo[1]:hi[1]];bbox=np.r_[lo+BOX[:2],hi+BOX[:2]]
    ny=int(np.ceil(RADIUS_KM*1000*abs(np.radians(south))/50))|1
    span=RADIUS_KM*1000*abs(np.radians(east))*np.max(np.cos(np.radians(tr.latlon(coords[:,0]+BOX[0]+.5,0)[0])))
    nx=int(np.ceil(span/50))|1
    route_km=float(np.linalg.norm(np.diff(path,axis=0)*step,axis=1).sum())
    tag=hashlib.sha256(str([file_identity(source),file_identity(Path(__file__)),seat]).encode()).hexdigest()[:12]
    name=f'restart/lone-mountain/16-25-{tag}/geography.npz'
    with tempfile.TemporaryDirectory(dir=args.work) as temp:
        file=Path(temp)/'geography.npz'
        np.savez_compressed(file,bbox=bbox,dry=land[cut],marine=contacts[cut],signed=patch[cut],source_stamp=stamp[cut],
            distance_to_core_ink=(interior-from_stamp)[cut].astype('float32'),regional=base[cut].astype('float32'),
            ordinary=base[cut].astype('float32'),coast=coast[cut].astype('float32'),
            hill_weight=np.exp(-(from_patch[cut]/5.8)**2).astype('float32'),rough_weight=np.zeros(land[cut].shape,'float32'),
            native_course=path+BOX[:2],step=step,subdivision=[ny,nx],transform=[latitude,longitude,south,east])
        ident=file_identity(file)
        receipt=publish(store,'lone-mountain-16-25-geography-'+tag,{name:(file,ident)},dict(seat=seat),policy,Path(temp))
    write(args.out/'PLAN.json',dict(status='PASS',registry=declared.record()['registry_sha256'],plan_key=tag,
        geography=name,geography_identity=ident,release=receipt,bbox=bbox.tolist(),dry_native=int(land.sum()),
        signed_native=int(patch.sum()),stamp_native=int(stamp.sum()),marine_native=int(contacts.sum()),
        seat=seat,subdivision=[ny,nx],route_geodesic_polyline_km=route_km,exact_guard_rows=guards,
        explicit_unchanged_nearby_stamp=110,source=file_identity(source)))

if __name__=='__main__':dispatch(main)
