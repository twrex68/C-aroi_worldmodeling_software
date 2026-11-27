"""Rebuild the northeastern lake district's independent regional ground from authored geography."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import traceback

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from cearoi_metric_v1 import RADIUS_KM, plains_height_m
from cearoi_native_geom_v1 import NativeTransform
import l3_heights_v12_v1 as calibration
from world_model.lp_district_window import RF, INPUTS, grid_window
from world_model.lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
ROOT=EV.parents[2]
REGBOX=(1720,6120,2632,7240)
RANGES=RF+'ranges_20260918_v3/lp_ranges.npz'
ROUGH=RF+'uplift_field_20260927_v2_lp/lp_uplift_field.npz'
MOUTHS=np.array([[1778,6895],[2336,7136]])
RING_SHA='c863699505f0aca038eddfc6137c2a61a2892376b1fade19095772eebc7f6d15'
COEFS='8ea567f3bb6d1696a82db07141c7d1cccde8bf27aa8f79cbe5746c55e4dce442'


def sphere(tr,y,x):
    p,l=np.radians(tr.latlon(y,x))
    return np.stack((np.cos(p)*np.cos(l),np.cos(p)*np.sin(l),np.sin(p)),axis=-1)


def km(chord):
    return 2*RADIUS_KM*np.arcsin(np.clip(chord/2,0,1))


def stable(*key):
    salt=hashlib.sha256(('|'.join(map(str,key))).encode()).digest()
    return 1+.03*(2*int.from_bytes(salt[:8],'little')/(2**64-1)-1)


def shore(tr,part,box,py,px,halo):
    a,b,c,d=box
    big=[max(0,a-halo),max(0,b-halo),min(7572,c+halo),min(8192,d+halo)]
    cls=grid_window(part,'cls',big)
    lake=grid_window(part,'lake_id',big)
    ocean=np.isin(cls,[0,1])&(lake==0)
    labels,_=ndimage.label(ocean)
    mid=labels[MOUTHS[:,0]-big[0],MOUTHS[:,1]-big[1]]
    assert np.all(mid>0)
    connected=np.isin(labels,np.unique(mid))
    dry=(cls>=4)&(lake==0)
    faces=[]
    for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)):
        y,x=np.where(connected[1:-1,1:-1]&dry[1+dy:cls.shape[0]-1+dy,1+dx:cls.shape[1]-1+dx])
        faces.append(np.stack([big[0]+1+y+dy*.5,big[1]+1+x+dx*.5],axis=1))
    faces=np.concatenate(faces)
    tree=cKDTree(sphere(tr,*faces.T))
    return km(tree.query(sphere(tr,py,px))[0]),faces


def source_summits(data,tr,wide,labels,area,rawcls,base,rid,spacing):
    ac=load_json(data/(RF+'authored_lone_classes_v1.json'))
    tiers=load_json(data/(RF+'lone_tier_thresholds_v1.json'))
    geom=load_json(data/(RF+'ranges_20260918_v3/lp_ranges.json'))
    cap={int(r['range_id']):calibration.envelope(r['width_in_stamps'])*stable('lp','env',r['range_id'])
         for r in geom['ranges']}
    far=ndimage.distance_transform_edt(~((rawcls==4)&(rid>0)),sampling=spacing)
    lead=np.full(rawcls.shape,np.nan)
    stamp=float(geom['characteristic_stamp_px'])
    for ident in np.unique(labels[rawcls==5]):
        if ident==0:
            continue
        ink=(labels==ident)&(rawcls==5)
        norm=area[ident]/stamp
        proposal=ac['lp'].get(str(ident),{})
        if proposal.get('type')=='range':
            summit=float(proposal['proposed_m'])*stable('lp','aenv',int(ident))
        else:
            tier=next((t for t,key in (('extreme','q95'),('large','q85'),('moderate','q60')) if norm>=tiers[key]),'normal')
            authored=proposal.get('tiers',[proposal.get('tier',tier)])
            caps=ac['tiers_cap_m']
            # This is regional summit support. A multi-peak ink group contributes its mean tier.
            ts=[]
            for tier in authored:
                lo={'normal':0,'moderate':tiers['q60'],'large':tiers['q85'],'extreme':tiers['q95']}[tier]
                hi={'normal':tiers['q60'],'moderate':tiers['q85'],'large':tiers['q95'],'extreme':1.6*tiers['q95']}[tier]
                target=caps[tier]*stable('lp','tier',int(ident),tier)
                rel=np.clip((norm/len(authored)-lo)/(hi-lo),0.,1.)
                ts.append(min(target,max(float(np.mean(base[ink]))+250,
                    target*(.88+.12*rel)*(1+.05*min(1.,float(np.mean(far[ink]))/900)))))
            summit=float(np.mean(ts))
        lead[ink]=summit
    for key,target in cap.items():
        lead[(rawcls==4)&(rid==key)]=target
    # A mapped hill summit contributes the R19 hill amplitude above its own independently generated local base.
    lead[rawcls==6]=base[rawcls==6]+100.
    return lead,cap


def build(out,halo=440):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    part=data/INPUTS['partition'][0]
    checked_sha(part,INPUTS['partition'][1])
    checked_sha(data/TRANSFORM,TRANSFORM_SHA)
    tr=NativeTransform.from_json(data/TRANSFORM)
    checked_sha(data/RANGES,'b0f9699de29fa4acbe51992a20bccb1acf743b8f7fb07ea2271bac5846a670eb')
    checked_sha(data/ROUGH,'e056cb2f39581ef7ebf73806836558e829b36164dddd58f8bb2baaa47196cffb')
    checked_sha(data/(RF+'authored_lone_classes_v1.json'),'81aaa28eed237c44dbbf6b961d5eb0f7573a9a7104d37ca77c01e804731e50d7')
    checked_sha(data/(RF+'lone_tier_thresholds_v1.json'),'c9a90b73fd0702b1b36681df0ee4615ca1ba53106c44d0ce75b43715a4fd4e01')
    checked_sha(data/(RF+'ranges_20260918_v3/lp_ranges.json'),'34ed60e44641c060e727b2e0df86dc0b1f9748df0ec6feb153860f892440c79f')
    checked_sha(EV/'lk28/ring_r1/out/RING.npz',RING_SHA)
    with np.load(EV/'lk28/ring_r1/out/RING.npz') as f:
        yx=f['native_yx']
        area=f['area_km2']
    a,b,c,d=REGBOX
    pad=210
    wide=[a-pad,b-pad,c+pad,d+pad]
    roi=np.s_[pad:-pad,pad:-pad]
    yy,xx=np.indices((wide[2]-wide[0],wide[3]-wide[1]),np.int32)
    yy+=wide[0]
    xx+=wide[1]
    cls=grid_window(part,'cls',wide)
    lid=grid_window(part,'lake_id',wide)
    rid=grid_window(data/RANGES,'range_id',wide)
    rough=grid_window(data/ROUGH,'region_id',wide)
    coast,faces=shore(tr,part,wide,yy,xx,halo)
    lat,_=tr.latlon(yy,xx)
    spacing=tr.mean_step_km(float(np.median(lat)))
    # The approved Derivation 11 is independently rerun on current native marine geography.
    # Only the narrow ordinary coast is tapered to zero, protecting the separate 50 m coastal constructor.
    reg=plains_height_m(coast)*np.clip(coast/90.,0.,1.)
    with np.load(data/RANGES) as z:
        raw=z['lone_mnt']|z['amb_mnt']
    labels,_=ndimage.label(raw,structure=np.ones((3,3)))
    area_by=np.bincount(labels.ravel())
    labelwin=labels[wide[0]:wide[2],wide[1]:wide[3]].copy()
    del labels,raw
    lead,cap=source_summits(data,tr,wide,labelwin,area_by,cls,reg,rid,spacing)
    range_ink=(cls==4)&(rid>0)
    if range_ink.any():
        dist,near=ndimage.distance_transform_edt(~range_ink,sampling=spacing,return_indices=True)
        mag=np.zeros(max(cap)+1)
        for k,v in cap.items():
            mag[k]=np.clip(calibration.APPROACH_FRAC*v,calibration.APPROACH_MIN,calibration.APPROACH_MAX)
        approach=mag[rid[tuple(near)]]-calibration.APPROACH_SLOPE*dist
        reg=np.maximum(reg,approach)
    # Lake 2's D13/D17 glacial and lake-margin lowland is kept in the ordinary continental base class.
    # No R23 elevated plateau was placed across its signed lake or shore plain.
    relief=np.maximum(0,np.where(np.isfinite(lead),lead-reg,0))
    support=((cls==5)|(cls==6))&np.isfinite(lead)
    sig=60./np.asarray(spacing)
    wt=ndimage.gaussian_filter(support.astype(float),sig,truncate=4.)
    env=np.divide(ndimage.gaussian_filter(np.where(support,relief,0.),sig,truncate=4.),wt,
                  out=np.zeros_like(reg),where=wt>1.e-10)
    membership=np.clip(ndimage.distance_transform_edt(rough==6,sampling=spacing)/30.,0.,1.)
    # Center the regional ridge relief at the registered mean. Fine terrain retains a 0.45 envelope.
    hill=.25*env*membership*(1.-np.clip(.15*(lat-55)/29.9,0,.15))
    # Independently formed high ground around the eight R124 interior cells. Bulk ring datum precedes water.
    interior=(ndimage.uniform_filter(np.isin(cls,[4,5]).astype(np.float32),33)>=.35)&(cls==12)&(lid==0)
    inside=np.argwhere(interior[roi])
    crown=np.isin(cls,[4,5])&np.isfinite(lead)
    cp=np.argwhere(crown)
    coarse=np.zeros(reg.shape)
    if len(cp) and len(inside):
        tree=cKDTree(sphere(tr,cp[:,0]+wide[0],cp[:,1]+wide[1]))
        target=sphere(tr,inside[:,0]+a,inside[:,1]+b)
        crown_heights=lead[crown]
        for start in range(0,len(inside),200):
            rows=tree.query_ball_point(target[start:start+200],2*np.sin(40./(2*RADIUS_KM)))
            for (v,w),r in zip(inside[start:start+200],rows):
                if r:
                    crest=np.percentile(crown_heights[r],90)
                    coarse[pad+v,pad+w]=np.interp(crest,[3000.,4500.],[1250.,3000.])
    ground=np.maximum(reg+hill,coarse)
    # These are regional land means, including an unconditioned mapped mountain/hill envelope.
    # Keep water, relief and their geometry separate from the native terrestrial mean.
    dry=(cls[roi]>=4)&(lid[roi]==0)
    ring=(yx[:,0]-a,yx[:,1]-b)
    z=ground[roi].copy()
    assert dry[ring].all()
    raw=z[ring].copy()
    h=float(np.average(raw,weights=area))
    stage=h-35.
    wet=lid[roi]==2
    edge=ndimage.binary_dilation(wet)&dry
    # Enforce dry banks beside this freshwater shore with the least upward adjustment.
    # Derive the minimum self-consistent head from terrain whose absolute datum already exists.
    # The 35 m offset is the sole geometric equation, with no prescribed inland lake stage.
    rim_distance=ndimage.distance_transform_edt(~wet,sampling=spacing)
    shelf=np.clip(1-rim_distance/16.,0.,1.)*dry
    stage_history=[stage]
    for _ in range(60):
        bank=np.maximum(0.,stage+2.-z)*shelf
        bank[edge]=np.maximum(0.,stage+2.-z[edge])
        adapted=z+bank
        updated=float(np.average(adapted[ring],weights=area)-35.)
        if abs(updated-stage)<1.e-9:
            break
        stage=updated
        stage_history.append(stage)
    else:
        raise RuntimeError('Shore adjustment did not close')
    assert np.min(adapted[edge])-updated>=1.99999
    selected=load_json(EV/'xp27/current_r1/out/BLOCK_BINDINGS.json')
    current=[r for r in selected['rows'] if r[2] in ('LP-E038','LP-E061')]
    district=np.zeros(dry.shape,np.uint8)
    for row in current:
        by,bx=row[:2]
        district[by*96-a:(by+1)*96-a,bx*96-b:(bx+1)*96-b]=13 if row[2]=='LP-E038' else 17
    assert len(current)==29 and np.all(district[ring]>0)
    paper=load_json(EV/'cg27/stages_r2/out/STAGES.json')
    checked_sha(EV/'cg27/stages_r2/out/STAGES.json',COEFS)
    channels=[dict(native_yx=v['native_yx'],stage_fraction=v['stage_fraction'],
                   stage_m=v['stage_fraction']*updated,receiver_yx=v['receiver_yx']) for v in paper['channels']]
    dryheight=np.where(dry,adapted,np.nan)
    np.savez_compressed(out/'REGIONAL_BASE.npz',native_bbox_yx=np.array(REGBOX,np.int32),district=district,
        regional_ground_m=dryheight.astype(np.float32),marine_distance_km=coast[roi].astype(np.float32),
        shore_adjustment_m=np.where(dry,bank,0).astype(np.float32),rough_rise_m=hill[roi].astype(np.float32),
        interior_target_m=coarse[roi].astype(np.float32),ring_yx=yx,ring_area_km2=area,ring_terrain_m=adapted[ring],
        ring_before_shore_m=raw,shore_witness_yx=np.argwhere(edge)+[a,b],coastal_faces_yx=faces.astype(np.float32))
    result=dict(status='PASS',scale='native regional finite-area terrain means; 50 m terrain and channel bed remain separate',
      native_bbox_yx=list(REGBOX),full_district_blocks=len(current),full_district_dry_cells=int((dry&(district>0)).sum()),
      neighbouring_dry_cells=int((dry&(district==0)).sum()),ring_cells=len(area),ring_area_km2=float(area.sum()),
      source_raw_ring_mean_m=h,source_raw_lake_stage_m=h-35.,regional_plain_mean_m=updated+35.,lake_stage_m=updated,
      min_shore_clearance_m=float(np.min(adapted[edge])-updated),shore_faces=int(edge.sum()),
      minimum_raw_shore_m=float(np.min(z[edge])),changed_ring_cells=int((bank[ring]>0).sum()),
      maximum_ring_correction_m=float(np.max(bank[ring])),iterations=len(stage_history),
      max_local_water_level_m=max(v['stage_m'] for v in channels),min_local_water_level_m=min(v['stage_m'] for v in channels),
      ring_coast_distance_km=[float(np.min(coast[roi][ring])),float(np.max(coast[roi][ring]))],
      ring_plain_terms=dict(marine_plain_m=float(np.average(plains_height_m(coast[roi][ring]),weights=area)),
        range_approach_and_coast_taper_m=float(np.average(reg[roi][ring]-plains_height_m(coast[roi][ring]),weights=area)),
        R102_rough_rise_m=float(np.average(hill[roi][ring],weights=area)),
        R123_floor_m=float(np.average(raw-reg[roi][ring]-hill[roi][ring],weights=area)),
        shore_adjustment_m=float(np.average(bank[ring],weights=area))),
      coast_face_source_count=len(faces),computed_lone_peak_components=int(np.unique(labelwin[cls==5]).size),
      engineering=['ordinary continental plain placement in both lowland districts',
                   '90 km taper on the Derivation 11 coastal intercept for ordinary regional ground',
                   'stable SHA-256 R23 scatter in the R20/R22 summit envelopes',
                   'R102 supplies mean rise on native ground with a 30 km fade at the feature edge',
                   '16 km shoreline influence with at least 2 m clearance at immediate native dry banks',
                   'fine class relief, individual river incision and precise shorelines remain subordinate terrain work'],
      ring_sha256=RING_SHA,stage_controls_sha256=COEFS,
      reference=file_identity(HERE/'reference_r2/out/REGIONAL_GRADE.json'),artifact=file_identity(out/'REGIONAL_BASE.npz'),
      channels=channels)
    (out/'REGIONAL_STAGE.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for k in ('root','work','out'):
        parser.add_argument('--'+k,type=Path,required=True)
    opts=parser.parse_args()
    opts.out.mkdir(exist_ok=True,parents=True)
    try:
        build(opts.out)
    except Exception:
        (opts.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
