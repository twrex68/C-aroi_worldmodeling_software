"""Inspect the signed station, width, orientation and physical bounds before the master profile build."""
import argparse
import gzip
import json
import os
from collections import Counter
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from cearoi_native_geom_v1 import NativeTransform
from world_model.safe_io import load_json

def main(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    f=Path('F:/LP-terrain')
    ix=load_json(f/'restart/fjords/s13/network.json')
    tr=NativeTransform.from_json(root/'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json')
    records={}; widths=[];lens=[];rates=[];lengths=[];keys=Counter();vcount=0;sta_counts=Counter()
    for ch in ix['chunks']:
        folder=f/f"drainage/fjords/s13/chunks/{ch['first']:06d}"
        with gzip.open(folder/'attributes.json.gz','rt',encoding='utf8') as stream:
            metadata=json.load(stream)
        with np.load(folder/'geometry.npz') as z:
            off=z['feature_offsets'];p=z['native_yx']
        lat,lon=tr.latlon(p[:,0],p[:,1])
        sy,sx=tr.step_km((lat[:-1]+lat[1:])*.5)
        d=np.hypot(np.diff(p[:,0])*sy,np.diff(p[:,1])*sx)
        metric=np.r_[0.,np.cumsum(d)]
        for i,r in enumerate(metadata):
            o=r['order']; a,b=off[i:i+2];k=o if r['r136_2c'].get('parent_id') else 'root_'+o
            records.setdefault(k,r)
            st=r.get('stations',[])
            keys[','.join(sorted(st[0])) if st else 'none']+=1
            sta_counts[f"{k}:{len(st)}"]+=1
            widths.append([min((v['width_km'] for v in st if 'width_km' in v),default=0),max((v['width_km'] for v in st if 'width_km' in v),default=0)])
            rates.append(r['r136_2c'].get('backgrade_rate_m_per_km',0))
            lens.append(metric[b-1]-metric[a]);lengths.append(b-a);vcount+=b-a
    out.mkdir(exist_ok=True,parents=True)
    stats=lambda a:[float(t) for t in np.percentile(a,[0,10,50,90,100])]
    data=dict(records=records,counts=dict(sta_counts),keys=keys,lengths_km=stats(lens),length_total_km=float(sum(lens)),vertices=int(vcount),
        zero_length=int(np.count_nonzero(np.array(lens)<1.e-7)),width_min_km=stats(np.array(widths)[:,0]),width_max_km=stats(np.array(widths)[:,1]),rates=stats(rates))
    (out/'PROBE.json').write_text(json.dumps(data,indent=2),encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path)
    args,_=p.parse_known_args();main(args.out)
