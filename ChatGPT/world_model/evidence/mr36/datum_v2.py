"""Rebuild the registered plain-ring datum at the southern lake with its actual marine and mountain geography."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from cearoi_metric_v1 import RADIUS_KM,plains_height_m
from cearoi_native_geom_v1 import NativeTransform
import l3_heights_v12_v1 as calibration
from world_model.evidence.wa33.common import dispatch,write
from world_model.evidence.ro28.region import RANGES,ROUGH,source_summits,sphere,km
from world_model.lp_district_window import RF,INPUTS,grid_window
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.lake_plain_ring import measure_stage
from world_model.evidence.mr36.survey import HERE,EDGES

def marine_distance(tr,part,wide,yy,xx,port,extra):
    a,b,c,d=wide;box=[a-extra,b-extra,c+extra,d+extra]
    cls=grid_window(part,'cls',box);ids=grid_window(part,'lake_id',box)
    water,_=ndimage.label(np.isin(cls,[0,1])&(ids==0))
    identity=water[tuple(port-np.array(box[:2]))];assert identity>0
    ocean=water==identity;dry=(cls>=4)&(ids==0);edges=[]
    for u,v in [(-1,0),(1,0),(0,-1),(0,1)]:
        y,x=np.where(ocean[1:-1,1:-1]&dry[1+u:cls.shape[0]-1+u,1+v:cls.shape[1]-1+v])
        edges.append(np.column_stack([box[0]+1+y+u*.5,box[1]+1+x+v*.5]))
    faces=np.vstack(edges);tree=cKDTree(sphere(tr,*faces.T))
    return km(tree.query(sphere(tr,yy,xx))[0]),faces

def main(args):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=data)
    part=data/INPUTS['partition'][0]
    checked_sha(part,INPUTS['partition'][1])
    checked_sha(data/TRANSFORM,TRANSFORM_SHA)
    tr=NativeTransform.from_json(data/TRANSFORM)
    checked_sha(data/RANGES,'b0f9699de29fa4acbe51992a20bccb1acf743b8f7fb07ea2271bac5846a670eb')
    checked_sha(data/ROUGH,'e056cb2f39581ef7ebf73806836558e829b36164dddd58f8bb2baaa47196cffb')
    checked_sha(data/(RF+'authored_lone_classes_v1.json'),'81aaa28eed237c44dbbf6b961d5eb0f7573a9a7104d37ca77c01e804731e50d7')
    checked_sha(data/(RF+'lone_tier_thresholds_v1.json'),'c9a90b73fd0702b1b36681df0ee4615ca1ba53106c44d0ce75b43715a4fd4e01')
    checked_sha(data/(RF+'ranges_20260918_v3/lp_ranges.json'),'34ed60e44641c060e727b2e0df86dc0b1f9748df0ec6feb153860f892440c79f')

    src=HERE/'survey_r1/out/FEEDERS.npz'
    info=load_json(src.parent/'GEOGRAPHY.json')
    with np.load(src) as f:
        box=f['bbox'];routes=[f['route'+str(i)] for i in (0,1)]
        heads=[f['source'+str(i)] for i in (0,1)]
        assert not any(f['geology'][tuple((p-box[:2]).T)].any() for p in routes)
    from world_model.evidence.wa33.common import POLICY
    store=Path(load_json(POLICY)['destination']);shore='drainage/southern-lake-drawn-river/ink-10-v2/'
    mf=load_json(store/'releases/southern-great-lake-marked-outlet-terrain-v2.json')
    assert file_identity(store/(shore+'shore-ring.npz'))==mf['files'][shore+'shore-ring.npz']
    record=load_json(store/(shore+'ring-datum.json'))
    port=np.array(record['source_ports']['sea_witness_yx']);head=info['lake_stage_m']
    a,b,c,d=box;pad=200;wide=[a-pad,b-pad,c+pad,d+pad];declared.require_inside('lp',wide,root=data)
    roi=np.s_[pad:-pad,pad:-pad]
    yy,xx=np.indices((wide[2]-wide[0],wide[3]-wide[1]),np.int32)
    yy+=wide[0]
    xx+=wide[1]
    cls=grid_window(part,'cls',wide)
    lid=grid_window(part,'lake_id',wide)
    rid=grid_window(data/RANGES,'range_id',wide)
    rough=grid_window(data/ROUGH,'region_id',wide)
    coast,faces=marine_distance(tr,part,wide,yy,xx,port,420)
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
    # The current painted class map is tested at the ring and at the selected route before use.
    relief=np.maximum(0,np.where(np.isfinite(lead),lead-reg,0))
    support=((cls==5)|(cls==6))&np.isfinite(lead)
    sig=60./np.asarray(spacing)
    wt=ndimage.gaussian_filter(support.astype(float),sig,truncate=4.)
    env=np.divide(ndimage.gaussian_filter(np.where(support,relief,0.),sig,truncate=4.),wt,
                  out=np.zeros_like(reg),where=wt>1.e-10)
    membership=np.clip(ndimage.distance_transform_edt(rough==6,sampling=spacing)/30.,0.,1.)
    # Center the regional ridge relief at the registered mean. Fine terrain retains a 0.45 envelope.
    hill=.25*env*membership*(1.-np.clip(.15*(lat-55)/29.9,0,.15))

    # R123/124 raise mountain-surrounded source terrain around the lake where the measured envelope requires it.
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

    # Construct directly from the complete native range footprint. R18 gives the
    # physical transverse crest form and elevation envelope at the eastern source.
    z=ground[roi].copy();rm=rid[roi];rc=cls[roi];ridge_summary={}
    raw_ranges=load_json(data/(RF+'ranges_20260918_v3/lp_ranges.json'))
    stamp=float(raw_ranges['characteristic_stamp_width_px'])
    assert 0.<stamp<100. and stamp**2<1.05*raw_ranges['characteristic_stamp_px']
    active_ids=np.unique(np.concatenate([rm[tuple((p-box[:2]).T)][rc[tuple((p-box[:2]).T)]==4] for p in routes]))
    with np.load(part) as raw:
        all_cls=raw['cls']
    with np.load(data/RANGES) as raw:
        range_ids=raw['range_id']
        for ident in active_ids[active_ids>0]:
            gy,gx=np.where((range_ids==ident)&(all_cls==4))
            if not len(gy):continue
            rpad=int(np.ceil(3*stamp))+8
            cut=np.array([max(0,gy.min()-rpad),max(0,gx.min()-rpad),min(7572,gy.max()+rpad+1),min(8192,gx.max()+rpad+1)])
            full=all_cls[cut[0]:cut[2],cut[1]:cut[3]];rr=range_ids[cut[0]:cut[2],cut[1]:cut[3]]
            ink=(rr==ident)&(full==4)
            depth=ndimage.distance_transform_edt(ink)
            density=ndimage.gaussian_filter((full==4).astype(np.float32),stamp/2)
            mx=depth.max();dens=max(1.e-6,np.percentile(density[ink],95));icoords=np.where((rm==ident)&(rc==4))
            if not len(icoords[0]):continue
            ff=(icoords[0]+a-cut[0],icoords[1]+b-cut[1])
            shape=.30+.70*(depth[ff]/mx)**.55
            zr=z[icoords]
            z[icoords]=np.maximum(zr,zr+(cap[int(ident)]-zr)*shape*np.clip(.80+.20*density[ff]/dens,.8,1.))
            ridge_summary[str(ident)]=dict(summit_envelope_m=float(cap[int(ident)]),native_footprint=int(ink.sum()),characteristic_width_px=stamp,maximum_distance_to_ink_edge_px=mx)
    # Match the retained receiving region throughout its overlap. The outside band
    # blends toward the same coastal relation while the new mountain spine keeps its own height.
    with np.load(store/(shore+'shore-ring.npz')) as f:
        oldbox=f['bbox'];old=f['regional']
    r0,c0=np.maximum(box[:2],oldbox[:2]);r1,c1=np.minimum(box[2:],oldbox[2:])
    ol=np.s_[r0-oldbox[0]:r1-oldbox[0],c0-oldbox[1]:c1-oldbox[1]];nl=np.s_[r0-a:r1-a,c0-b:c1-b]
    common=(rc[nl]!=4)
    delta=old[ol]-z[nl];z[nl]=np.where(common,old[ol],z[nl])
    # The native range prescribes rock and crest control. Construct an erosional
    # foot around its edge, where interpolating a binary stamp otherwise makes
    # square cliffs more than a kilometre high. Keep the original source controls
    # and every old receiving-plain sample exactly.
    phead=np.array(heads)
    former=ndimage.map_coordinates(z,(phead-box[:2]).T,order=1)
    anchored=np.zeros(z.shape,bool);anchored[nl]=common
    for h in phead:
        q=np.floor(h-box[:2]).astype(int);anchored[q[0]:q[0]+2,q[1]:q[1]+2]=True
    distance_to_anchor=ndimage.distance_transform_edt(~anchored,sampling=spacing)
    permit=np.clip(distance_to_anchor/12.,0.,1.)
    permit=permit**2*(3.-2.*permit)
    baseline=ground[roi]
    relief=np.maximum(0.,z-baseline)
    rock=(rc==4)&(rm>0)
    dist,nearest=ndimage.distance_transform_edt(~rock,sampling=spacing,return_indices=True)
    amplitude=ndimage.gaussian_filter(relief[tuple(nearest)],2.2)
    foot=baseline+amplitude*np.exp(-(dist/11.0)**1.72)
    lifted=np.where((~rock)&(lid[roi]==0),np.maximum(0.,foot-z)*permit,0.)
    z+=lifted
    # Filter only the broad sheet-to-range transition. This removes right angles
    # in the low-resolution material outline before adding metre-scale relief.
    # Interior rock, both signed heads, and the entire prior receiving ring are fixed.
    inside=ndimage.distance_transform_edt(rock,sampling=spacing)
    edge_weight=np.exp(-((inside+dist)/12.)**2)*permit
    upgraded=.55*ndimage.gaussian_filter(z,1.5)+.45*ndimage.gaussian_filter(z,3.1)
    z+=edge_weight*(upgraded-z)
    heights=ndimage.map_coordinates(z,(phead-box[:2]).T,order=1)
    np.testing.assert_allclose(heights,former,rtol=0.,atol=1.e-10)
    np.testing.assert_equal(z[nl][common],old[ol][common])
    y,x=3632-a,4266-b
    slope_context=dict(case_native_yx=[3632,4266],source_classes=rc[y-3:y+4,x-3:x+4].tolist(),
       native_ground_after_m=np.round(z[y-3:y+4,x-3:x+4],2).tolist(),native_ridge_foot_lift_m=np.percentile(lifted,[0,90,99,100]).tolist())
    checks=[]
    for i,rawhead in enumerate(heads):
        p=routes[i];data_z=z[tuple((p-box[:2]).T)]
        assert heights[i]>head+60. and np.isfinite(data_z).all()
        checks.append(dict(edge=EDGES[i],source_native_yx=rawhead.tolist(),source_bare_ground_m=float(heights[i]),
          source_native_class=int(rc[tuple(np.floor(rawhead-box[:2]+.5).astype(int))]),range_id=int(rm[tuple(np.floor(rawhead-box[:2]+.5).astype(int))]),
          receiving_stage_m=head,ground_m_p0_p25_p50_p75_max=np.percentile(data_z,[0,25,50,75,100]).tolist()))
    out=args.out/'BASINS.npz';np.savez_compressed(out,bbox=box,ground=z,source_bare_ground=heights,receiving_stage=head,region_id=rough[roi],range_id=rm)
    write(args.out/'HEIGHTS.json',dict(status='PASS',controls=checks,range_envelopes=ridge_summary,
           previous_shore_overlap_samples=int(common.sum()),reproduced_prior_plain_delta_p0_p50_max=np.percentile(delta[common],[0,50,100]).tolist(),
           model=file_identity(Path(calibration.__file__)),range_foot=slope_context,packet=file_identity(out),registry=declared.record()['registry_sha256']))

if __name__=='__main__':dispatch(main)
