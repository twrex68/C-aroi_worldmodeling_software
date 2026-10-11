"""Scan native centres of every tributary bank and outer source transition."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_branch_banks_v1 as branch
import saral_wet_network_v2 as network
import saral_confluence_reader_v2 as confluence
import saral_width_revision_reader_v1 as mr
import saral_bank_preview_v2 as banks
import saral_continuous_terrain_v2 as original
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_outer_bank_survey_v1.json'
def batch(model,pts):
    parts=[model.sample_xyz(pts[i:i+512]) for i in range(0,len(pts),512)]
    return {k:np.concatenate([p[k] for p in parts]) for k in parts[0]}
def arrays(r,keys):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in keys}
def worker(report):
    p=load_json(PROFILE);inp=p['inputs']
    for r in inp.values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    main=mr.SaralWidthRevision(ROOT/inp['main']['path']);net=network.SaralWetNetwork(main,ROOT/inp['tributaries']['path']);own=load_json(ROOT/inp['ownership']['path']);box=own['bbox'];fields=arrays(own['payload'],['generated_feature_except_pass_cols','class12_plain_candidate']);comp=load_json(ROOT/own['inputs']['components']['path']);fields.update(arrays(comp['payload'],['cls','source_protect']));shape=fields['cls'].shape;support=np.zeros(shape,bool);core=support.copy();wet_exclusion=support.copy();contributors=np.zeros(shape,np.uint8);checks={};rows=[];total_scanned=0
    for k,m in enumerate(net.models[1:],1):
        row=net.rows[k];b=branch.SaralBranchBanks(m.data,main,row);join=m.data.get('outer_join_km',np.full(len(m.theta)+1,p['parameters']['branch_outer_join_km'][str(row['rank'])]));line=m.data['native_yx'];rise=max(m.data[x+'_rim_above_water_m'].max() for x in ['left','right']);angle=min(m.data[x+'_angle_deg'].min() for x in ['left','right']);reach=m.data['width_km'].max()/2+m.data['terrace_km'].max()+rise/np.tan(np.radians(angle))/1000+join.max();delta=(reach+float(m.theta.max()*m.radius)/2)/m.radius;t=main.transform;maxlat=float(np.max(abs(t[3]+t[5]*line[:,0])));dlat=np.degrees(delta);dlon=np.degrees(np.arcsin(np.sin(delta)/np.cos(np.radians(maxlat))));pad=np.array([dlat/abs(t[5]),dlon/abs(t[1])])+2;lo=np.floor(line.min(axis=0)-pad).astype(int);hi=np.ceil(line.max(axis=0)+pad).astype(int);ny,nx=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1),indexing='ij');native=np.c_[ny.ravel(),nx.ravel()];pts=main.xyz(*native.T);raw=batch(b,pts);seg=raw['segment'];f=raw['fraction'];j=join[seg]*(1-f)+join[seg+1]*f;selected=(raw['distance_km']>=raw['width_km']/2)&(raw['distance_km']<=raw['rim_distance_km']+j);q=np.flatnonzero(selected);wet=batch(net,pts[q])['wet'] if len(q) else np.array([],bool);v=q[~wet];iy=native[:,0]-box[0];ix=native[:,1]-box[2];inside=(iy>=0)&(ix>=0)&(iy<shape[0])&(ix<shape[1]);checks[row['id']+'_native_ownership_coverage']=bool(inside[q].all());assert inside[q].all();support[iy[v],ix[v]]=True;contributors[iy[v],ix[v]]+=1;c=v[raw['distance_km'][v]<=raw['rim_distance_km'][v]];core[iy[c],ix[c]]=True;w=q[wet];wet_exclusion[iy[w],ix[w]]=True
        counts={name:int(fields[name][iy[v],ix[v]].astype(bool).sum()) for name in ['generated_feature_except_pass_cols','class12_plain_candidate','source_protect']};rows.append(dict(id=row['id'],rank=row['rank'],envelope_centres=len(native),bank_and_outer_dry_centres=len(v),bank_core_centres=len(c),other_water_excluded=len(w),source_counts=counts));total_scanned+=len(native)
    checks['dry_support_excludes_all_sampled_network_water']=not bool((support&wet_exclusion).any())
    counts={name:int(fields[name][support].astype(bool).sum()) for name in ['generated_feature_except_pass_cols','class12_plain_candidate','source_protect']};classes={str(int(c)):int(n) for c,n in zip(*np.unique(fields['cls'][support],return_counts=True))};stats=dict(envelope_centres_with_repeats=total_scanned,unique_dry_support_centres=int(support.sum()),unique_core_centres=int(core.sum()),unique_wet_exclusion_centres=int(wet_exclusion.sum()),overlapping_dry_support_centres=int((contributors>1).sum()),maximum_dry_bank_contributors=int(contributors.max()),source_counts=counts,classes=classes,feature_contact_branches=[r['id'] for r in rows if r['source_counts']['generated_feature_except_pass_cols']])
    dest=report.parent/'SARAL_OUTER_BANK_SURVEY_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,bank_support=support,bank_core=core,wet_exclusion=wet_exclusion,branch_contributors=contributors,native_bbox=np.array(box))
    out=report.parent/'SARAL_OUTER_BANK_SURVEY_v1.json';rec=dict(inputs=inp,parameters=p['parameters'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),checks=checks,passed=all(checks.values()),branches=rows,totals=stats,scope='Every native centre in conservative envelopes of all 77 tributary banks and proposed outer transitions, including the selected broader head. Unique native centre counts, not subcell areas. Main banks separately surveyed. Feature/protection contacts remain required source-fitting work; no terrain or protection array modified.',terrain_adopted=False);write_new_json(out,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,check_count=len(checks),totals=stats,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [branch,network,confluence,mr,banks,original,inv]]))
