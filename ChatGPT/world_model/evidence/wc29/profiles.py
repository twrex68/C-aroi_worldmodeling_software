"""Recompute every surviving original orange arm and descendant at its actual canonical F4 junction."""
import traceback
from cearoi_native_geom_v1 import NativeTransform
from cearoi_metric_v1 import gc_km
from world_model.lp_production_store import publish
from common import *
DEST='drainage/fjords/s13/f4-f5-canonical-profiles-v1.npz'
ID='lp-fjord-f4-f5-canonical-profiles-v1'
def authority(store):
    receipt=load_json(store/'releases/lp-fjord-f4-f5-989-1192-crossover-v1.json')
    assert file_identity(store/AUTH)==receipt['files'][AUTH]
    ctrl=load_json(store/AUTH)
    assert file_identity(store/SOURCE)==ctrl['source_profile_identity']
    assert len(ctrl['omit_slots'])==109 and len(ctrl['retained_family_slots'])==56 and len(ctrl['rebind_features'])==20
    return ctrl
def run(a):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(atlas.POLICY);store=Path(policy['destination']);tf=NativeTransform.from_json(data/atlas.FRAME)
    ctrl=authority(store);slots=np.array(sorted(ctrl['retained_family_slots']),np.int32)
    relink={row['feature_index']:row for row in ctrl['rebind_features']}
    with np.load(store/SOURCE) as z:
        off=z['feature_offsets'];coords=z['native_yx'];chain=z['chainage_m'];width=z['width_m'];oldf=z['floor_m']
        par=z['parent_index'];root=z['root_index'];start=z['source_start_m'];station=z['parent_station_m']
        stages=z['stage_m'];rates=z['grade_m_per_km'];depth=z['rooted_chain_depth'];feat=z['feature_id'];plate=z['plate'];order=z['order']
    changed={};receivers=np.full(len(slots),np.nan)
    current_start=start.copy();pstat=station.copy();r=root.copy();parents=par.copy();level=depth.copy()
    locator={int(q):j for j,q in enumerate(slots)}
    def vertex(i):
        if i in changed:return changed[i]
        sl=slice(off[i],off[i+1]);return coords[sl],chain[sl],width[sl],oldf[sl]
    for i in sorted(slots,key=lambda q:(depth[q],q)):
        i=int(i);section=slice(off[i],off[i+1]);v,s,w,f=vertex(i);par0=int(par[i])
        if i in relink:
            info=relink[i];j=int(info['receiver_feature_index']);parents[i]=j
            yp,sp,wp,fp=vertex(j);seg=int(info['final_profile_segment_index']);frac=info['final_profile_segment_fraction']
            point=yp[seg]+frac*(yp[seg+1]-yp[seg]);z0=fp[seg]+frac*(fp[seg+1]-fp[seg])
            np.testing.assert_allclose(point,info['receiver_point_yx'],atol=1.e-7,rtol=0)
            assert abs(z0-info['active_receiving_floor_m'])<1.e-7
            pstat[i]=sp[seg]+frac*(sp[seg+1]-sp[seg])
            neck=np.array(info['seaward_to_source_native_yx'],float)
            np.testing.assert_allclose(neck[0],point,atol=1.e-8,rtol=0)
            source_j=int(np.argmin(abs(s-start[i])));assert abs(s[source_j]-start[i])<1.e-5
            np.testing.assert_allclose(neck[-1],v[source_j],atol=1.e-7,rtol=0)
            unique=np.r_[True,np.any(np.diff(neck,axis=0)!=0,axis=1)];neck=neck[unique]
            la,lo=tf.latlon(*neck.T);cs=np.r_[0.,1000*np.cumsum(gc_km(la[:-1],lo[:-1],la[1:],lo[1:]))]
            current_start[i]=cs[-1]
            v=np.vstack([neck[:-1],v[source_j:]]);s=np.r_[cs[:-1],(s[source_j:]-start[i])+cs[-1]]
            w=np.r_[np.repeat(w[source_j],max(0,len(neck)-1)),w[source_j:]]
        else:
            j=par0
            assert j in changed,(i,j)
            yp,sp,wp,fp=vertex(j)
            pstat[i]=current_start[j]+station[i]-start[j]
            target=np.array([np.interp(pstat[i],sp,yp[:,k]) for k in (0,1)])
            np.testing.assert_allclose(target,v[0],atol=1.e-5,rtol=0)
            z0=np.interp(pstat[i],sp,fp)
        r[i]=r[j];level[i]=int(level[j])+1;assert r[i]==5218 and stages[i]==stages[j]==0.
        f=z0+s*rates[i]/1000.;changed[i]=(v,s,w,f);receivers[locator[i]]=z0
        assert np.all(np.diff(s)>0) and np.all(w>=400) and abs(f[0]-z0)<1.e-9
    coff=np.r_[0,np.cumsum([len(changed[int(i)][0]) for i in slots])].astype('int32')
    arrays=[np.concatenate([changed[int(i)][k] for i in slots]) for k in range(4)]
    lengths=arrays[1][coff[1:]-1]
    fields=dict(feature_index=slots,feature_id=feat[slots],feature_offsets=coff,native_yx=arrays[0],chainage_m=arrays[1],width_m=arrays[2],floor_m=arrays[3],
        stage_m=stages[slots],parent_index=parents[slots],root_index=r[slots],source_start_m=current_start[slots],source_length_m=lengths-current_start[slots],
        parent_station_m=pstat[slots],rooted_chain_depth=level[slots],grade_m_per_km=rates[slots],mouth_floor_m=receivers,
        wet_length_m=np.clip((stages[slots]-receivers)*1000./rates[slots],0.,lengths),full_length_m=lengths,plate=plate[slots],order=order[slots],
        archived_parent_index=par[slots],archived_root_index=root[slots],omit_slots=np.array(ctrl['omit_slots'],np.int32))
    dest=a.work/'profiles.npz';np.savez_compressed(dest,**fields)
    summary=dict(status='PASS',new_f4_profile_members=len(slots),rebound_original_orange=len(relink),generated_descendant_profiles=len(slots)-len(relink),
        archived_duplicate_members=len(ctrl['omit_slots']),profile=DEST,source=SOURCE,source_identity=ctrl['source_profile_identity'],authority=AUTH,
        authority_identity=file_identity(store/AUTH),wet_members=int(np.count_nonzero(fields['wet_length_m']>0)),
        submerged_length_km=float(fields['wet_length_m'].sum()/1000),emerged_length_km=float((lengths-fields['wet_length_m']).sum()/1000),
        receiver_floors_m=[float(receivers.min()),float(receivers.max())])
    rc=publish(store,ID,{DEST:(dest,file_identity(dest))},summary,policy,a.work)
    save(a.out/'PROFILES.json',dict(**summary,release=rc['manifest'],release_sha256=rc['sha256'],profile_identity=file_identity(dest)))
if __name__=='__main__':
    a=parse()
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
