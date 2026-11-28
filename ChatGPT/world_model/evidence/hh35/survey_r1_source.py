"""Bind signed 19/63 hill country and trace genuine ordinary adjoining terrain to its marine edge."""
import csv
import os
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from cearoi_metric_v1 import plains_height_m
from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.hd35.survey import course,leaves
from world_model.evidence.hm33.survey import global_coast
from world_model.evidence.ro28.region import RANGES,ROUGH,km,sphere
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_district_window import INPUTS,rift_window
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_mega_rivers import REFERENCE,native_window
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import LPGeologyMap,checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
BOX=[1150,5660,2810,7680]


def put(mask,box):
    y,x,b,c=box
    a,h=BOX[:2]
    y,x=max(y,a)-a,max(x,h)-h
    b,c=min(b,BOX[2])-a,min(c,BOX[3])-h
    if b>y and c>x:mask[y:b,x:c]=True


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    whole=[0,0,7572,8192]
    declared.require_inside('lp',whole,root=root)
    store=Path(load_json(POLICY)['destination'])
    build=load_json(store/'restart/whole-LP/catalog-9db11b41cf5f/BUILD.json')
    sl=np.s_[BOX[0]:BOX[2],BOX[1]:BOX[3]]
    origin=np.array(BOX[:2])
    tr=NativeTransform.from_json(root/TRANSFORM)
    checked_sha(root/TRANSFORM,TRANSFORM_SHA)
    part=root/INPUTS['partition'][0];checked_sha(part,INPUTS['partition'][1])
    with np.load(part) as f:
        cls=f['cls'];lake=f['lake_id']
    lab,_=ndimage.label((cls<=1)&(lake==0))
    ocean=lab==1+np.bincount(lab.ravel())[1:].argmax()
    coast=global_coast(ocean)
    water=ocean[sl].copy()
    valid=(cls[sl]==12)&(lake[sl]==0)
    del cls,lake,lab,ocean
    with np.load(root/RANGES) as f:valid&=f['range_id'][sl]==0
    with np.load(root/ROUGH) as f:valid&=f['region_id'][sl]==0
    yy,xx=np.ogrid[BOX[0]:BOX[2],BOX[1]:BOX[3]]
    bits=LPGeologyMap.load().sample(yy,xx)
    valid &= bits==0
    floorpath=root/INPUTS['rift_floor'][0];checked_sha(floorpath,INPUTS['rift_floor'][1])
    inside=rift_window(floorpath,BOX)
    valid &= ~inside
    level,_=AcceptedPlains().window(BOX)
    valid &= ~level['accepted_level_plain'].astype(bool)
    patch=np.zeros(valid.shape,bool)
    packet=EV/'hm33/survey_r1/out/19-63.npz'
    s=next(v for v in load_json(EV/'hm33/survey_r1/out/SITES.json')['rows'] if v['block']=='19/63')
    assert s['sources']==file_identity(packet)
    with np.load(packet) as f:
        p=f['patch'];pp=np.argwhere(p)+f['bbox'][:2]-origin
        patch[tuple(pp.T)]=True
        assert not np.any((f['previous']|f['protected_basin'])[p])
    assert patch.sum()==1235 and not (patch&inside).any()
    # Only the explicit patch can supersede the broad map screen.
    valid|=patch
    protected=np.zeros(valid.shape,bool); groups={}
    for row in load_json(EV.parent/'obligations/REGISTRY.json')['obligations']:
        if row['status']!='CURRENT' or not row['obligation_id'].startswith(('OBL-R127-1-P','OBL-R127-1-L','OBL-R128-1-L')):continue
        for loc in leaves(row['locator']):
            if loc['type']=='bbox':put(protected,loc['yxyx'])
            if loc['type']=='npz_label':groups.setdefault((loc['path'],loc['key']),set()).update(loc['values'])
    for (name,key),values in groups.items():
        with np.load(root/name) as f:protected |= np.isin(f[key][sl],list(values))
    river=native_window(HERE.parents[3],REFERENCE,BOX)[0]['mega_river_guide'].astype(bool)
    protected |= ndimage.binary_dilation(river,iterations=6)
    assert not (protected&patch).any()
    occupied=np.zeros(valid.shape,bool)
    previous=[]
    with (store/build['land_coverage_table']).open(encoding='utf8',newline='') as sfile:
        for row in csv.DictReader(sfile):
            if int(row['distinct_50m_dry_samples'])==0:continue
            by,bx=map(int,row['block'].split('/'))
            put(occupied,[by*96,bx*96,(by+1)*96,(bx+1)*96]);previous.append(row['block'])
    for group in ('cj30/survey_r2','nj30/survey_r1','la33/survey_r1','ln33/survey_r1'):
        rows=load_json(EV/group/'out/CONTACTS.json')['contacts']
        for row in rows:put(occupied,row.get('owner_box',row.get('owner')))
    # The independent eastern charts include fractional native footprints.
    # Their entire source blocks are reserved in this route search.
    east=load_json(EV/'le34/verify_r4/out/VERIFIED.json')
    for b in east['dry_samples_by_block']:
        by,bx=map(int,b.split('/'));put(occupied,[by*96,bx*96,(by+1)*96,(bx+1)*96])
    for key in east['held']:
        by,bx=map(int,key.split('_')[0][1:].split('/')) if '/' in key else map(int,key[1:].split('_')[:2])
        put(occupied,[by*96,bx*96,(by+1)*96,(bx+1)*96])
    assert not (occupied&patch).any()
    valid &= ~(occupied|protected)
    with np.load(EV/'hd35/survey_r1/out/GEOGRAPHY.npz') as f:
        hd35box=f['bbox'];assert hd35box[0]>BOX[2]
    step=tr.mean_step_km(float(tr.latlon(1840,6080)[0]))
    clearance=ndimage.distance_transform_edt(valid,sampling=step)
    price=1.+2.5*np.exp(-clearance/8.)
    route=course(valid,water,patch,price,*step)
    y,x=np.unravel_index(route,valid.shape)
    path=np.zeros_like(valid); path[y[:-1],x[:-1]]=True
    dist=ndimage.distance_transform_edt(~path,sampling=step)
    from_patch=ndimage.distance_transform_edt(~patch,sampling=step)
    dry=valid&((dist<=4.0)|(from_patch<=3.8))
    ocean_contacts=water&ndimage.binary_dilation(dry)
    label,_=ndimage.label(dry|ocean_contacts)
    main_id=label[y[-1],x[-1]]
    assert main_id and np.all(label[patch]==main_id)
    dry &= label==main_id;ocean_contacts &= label==main_id
    assert not (dry&(occupied|inside|protected)).any()
    domain=dry|ocean_contacts
    lo=np.argwhere(domain).min(axis=0)-5;hi=np.argwhere(domain).max(axis=0)+6
    sub=np.s_[lo[0]:hi[0],lo[1]:hi[1]]
    box=np.r_[lo+origin,hi+origin]
    declared.require_inside('lp',box.tolist(),root=root)
    # Use distance to the connected external ocean for the regional plain elevation.
    rr,cc=np.indices(domain[sub].shape)
    geo=sphere(tr,rr+box[0],cc+box[1])
    coast_km=km(cKDTree(sphere(tr,*coast.T)).query(geo)[0])
    background=plains_height_m(coast_km)*np.minimum(1.,coast_km/90.)
    shoulder_distance=ndimage.distance_transform_edt(~patch,sampling=step)
    hill_share=np.exp(-(shoulder_distance/4.8)**2).astype('float32')
    out=args.out/'GEOGRAPHY.npz'
    np.savez_compressed(out,bbox=box,dry=dry[sub],marine=ocean_contacts[sub],signed=patch[sub],rift=inside[sub],
        hill_share=hill_share[sub],background=background,coast_km=coast_km,step_km=step,course=np.column_stack((y,x))+origin)
    write(args.out/'SURVEY.json',dict(status='PASS',packet=file_identity(out),signed_control=file_identity(packet),
        checked_prior_catalog=file_identity(store/'restart/whole-LP/catalog-9db11b41cf5f/BUILD.json'),bbox=box.tolist(),signed=int(patch.sum()),
        adjoining_dry=int((dry&~patch).sum()),sea=int(ocean_contacts.sum()),native_course=len(y),outlet=(np.array([y[-1],x[-1]])+origin).tolist(),
        overlaps=dict(prior_counted_blocks=0,existing_eastern_footprints=0,authored_megariver_six_cell_buffer=0,
            protected_catchments=0,inside_detailed_rift_floor=0),registry=declared.record()['registry_sha256'],
        background_signed_range_m=[float(background[patch[sub]].min()),float(background[patch[sub]].max())]))
if __name__=='__main__':dispatch(main)
