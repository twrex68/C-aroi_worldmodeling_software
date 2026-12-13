"""Detect intersecting original ink axes with distinct physical receiving stages."""
import argparse
from pathlib import Path
import os
import json
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_fjord_terrain import Segments
from world_model.obligations import declared
from world_model.safe_io import load_json
from screen import POLICY
FRAME='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
def main(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    dest=Path(load_json(POLICY)['destination'])
    final=dest/'drainage/fjords/s13/carve-profiles-v1.npz'
    src=final if final.exists() else final.with_name('carve-profiles-preview-v1.npz')
    with np.load(src,allow_pickle=False) as z:
        p={i:z[i] for i in z.files}
    tf=NativeTransform.from_json(data/FRAME)
    seg=Segments(p,tf)
    order=p['order'];base=p['source_start_m'];chain=p['chainage_m']
    stages=seg.stage;rows=p['native_yx'];pairs=[];witnesses={}
    # Each true intersection has a unique original segment pair, irrespective of spatial bins.
    seen=set()
    for group in seg.regions():
        for by in range(group[0]*8,group[0]*8+8):
            for bx in range(group[1]*8,group[1]*8+8):
                ss=seg.members(by,bx);own=seg.owner[ss];start=seg.start[ss]
                keep=(order[own]<2)&(chain[start+1]>base[own])&(p['floor_m'][start]<stages[own])
                ss=ss[keep];own=own[keep];start=start[keep]
                if not len(ss) or np.ptp(stages[own])<1.e-5:continue
                a=rows[start];vec=rows[start+1]-a
                for l in np.flatnonzero(stages[own]>0):
                    cand=np.flatnonzero(stages[own]<stages[own[l]]-1.e-5)
                    if not len(cand):continue
                    v=vec[l];w=vec[cand];delta=a[cand]-a[l]
                    den=v[0]*w[:,1]-v[1]*w[:,0]
                    den[abs(den)<1.e-12]=np.nan
                    t=(delta[:,0]*w[:,1]-delta[:,1]*w[:,0])/den
                    u=(delta[:,0]*v[1]-delta[:,1]*v[0])/den
                    for j in np.flatnonzero((t>=0)&(t<=1)&(u>=0)&(u<=1)):
                        k=cand[j];pair=(int(ss[l]),int(ss[k]))
                        if pair in seen:continue
                        seen.add(pair)
                        def valid(i,f):
                            s=start[i];return chain[s]+f*(chain[s+1]-chain[s])>=base[own[i]] and p['floor_m'][s]+f*(p['floor_m'][s+1]-p['floor_m'][s])<stages[own[i]]
                        if not valid(l,t[j]) or not valid(k,u[j]):continue
                        y,x=a[l]+v*t[j];lat,lon=tf.latlon(y,x)
                        r=dict(slots=[int(own[l]),int(own[k])],names=[str(p['feature_id'][own[i]]) for i in (l,k)],stages=[float(stages[own[i]]) for i in (l,k)],yx=[float(y),float(x)],lat_lon=[float(lat),float(lon)])
                        pairs.append(r);key=tuple(r['slots']);witnesses.setdefault(key,r)
    out.mkdir(exist_ok=True,parents=True)
    (out/'CROSSINGS.json').write_text(json.dumps(dict(source=src.name,count=len(pairs),source_pairs=len(witnesses),sites=list(witnesses.values())),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path);a,_=p.parse_known_args();main(a.out)
