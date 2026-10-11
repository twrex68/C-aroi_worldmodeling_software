"""Measure the unintended headwater contact and construct two local alternatives."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_width_revision_reader_v1 as mr
import saral_confluence_reader_v2 as cr
import saral_bank_preview_v2 as banks
import saral_continuous_terrain_v2 as original
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_headwater_conflict_v1.json'


def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    main=mr.SaralWidthRevision(ROOT/p['inputs']['main']['path']);tc=load_json(ROOT/p['inputs']['tributaries']['path']);r=tc['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:vals={k:f[k] for k in f.files}
    row=next(r for r in tc['branches'] if r['id']==p['branch']);prefix=row['payload_prefix']+'_';a={k[len(prefix):]:v for k,v in vals.items() if k.startswith(prefix)};branch=cr.SaralBranchTerrain(a,main);s=a['chainage_km'];target=p['proposed_main_water_clearance_km'];spacing=p['sample_spacing_km']
    def at(distance):
        i=np.clip(np.searchsorted(s,distance,side='right')-1,0,len(s)-2);f=(distance-s[i])/(s[i+1]-s[i]);ang=f*branch.theta[i];return np.cos(ang)[:,None]*branch.a[i]+np.sin(ang)[:,None]*branch.tangent[i]
    sample=np.linspace(0,s[-1],int(np.ceil(s[-1]/spacing))+1);xyz=at(sample);m=main.sample_xyz(xyz);bw=np.interp(sample,s,a['width_km']);clearance=m['distance_km']-(m['width_km']+bw)/2
    overlap=clearance<0;water=np.interp(sample,s,a['water_m']);head=xyz[0];nearest=main.nearest(head[None,:]);i=int(nearest['segment'][0]);signed=float(nearest['signed_distance_km'][0]);normal=main.normal[i]*np.sign(signed)
    # The cut is chosen beyond the final sampled clearance failure, then on the
    # original arc. Remaining original vertices retain every authored field.
    cutoff=float(sample[np.flatnonzero(clearance<target)[-1]+1]);cutpoint=at(np.array([cutoff]))[0];keep=s>cutoff
    trim={k:np.r_[np.interp(cutoff,s,v),v[keep]] for k,v in a.items() if v.ndim==1 and k!='chainage_km'}
    trim['native_yx']=np.vstack([main.native(cutpoint),a['native_yx'][keep]]);trim['chainage_km']=np.r_[0,s[keep]-cutoff]
    # Preserve the original head and move it landward, tapering the displacement
    # to zero after a bounded 8 km. Trial displacements are declared in profile.
    taper_length=max(8.,cutoff+3.);u=np.clip(s/taper_length,0,1);weight=1-u*u*(3-2*u);trials=[];shifted=None
    for distance in p['head_shift_trials_km']:
        points=main.xyz(*a['native_yx'].T);normal_here=normal[None,:]-np.sum(points*normal,axis=1)[:,None]*points;normal_here/=np.linalg.norm(normal_here,axis=1)[:,None]
        off=distance*weight;newxyz=np.cos(off/main.radius)[:,None]*points+np.sin(off/main.radius)[:,None]*normal_here;newxyz[weight==0]=points[weight==0]
        n={k:v.copy() for k,v in a.items()};n['native_yx']=main.native(newxyz).T;n['native_yx'][weight==0]=a['native_yx'][weight==0]
        lens=2*main.radius*np.arcsin(np.clip(np.linalg.norm(np.diff(newxyz,axis=0),axis=1)/2,0,1));n['chainage_km']=np.r_[0,np.cumsum(lens)];model=cr.SaralBranchTerrain(n,main)
        # Sample each proposed arc at <= 50 m, not just sparse vertices.
        ns=n['chainage_km'];d=np.linspace(0,ns[-1],int(np.ceil(ns[-1]/spacing))+1);ids=np.clip(np.searchsorted(ns,d,side='right')-1,0,len(ns)-2);ff=(d-ns[ids])/(ns[ids+1]-ns[ids]);an=ff*model.theta[ids];pts=np.cos(an)[:,None]*model.a[ids]+np.sin(an)[:,None]*model.tangent[ids];out=main.sample_xyz(pts);gap=out['distance_km']-(out['width_km']+np.interp(d,ns,n['width_km']))/2
        trial=dict(head_shift_km=distance,taper_length_original_km=taper_length,minimum_sampled_water_gap_km=float(gap.min()),proposed_length_km=float(ns[-1]),clearance_pass=bool(gap.min()>=target));trials.append(trial)
        if trial['clearance_pass'] and shifted is None:shifted=n;chosen=trial
    assert shifted is not None,'No declared head-shift alternative met clearance'
    own=load_json(ROOT/p['inputs']['ownership']['path']);r=own['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];box=own['bbox']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:features=f['generated_feature_except_pass_cols'];plain=f['class12_plain_candidate']
    def measure(data):
        model=cr.SaralBranchTerrain(data,main);ss=data['chainage_km'];dist=np.linspace(0,ss[-1],int(np.ceil(ss[-1]/spacing))+1);idx=np.clip(np.searchsorted(ss,dist,side='right')-1,0,len(ss)-2);f=(dist-ss[idx])/(ss[idx+1]-ss[idx]);angle=f*model.theta[idx];centre=np.cos(angle)[:,None]*model.a[idx]+np.sin(angle)[:,None]*model.tangent[idx];width=np.interp(dist,ss,data['width_km']);points=[]
        for frac in [-1,0,1]:points.append(np.cos(frac*width/(2*main.radius))[:,None]*centre+np.sin(frac*width/(2*main.radius))[:,None]*model.normal[idx])
        points=np.concatenate(points);out=main.sample_xyz(points);gap=out['distance_km']-out['width_km']/2;ny,nx=main.native(points);yy=np.rint(ny).astype(int)-box[0];xx=np.rint(nx).astype(int)-box[2];inside=(yy>=0)&(yy<features.shape[0])&(xx>=0)&(xx<features.shape[1]);feat=features[yy[inside],xx[inside]];pl=plain[yy[inside],xx[inside]]
        return dict(length_km=float(ss[-1]),minimum_sampled_edge_to_main_water_km=float(gap.min()),sample_count=len(points),missing_ownership_samples=int((~inside).sum()),generated_feature_sample_hits=int(feat.sum()),plain_sample_count=int(pl.sum()),head_native_yx=data['native_yx'][0].tolist(),head_water_m=float(data['water_m'][0]),head_width_m=float(data['width_km'][0]*1000),head_depth_m=float(data['depth_m'][0]))
    alternatives=[dict(id='A',name='Shorten the headwater',removed_head_length_km=cutoff,**measure(trim)),dict(id='B',name='Move the head landward',**chosen,**measure(shifted))]
    checks=dict(actual_old_head_in_main_water=bool(m['kind'][0]==1),only_terminal_leaf_altered=not any(r['parent']==row['id'] for r in tc['branches']),both_alternatives_clear_main_water=all(r['minimum_sampled_edge_to_main_water_km']>=target-.01 for r in alternatives),both_have_ownership=all(r['missing_ownership_samples']==0 for r in alternatives),both_no_mapped_feature_sample_hits=all(r['generated_feature_sample_hits']==0 for r in alternatives),parent_mouth_exact=bool(all(np.array_equal(n[k][-1],a[k][-1]) for n in [trim,shifted] for k in ['native_yx','water_m','bed_m','depth_m','width_km'])),shift_retained_course_after_taper_exact=bool(np.array_equal(shifted['native_yx'][weight==0],a['native_yx'][weight==0])))
    payload={'original_'+k:v for k,v in a.items()}
    for tag,n in [('A',trim),('B',shifted)]:payload.update({tag+'_'+k:v for k,v in n.items()})
    for k,v in dict(sample_distance_km=sample,original_clearance_km=clearance,original_main_water_m=m['centre_water_m'],original_branch_water_m=water).items():payload[k]=v
    dest=report.parent/'SARAL_HEADWATER_OPTIONS_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**payload)
    out=report.parent/'SARAL_HEADWATER_OPTIONS_v1.json';rec=dict(inputs=p['inputs'],branch=row['id'],parent=row['parent'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),original=dict(length_km=float(s[-1]),head_water_m=float(water[0]),main_water_at_head_m=float(m['centre_water_m'][0]),head_water_level_difference_m=float(water[0]-m['centre_water_m'][0]),head_depth_m=float(a['depth_m'][0]),maximum_overlap_depth_into_main_footprint_km=float(-clearance.min()),last_sampled_overlap_distance_from_head_km=float(sample[overlap][-1]),head_native_yx=a['native_yx'][0].tolist(),main_chainage_at_head_km=float(main.data['chainage_km'][i]*(1-nearest['fraction'][0])+main.data['chainage_km'][i+1]*nearest['fraction'][0])),alternatives=alternatives,shift_trials=trials,proposed_clearance_km=target,checks=checks,approved=False,terrain_adopted=False,hydrology_computed=False,scope='Two local planform alternatives for a terminal headwater swallowed by the widened main footprint. A trims the first segment span; B shifts only its head reach. Existing main and all other branches remain unchanged. Two-kilometre water separation is a proposed layout margin, not a solved drainage divide or final bank width. Source feature checks are nearest-native membership samples, not complete subcell clearance.')
    write_new_json(out,rec);write_new_json(report,dict(passed=all(checks.values()),checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),original=rec['original'],alternatives=alternatives))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [mr,cr,banks,original,inv]]))
