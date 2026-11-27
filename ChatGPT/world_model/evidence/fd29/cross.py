"""Trace the competing dry root candidates back to their signed source geometry and actual downstream controls."""
import argparse
from collections import Counter,defaultdict
from functools import lru_cache
import gzip,json,os,re,traceback
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from world_model.lp_fjord_terrain import inverse
from world_model.obligations import declared
from world_model.safe_io import load_json
from inlet import HERE,E,atlas,save,NativeTransform,SOURCE
from heads import sampled,encode
from higher import INDEX

def main(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    policy=load_json(atlas.POLICY);store=Path(policy['destination']);tr=NativeTransform.from_json(base/atlas.FRAME)
    with np.load(store/SOURCE) as z:
        p={k:z[k] for k in ('feature_id','root_index','feature_offsets','native_yx','width_m','chainage_m','floor_m','stage_m','wet_role','wet_length_m','source_role','plate','status','parent_index')}
    slots=np.flatnonzero((p['wet_role']>1)&(p['status']==0));f,rc,z,arc=sampled(p,tr,slots)
    alive=z>p['stage_m'][f];f,rc,z,arc=f[alive],rc[alive],z[alive],arc[alive];keys=encode(rc)
    by=np.argsort(keys);sorted_keys=keys[by];u,start,cnt=np.unique(sorted_keys,return_index=True,return_counts=True)
    index=load_json(store/'restart/fjords/s13/network.json');tf=tr
    @lru_cache(maxsize=5)
    def chunk(first):
        with gzip.open(store/f'drainage/fjords/s13/chunks/{first:06d}/attributes.json.gz','rt') as h:return json.load(h)
    def source(i):
        first=next(k['first'] for k in index['chunks'] if k['first']<=i<k['stop'])
        r=chunk(first)[i-first];s=p['feature_offsets'][i:i+2];points=p['native_yx'][slice(*s)]
        return dict(feature_index=int(i),id=r['id'],role=int(p['source_role'][i]),plate=int(p['plate'][i]),order=r['order'],tier=r['tier'],provenance=r.get('provenance'),joins=r.get('joins'),
           root=int(p['root_index'][i]),initial_and_final_native_yx=points[[0,-1]].tolist(),
           receiving_datum_m=float(p['stage_m'][i]),first_and_last_floor_m=p['floor_m'][[s[0],s[1]-1]].tolist())
    pair_data=defaultdict(list)
    for k in np.flatnonzero(cnt>1):
        members=by[start[k]:start[k]+cnt[k]]
        for j,a in enumerate(members):
            for b in members[j+1:]:
                if p['root_index'][f[a]]==p['root_index'][f[b]]:continue
                if f[a]>f[b]:a0,b0=b,a
                else:a0,b0=a,b
                pair_data[(int(f[a0]),int(f[b0]))].append([*rc[a0].tolist(),float(z[a0]),float(z[b0]),float(arc[a0]),float(arc[b0])])
    records=[]
    for (fa,fb),pts in pair_data.items():
        d=np.array(pts);lat,lon=inverse(d[:,0]+.5,d[:,1]+.5)
        y0,x0=tf.latlon(0,0);dy,_=tf.latlon(1,0);_,dx=tf.latlon(0,1)
        ys=(lat-y0)/(dy-y0);xs=(lon-x0)/(dx-x0)
        records.append(dict(left=source(fa),right=source(fb),shared_50m_centers=len(pts),min_max_native_yx=[float(ys.min()),float(xs.min()),float(ys.max()),float(xs.max())],
            left_right_signed_height_difference_m=[float((d[:,2]-d[:,3]).min()),float((d[:,2]-d[:,3]).max())],
            source_arc_m_spans=[[float(d[:,4].min()),float(d[:,4].max())],[float(d[:,5].min()),float(d[:,5].max())]],
            left_right_floor_ranges_m=[[float(d[:,2].min()),float(d[:,2].max())],[float(d[:,3].min()),float(d[:,3].max())]],
            first_intersection_grid_rc=d[0,:2].astype(int).tolist()))
    prior=load_json(store/INDEX)
    roots=sorted(set(r['source_root_index'] for r in prior['groups']))
    summaries=[]
    for i in roots:
        cases=[r for r in records if r['left']['root']==i or r['right']['root']==i]
        # Along an owned source from its receiving water toward inland: the earliest original crossing
        # on the red main is the first trunk-level obstacle for its downstream-ordered tree.
        prim=[]
        for r in cases:
            if i==r['left']['feature_index']:prim.append((r['source_arc_m_spans'][0][0],r))
            elif i==r['right']['feature_index']:prim.append((r['source_arc_m_spans'][1][0],r))
        branch_counts=Counter(tuple(sorted([min(5,r['left']['role']),min(5,r['right']['role'])])) for r in cases)
        summaries.append(dict(root=source(i),held=sum(r['dry_centers'] for r in prior['groups'] if r['source_root_index']==i),
            pair_count=len(cases),pair_role_counts={str(k):v for k,v in branch_counts.items()},main_crossings=[r for _,r in sorted(prim,key=lambda v:v[0])]))
    save(args.out/'CROSSINGS.json',dict(root_summaries=summaries,pairs=sorted(records,key=lambda r:-r['shared_50m_centers'])))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
