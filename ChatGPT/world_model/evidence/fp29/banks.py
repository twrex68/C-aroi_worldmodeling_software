"""Measure different-stage wet profiles whose full-width tapered banks overlap using local tangent metric."""
import argparse
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import traceback
import numpy as np
from scipy.spatial import cKDTree
from cearoi_native_geom_v1 import NativeTransform
from cearoi_metric_v1 import RADIUS_KM,unit_xyz
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

FRAME='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
R=1000*RADIUS_KM

def dot(a,b):return np.sum(a*b,axis=-1)
def wedge(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]

def endpoint_penetration(p,r,u,v,ru,rv):
    """Largest penetration of a point-disk into a sweep of disks with linearly varying radii."""
    d=v-u;length=np.linalg.norm(d,axis=-1)
    direction=d/np.maximum(length,1.e-12)[:,None];delta=p-u
    along=dot(delta,direction);height=abs(wedge(delta,direction))
    k=(rv-ru)/np.maximum(length,1.e-12)
    t=(along+height*k/np.sqrt(np.maximum(1-k*k,1.e-16)))/np.maximum(length,1.e-12)
    t=np.where(k>=1,1,np.where(k<=-1,0,np.clip(t,0,1)))
    q=u+t[:,None]*d
    return r+ru+t*(rv-ru)-np.linalg.norm(q-p,axis=-1),t

def joint(a,b,c,d,ra,rb,rc,rd):
    n=len(a);u=b-a;v=d-c;w=c-a
    den=wedge(u,v)
    t=np.divide(wedge(w,v),den,out=np.zeros(n),where=den!=0)
    s=np.divide(wedge(w,u),den,out=np.zeros(n),where=den!=0)
    cross=(den!=0)&(t>=0)&(t<=1)&(s>=0)&(s<=1)
    vals=[np.where(cross,ra+t*(rb-ra)+rc+s*(rd-rc),-np.inf)]
    ts=[t];ss=[s]
    for pt,r,t0 in ((a,ra,0.),(b,rb,1.)):
        z,s=endpoint_penetration(pt,r,c,d,rc,rd)
        vals.append(z);ts.append(np.full(n,t0));ss.append(s)
    for pt,r,s0 in ((c,rc,0.),(d,rd,1.)):
        z,t=endpoint_penetration(pt,r,a,b,ra,rb)
        vals.append(z);ts.append(t);ss.append(np.full(n,s0))
    vals=np.array(vals);k=vals.argmax(axis=0);z=np.arange(n)
    return vals[k,z],np.array(ts)[k,z],np.array(ss)[k,z],cross

def run(out):
    # Constant-width crossings, touching parallel banks, separated banks, and a tapered flank.
    z=np.zeros(4);line=np.array([[0.,0.]]*4);end=np.array([[10.,0.]]*4)
    start2=np.array([[5.,-3.],[2.,4.],[2.,5.],[5.,6.]])
    end2=np.array([[5.,3.],[8.,4.],[8.,5.],[5.,6.]])
    rad=np.array([2.,2.,2.,1.])
    r_end=np.array([2.,2.,2.,5.])
    found,_,_,cross=joint(line,end,start2,end2,rad,r_end,rad,rad)
    np.testing.assert_allclose(found[:3],[4.,0.,-1.],atol=1.e-10)
    np.testing.assert_allclose(found[3],4.-6.*np.sqrt(1-.4**2),atol=1.e-10)
    assert cross.tolist()==[True,False,False,False]
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path('F:/LP-terrain')
    name='v1' if (store/'releases/lp-fjord-carve-profiles-v1.json').exists() else 'preview-v2'
    doc=load_json(store/f'restart/fjords/s13/carve-profiles-{name}.json')
    source=store/doc['profiles']
    assert file_identity(source)==doc['identity']
    with np.load(source) as z:
        off=z['feature_offsets'];p=z['native_yx'];stage=z['stage_m'];role=z['order'];st=z['chainage_m'];wet=z['wet_length_m']
        width=z['width_m'];ident=z['feature_id'];first=z['source_start_m'];root=z['root_index'];plate=z['plate']
    owner=np.repeat(np.arange(len(stage)),np.diff(off))
    idx=np.flatnonzero((owner[:-1]==owner[1:])&(st[:-1]<wet[owner[:-1]])&np.isfinite(stage[owner[:-1]]))
    who=owner[idx];s=st[idx];ds=st[idx+1]-s
    f=np.minimum(1,(wet[who]-s)/ds)
    start=p[idx];end=start+f[:,None]*(p[idx+1]-start)
    r0=width[idx]*.5;r1=r0+.5*f*(width[idx+1]-width[idx])
    tf=NativeTransform.from_json(data/FRAME)
    a=unit_xyz(*tf.latlon(*start.T));b=unit_xyz(*tf.latlon(*end.T))
    mid=(a+b)*.5;mid/=np.linalg.norm(mid,axis=1)[:,None]
    extent=R*np.maximum(np.linalg.norm(a-mid,axis=1),np.linalg.norm(b-mid,axis=1))+np.maximum(r0,r1)+.1
    codes=np.digitize(extent,2.**np.arange(8,19));group=stage[who]
    pairs={};candidates=0;segment_hits=0;axis_pairs=set();precise_pairs=set()
    separation_bounds={}
    for upper in sorted(np.unique(group))[1:]:
        known=np.flatnonzero(group==upper)
        buckets=[(lower,k) for lower in np.unique(group[group<upper]) for k in np.unique(codes[group==lower])]
        for lower,bucket in buckets:
            fallback=np.flatnonzero((group==lower)&(codes==bucket))
            tree=cKDTree(mid[fallback]);lim=extent[fallback].max()
            for block in np.array_split(known,max(1,int(np.ceil(len(known)/128)))):
                # A nearest-centre lower bound subtracts the searcher's complete covering-ball
                # extent and the largest covering-ball extent in the lower water's radius bin.
                ds_nearest,_=tree.query(mid[block],k=1)
                level_pair=f'{upper:.3f} / {lower:.3f}'
                sep=float(np.min(ds_nearest*R-extent[block]-lim))
                separation_bounds[level_pair]=min(separation_bounds.get(level_pair,np.inf),sep)
                lists=tree.query_ball_point(mid[block],(extent[block]+lim)/R)
                nn=np.fromiter((len(q) for q in lists),dtype='int32',count=len(block))
                if not nn.sum():continue
                i=np.repeat(block,nn);j=fallback[np.concatenate([q for q in lists if len(q)])]
                feasible=R*np.linalg.norm(mid[i]-mid[j],axis=1)<=extent[i]+extent[j]
                i=i[feasible];j=j[feasible]
                if not len(i):continue
                candidates+=len(i)
                center=mid[i]+mid[j];center/=np.linalg.norm(center,axis=1)[:,None]
                east=np.column_stack((-center[:,1],center[:,0],np.zeros(len(i))))
                east/=np.linalg.norm(east,axis=1)[:,None]
                north=np.cross(center,east)
                def xy(q):
                    return R*np.column_stack((dot(q,east),dot(q,north)))
                pen,t,u,cross=joint(xy(a[i]),xy(b[i]),xy(a[j]),xy(b[j]),r0[i],r1[i],r0[j],r1[j])
                hits=np.flatnonzero(pen>=0)
                segment_hits+=len(hits)
                for h in hits:
                    I,J=i[h],j[h];Ka,Kb=who[I],who[J];key=(int(Ka),int(Kb))
                    if cross[h]:axis_pairs.add(key)
                    if (s[I]>=first[Ka]-.000001 and s[J]>=first[Kb]-.000001 and role[Ka]<=1 and role[Kb]<=1):
                        precise_pairs.add(key)
                    if key in pairs and pairs[key][0]>=pen[h]:continue
                    qa=(1-t[h])*start[I]+t[h]*end[I];qb=(1-u[h])*start[J]+u[h]*end[J]
                    depth=pen[h];rA=r0[I]+t[h]*(r1[I]-r0[I]);rB=r0[J]+u[h]*(r1[J]-r0[J])
                    site=(rB*qa+rA*qb)/(rA+rB)
                    pairs[key]=(float(depth),site.tolist(),float(s[I]+t[h]*f[I]*ds[I]),
                        float(s[J]+u[h]*f[J]*ds[J]),float(rA),float(rB))
    rows=[];by_role=Counter();by_stage=Counter()
    for (K,L),v in sorted(pairs.items(),key=lambda val:-val[1][0]):
        fmt=lambda i,sta,rad:dict(slot=int(i),id=str(ident[i]),root_id=str(ident[root[i]]),plate=int(plate[i]),order=int(role[i]),
             stage_m=float(stage[i]),profile_station_m=sta,local_half_width_m=rad,source_support='ink' if sta>=first[i]-.000001 and role[i]<=1 else 'junction_extension' if sta<first[i]-.000001 else 'generated')
        la,lo=tf.latlon(*v[1])
        row=dict(max_overlap_m=v[0],native_yx=v[1],lat_lon=[float(la),float(lo)],upper=fmt(K,v[2],v[4]),lower=fmt(L,v[3],v[5]),axes_cross=(K,L) in axis_pairs,
            any_drawn_source_bank_overlap=(K,L) in precise_pairs)
        rows.append(row)
        by_role[' / '.join([row['upper']['source_support'],row['lower']['source_support']])]+=1
        by_stage[str((round(stage[K],3),round(stage[L],3)))]+=1
    with gzip.open(out/'BANKS.json.gz','wt',encoding='utf8') as stream:
        json.dump(rows,stream,separators=(',',':'))
    report=dict(status='PASS',profile=name,profile_sha256=doc['identity']['sha256'],wet_segments=int(len(idx)),stages_m=np.unique(group).tolist(),
        bounded_segment_pairs=int(candidates),overlapping_segment_pairs=int(segment_hits),distinct_feature_pairs=len(rows),
        crossing_wet_axis_pairs=len(axis_pairs),original_ink_bank_pairs=len(precise_pairs),deepest_ten=rows[:10],by_stages=dict(by_stage),worst_point_support=dict(by_role),
        distinct_stage_bank_separation_lower_bound_m=separation_bounds)
    (out/'SUMMARY.json').write_text(json.dumps(report,indent=2),encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args();args.out.mkdir(exist_ok=True,parents=True)
    try:run(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
