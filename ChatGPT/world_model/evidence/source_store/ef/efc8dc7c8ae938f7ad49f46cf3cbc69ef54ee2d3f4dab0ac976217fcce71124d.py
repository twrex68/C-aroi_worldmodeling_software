"""Screen full river-tree centreline arc contacts against graph topology."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_width_revision_reader_v1 as mr
import saral_confluence_reader_v2 as cr
import saral_bank_preview_v2 as banks
import saral_continuous_terrain_v2 as original
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_network_geometry_v2.json'


def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    assert load_json(ROOT/p['inputs']['approval']['path'])['approved']
    main=mr.SaralWidthRevision(ROOT/p['inputs']['main']['path']);rec=load_json(ROOT/p['inputs']['tributaries']['path']);r=rec['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:vals={k:f[k] for k in f.files}
    options=load_json(ROOT/p['inputs']['headwater_options']['path']);op=options['payload'];assert file_identity(ROOT/op['path'])['sha256']==op['sha256']
    target=next(q for q in rec['branches'] if q['id']==options['branch']);prefix=target['payload_prefix']+'_';tag=p['candidate_id']+'_'
    with np.load(ROOT/op['path'],allow_pickle=False) as f:
        for key in f.files:
            if key.startswith(tag):vals[prefix+key[len(tag):]]=f[key]
    models=[main];ids=['saral.main'];parents=[None];junctions=[None]
    for row in rec['branches']:
        prefix=row['payload_prefix']+'_';a={k[len(prefix):]:v for k,v in vals.items() if k.startswith(prefix)};models.append(cr.SaralBranchTerrain(a,main));ids.append(row['id']);parents.append(row['parent']);junctions.append(row['parent_vertex'])
    ends=np.cumsum([len(m.a) for m in models]);starts=np.r_[0,ends[:-1]];owner=np.concatenate([np.full(len(m.a),k,np.int16) for k,m in enumerate(models)])
    A=np.concatenate([m.a for m in models]);B=np.concatenate([m.b for m in models]);T=np.concatenate([m.tangent for m in models]);N=np.concatenate([m.normal for m in models]);TH=np.concatenate([m.theta for m in models]);mid=np.concatenate([m.mid for m in models]);R=main.radius
    S0=np.concatenate([m.data['chainage_km'][:-1] for m in models]);S1=np.concatenate([m.data['chainage_km'][1:] for m in models]);W0=np.concatenate([m.data['width_km'][:-1] for m in models]);W1=np.concatenate([m.data['width_km'][1:] for m in models]);seglen=TH*R
    cap=float(seglen.max()+max(W0.max(),W1.max()));pairs=cKDTree(mid).query_pairs(2*np.sin(cap/(2*R)),output_type='ndarray')
    # Tighter individual segment caps, retaining full maximum width per segment.
    dmid=2*R*np.arcsin(np.clip(np.linalg.norm(mid[pairs[:,0]]-mid[pairs[:,1]],axis=1)/2,0,1));maxw=np.maximum(W0,W1);limit=(seglen[pairs[:,0]]+seglen[pairs[:,1]]+maxw[pairs[:,0]]+maxw[pairs[:,1]])/2
    pairs=pairs[dmid<=limit+1e-9];same=owner[pairs[:,0]]==owner[pairs[:,1]];along=abs((S0[pairs[:,0]]+S1[pairs[:,0]]-S0[pairs[:,1]]-S1[pairs[:,1]])/2)
    near=same&(along<=np.maximum(3*(maxw[pairs[:,0]]+maxw[pairs[:,1]]),2*(seglen[pairs[:,0]]+seglen[pairs[:,1]])))
    local_excluded=int(near.sum());pairs=pairs[~near];hits=[]
    def foot(point,j):
        theta=np.clip(np.arctan2(np.sum(point*T[j],axis=1),np.sum(point*A[j],axis=1)),0,TH[j]);f=theta/TH[j];q=np.cos(theta)[:,None]*A[j]+np.sin(theta)[:,None]*T[j]
        dist=2*R*np.arcsin(np.clip(np.linalg.norm(point-q,axis=1)/2,0,1));return dist,f
    for start in range(0,len(pairs),4096):
        i,j=pairs[start:start+4096].T;best=np.full(len(i),np.inf);fi=np.zeros(len(i));fj=fi.copy();dd=fi.copy()
        candidates=[]
        for point,src,other,endpoint,swapped in [(A[i],i,j,0.,False),(B[i],i,j,1.,False),(A[j],j,i,0.,True),(B[j],j,i,1.,True)]:
            dist,f=foot(point,other);end=np.full(len(i),endpoint);candidates.append((dist,f,end) if swapped else (dist,end,f))
        meet=np.cross(N[i],N[j]);norm=np.linalg.norm(meet,axis=1);meet=np.divide(meet,norm[:,None],out=np.zeros_like(meet),where=norm[:,None]>1e-14)
        for sign in [-1,1]:
            q=sign*meet;ai=np.arctan2(np.sum(q*T[i],axis=1),np.sum(q*A[i],axis=1));aj=np.arctan2(np.sum(q*T[j],axis=1),np.sum(q*A[j],axis=1));inside=(norm>1e-14)&(ai>=0)&(ai<=TH[i])&(aj>=0)&(aj<=TH[j]);candidates.append((np.where(inside,0,np.inf),ai/TH[i],aj/TH[j]))
        for dist,x,y in candidates:
            wi=W0[i]*(1-x)+W1[i]*x;wj=W0[j]*(1-y)+W1[j]*y;gap=dist-(wi+wj)/2;take=gap<best;best[take]=gap[take];fi[take]=x[take];fj[take]=y[take];dd[take]=dist[take]
        for k in np.flatnonzero(best< -1e-7):
            oi=int(owner[i[k]]);oj=int(owner[j[k]]);si=float(S0[i[k]]*(1-fi[k])+S1[i[k]]*fi[k]);sj=float(S0[j[k]]*(1-fj[k])+S1[j[k]]*fj[k]);expected=parents[oi]==ids[oj] or parents[oj]==ids[oi]
            child=oi if parents[oi]==ids[oj] else oj if parents[oj]==ids[oi] else None;cs=si if child==oi else sj;terminal=None if child is None else float(models[child].data['chainage_km'][-1]-cs)
            hits.append(dict(first=ids[oi],second=ids[oj],first_segment=int(i[k]-starts[oi]),second_segment=int(j[k]-starts[oj]),first_chainage_km=si,second_chainage_km=sj,centreline_gap_km=float(dd[k]),wet_gap_km=float(best[k]),expected_parent_child=expected,child_distance_to_mouth_km=terminal))
    groups={}
    for h in hits:
        key=(h['first'],h['second']);g=groups.setdefault(key,dict(first=key[0],second=key[1],segment_contacts=0,minimum_wet_gap_km=0.,expected_parent_child=h['expected_parent_child'],maximum_child_distance_to_mouth_km=0.,examples=[]));g['segment_contacts']+=1;g['minimum_wet_gap_km']=min(g['minimum_wet_gap_km'],h['wet_gap_km'])
        if h['child_distance_to_mouth_km'] is not None:g['maximum_child_distance_to_mouth_km']=max(g['maximum_child_distance_to_mouth_km'],h['child_distance_to_mouth_km'])
        if len(g['examples'])<3:g['examples'].append(h)
    unexpected=[g for g in groups.values() if not g['expected_parent_child']];checks=dict(all_78_courses_loaded=len(models)==78,all_77_parent_contacts_found=sum(g['expected_parent_child'] for g in groups.values())==77,no_nonparent_screen_contacts=not unexpected)
    out=report.parent/'SARAL_NETWORK_GEOMETRY_v2.json';result=dict(inputs=p['inputs'],checks=checks,course_count=len(models),segment_count=len(A),conservative_candidate_pairs=len(pairs),excluded_nearby_same_course_pairs=local_excluded,candidate_id=p['candidate_id'],contacts=list(groups.values()),unexpected_contacts=unexpected,scope='Exact great-circle segment endpoint/arc and intersection contact candidates, using linearly interpolated width at tested contact points. Conservative screen; varies width along segment and does not prove all bank/shore topology or local same-course competition.',terrain_adopted=False)
    write_new_json(out,result);write_new_json(report,dict(passed=bool(all(checks.values())),checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [mr,cr,banks,original,inv]]))
