"""Fit a smooth ground-constrained centerline and derive the submerged grade from the existing datum."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model import lake_divergence as lv
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_mega_rivers import REFERENCE
from world_model.lp_river_meanders import TRANSFORM
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent;EV=HERE.parent


def sstep(t):
    t=np.clip(t,0.,1.);return t*t*(3.-2.*t)


def texture(n,sigma,seed):
    rng=np.random.default_rng(seed)
    z=ndimage.gaussian_filter1d(rng.normal(size=n),sigma,mode='reflect')
    return z/max(z.std(),1.e-12)


def wet_route(points,scale):
    s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(points,axis=0)*scale,axis=1))]
    at=np.r_[np.arange(0,s[-1],45.),s[-1]]
    q=np.stack([np.interp(at,s,p) for p in points.T],axis=1)
    g=ndimage.gaussian_filter1d(q,9.,axis=0,mode='nearest')
    blend=sstep(np.minimum(at,s[-1]-at)/850.)
    return at,q+blend[:,None]*(g-q)


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    base=HERE/'survey_r1/out/CONTROL.npz';meta=load_json(base.parent/'GEOGRAPHY.json')
    assert file_identity(base)==meta['control'];tr=NativeTransform.from_json(root/TRANSFORM)
    with np.load(base) as q:
        box=q['bbox'];raw=q['station_yx'];measure=q['station_m'];stage=q['stage_m'];geo=q['cls']
        plain=q['regional_ground_m'];lake=q['visible_lake_support'];sea=q['visible_sea_support']
        legal=(geo==12)&~q['old_water']&~q['prior_land']&~q['rift']&(q['geology']==0)
        trans=q['transform']
    declared.require_inside('lp',box.tolist(),root=root);origin=box[:2]
    n=len(measure);px=np.array(meta['sample_step_yx_km'])*1000.
    marks=np.r_[np.arange(0,measure[-1],45.),measure[-1]]
    raw=np.stack([np.interp(marks,measure,vals) for vals in raw.T],axis=1)
    ruling_stage=np.interp(marks,measure,stage)
    g=ndimage.gaussian_filter1d(raw,84.,axis=0,mode='nearest')
    tangent=np.gradient(g*px,axis=0);tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    normal=np.stack([-tangent[:,1],tangent[:,0]],axis=1)
    meander=(1050*np.tanh(texture(len(marks),149.,12))+395*np.tanh(texture(len(marks),71.,34))
             +105*np.tanh(texture(len(marks),41.,64)))
    clearance=ndimage.distance_transform_edt(legal,sampling=px)
    space=ndimage.map_coordinates(clearance,(raw-origin).T,order=1)
    taper=sstep(np.minimum(marks,marks[-1]-marks)/2300.)*sstep((space-300.)/1800.)
    new=raw+taper[:,None]*(g-raw+normal*meander[:,None]/px)
    assert np.array_equal(new[[0,-1]],raw[[0,-1]])
    ci=np.floor(new[1:-1]-origin+.5).astype(int)
    assert legal[tuple(ci.T)].all()
    graph=load_json(HERE.parents[3]/REFERENCE['path']);full=lv.raster_route(lv.branches(graph,graph['divergent_lakes'][0]['water_body'])[0])
    shore=meta['shore']['contacts'];li=shore['lake_approach_wet_steps']
    oi=len(full)-shore['sea_approach_wet_steps']-1
    full=full.copy();full[li]=shore['lake_shore_yx'];full[oi]=shore['sea_shore_yx']
    left_s,left=wet_route(np.vstack((full[:li+1],new[0])),px)
    right_s,right=wet_route(np.vstack((new[-1],full[oi:])),px)
    assert lake[tuple(np.floor(left[1:-1]-origin+.5).astype(int).T)].all()
    assert sea[tuple(np.floor(right[1:-1]-origin+.5).astype(int).T)].all()
    yx=np.vstack((left[:-1],new,right[1:]))
    s=np.r_[left_s[:-1]-left_s[-1],marks,marks[-1]+right_s[1:]]
    surfaces=np.r_[np.full(len(left)-1,stage[0]),ruling_stage,np.zeros(len(right)-1)]
    good=np.isfinite(plain)
    idx=ndimage.distance_transform_edt(~good,return_distances=False,return_indices=True)
    regional=ndimage.map_coordinates(plain[tuple(idx)],(new-origin).T,order=1,mode='nearest')
    controls=load_json(EV/'wa33/build_r2/out/BUILD.json')
    floor=controls['signed_native_depth_floor_m']
    # Existing 30 m channel-floor rule uses the regional ground datum. Keep the
    # distinct lake-to-sea water grade and a positive submerged bed fall.
    minimum_depth=floor+2.8*sstep(marks/measure[-1])
    raw_floor=np.minimum(ruling_stage-minimum_depth,regional-30.)
    cap=ndimage.minimum_filter1d(raw_floor,size=31,mode='nearest')
    fall=.19*(stage[0]-ruling_stage)
    floor_m=np.minimum.accumulate(cap+fall)-fall
    bed=np.r_[np.full(len(left)-1,floor_m[0]),floor_m,floor_m[-1]-.00016*right_s[1:]]
    # Fair the paired wet and dry approaches together while fixing both authored
    # shore faces and both original water witnesses. The two geography masks
    # still govern which side receives lake or sea stage.
    original=yx.copy()
    fair=ndimage.gaussian_filter1d(yx,58.,axis=0,mode='nearest')
    anchors=np.array([0,len(left)-1,len(left)+len(new)-2,len(yx)-1])
    D=s[:,None]-s[anchors][None,:]
    G=np.exp(-.5*np.square(D/3800.))
    fair+=G@np.linalg.solve(G[anchors],original[anchors]-fair[anchors])
    blend=np.maximum(np.exp(-.5*(s/9000.)**2),np.exp(-.5*((s-measure[-1])/9000.)**2))
    yx+=blend[:,None]*(fair-yx);yx[anchors]=original[anchors]
    new=yx[anchors[1]:anchors[2]+1]
    width=np.clip(810.+165.*np.tanh(texture(len(s),260.,103))+76.*np.tanh(texture(len(s),112.,343))
                    +30*np.tanh(texture(len(s),55.,196))+160*sstep(s/measure[-1]),485.,1360.)
    # Store signed terrain controls separately from synthetic widths, which may vary.
    packet=args.out/'FITTED.npz'
    np.savez_compressed(packet,yx=yx,guide_yx=raw,measure=s,water=surfaces,thalweg=bed,half_width_m=width,scale=px,
                        shore_idx=[len(left)-1,len(left)+len(new)-2],regional_ground_m=regional,interior_yx=new)
    evidence=dict(status='PASS',packed=file_identity(packet),course_length_km=float(measure[-1]/1000),center_offset_m=np.percentile(np.linalg.norm((new-raw)*px,axis=1),[0,50,95,100]).tolist(),
          width_m_at_percentiles=np.percentile(2*width,[0,50,95,100]).tolist(),minimum_source_depth_m=float(floor),lake_bed_m=float(floor_m[0]),
          marine_bed_m=float(floor_m[-1]),native_regional_minus_water_m=np.percentile(regional-ruling_stage,[0,10,50,90,100]).tolist(),
          source_lake_witness=full[0].tolist(),source_marine_witness=full[-1].tolist(),
          distances_into_receiving_water_m=[float(left_s[-1]),float(right_s[-1])],source_stages=meta['stage_m'],
          registry=declared.record()['registry_sha256'])
    write(args.out/'FIT.json',evidence)


if __name__=='__main__':dispatch(main)
