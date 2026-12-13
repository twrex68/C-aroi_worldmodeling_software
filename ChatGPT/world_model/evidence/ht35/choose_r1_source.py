"""Select a recent fjord water surface and measure its bank before fitting new terrain."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    face=HERE/'bank_r1/out/FACES.npz';summ=load_json(face.with_name('BANK.json'));assert file_identity(face)==summ['payload']
    with np.load(face) as f:
        coords=f['coords'];prior=f['prior'];owned=f['ordinary_open'];box=f['bbox'];h,w=map(int,f['subdivision']);lat,lon,dy,dx=map(float,[f['lat'],f['lon'],f['dy'],f['dx']])
    native=HERE/'geo_r3/out/CONTACT.npz'
    with np.load(native) as f:raw={k:f[k] for k in f}
    step=raw['step_km'];declared.require_inside('lp',box.tolist(),root=root)
    source=store/'drainage/fjords/s13/carve-profiles-v1.npz'
    with np.load(source) as f:feat={k:f[k] for k in ('feature_id','feature_offsets','parent_index','root_index','native_yx','width_m','stage_m','floor_m','status','source_role')}
    ids=np.repeat(np.arange(len(feat['feature_id'])),np.diff(feat['feature_offsets']))
    tree=cKDTree(feat['native_yx']*step)
    options=[];edge=nd.binary_dilation(owned)&raw['existing_fine_contact']
    for y,x in np.argwhere(edge)+box[:2]:
        k=np.flatnonzero((coords==[y,x]).all(axis=1)).item();z=prior[k,0];s=prior[k,1]
        wet=np.isfinite(s);assert np.array_equal(np.isfinite(z),wet)
        if not wet.any():continue
        stages=np.unique(s[wet])
        # Shore measurement only uses explicitly mapped finite water, with a previously empty side toward the incoming hills.
        perimeter=wet&~nd.binary_erosion(wet)
        r,c=np.where(perimeter);ground=np.column_stack((y+(r+.5)/h-.5,x+(c+.5)/w-.5))
        dist,j=tree.query(ground*step);ids_seen=ids[j]
        faces=[]
        for a,b in [(-1,0),(1,0),(0,-1),(0,1)]:
            if not owned[y-box[0]+a,x-box[1]+b]:continue
            dist_to_face=(r+.5 if a<0 else h-r-.5)*step[0]/h if a else (c+.5 if b<0 else w-c-.5)*step[1]/w
            # Select true source-margin water with moderate landing distance and shallow submerged bank.
            depths=s[r,c]-z[r,c];score=dist_to_face+.039*depths+.04*dist
            t=int(np.argmin(score));fi=int(ids_seen[t]);root_idx=int(feat['root_index'][fi])
            top=feat['feature_offsets'][fi];last=feat['feature_offsets'][fi+1]
            faces.append(dict(direction=[a,b],recipient=ground[t].tolist(),fine_rc=[int(r[t]),int(c[t])],score=float(score[t]),depth_m=float(depths[t]),
                stage=float(s[r[t],c[t]]),shore_distance_m=float(dist_to_face[t]*1000),within_native_wet_pixels=int(wet.sum()),perimeter_depth_min=float(depths.min()),
                name=str(feat['feature_id'][fi]),root=str(feat['feature_id'][root_idx]),feature=str(feat['source_role'][fi]),
                profile_stage_range_m=[float(min(feat['stage_m'][top:last])),float(max(feat['stage_m'][top:last]))],
                floor_range_m=[float(min(feat['floor_m'][top:last])),float(max(feat['floor_m'][top:last]))],profile_distance_m=float(dist[t]*1000)))
        options.append(dict(native=[int(y),int(x)],genuine_wet_stages=stages.tolist(),land_faces=faces))
    ranked=sorted((v['score'],r['native'],v) for r in options for v in r['land_faces'] if v['stage']==0 and v['within_native_wet_pixels']>=20)
    assert ranked,'No genuine marine-level fjord margin'
    chosen=dict(native=ranked[0][1],**ranked[0][2])
    write(args.out/'RECEIVER.json',dict(status='PASS',selected=chosen,alternatives=options,source_signed_profiles=file_identity(source),hydraulic_contact=eye if (eye:=summ['source']) else None))
if __name__=='__main__':dispatch(main)
