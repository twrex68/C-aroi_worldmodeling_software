"""Audit incoming parent arrays from the two slow LP parcels for repeated nodes."""
import argparse
import os
from pathlib import Path
import sys
import time
import numpy as np
from world_model import network_first
from world_model.obligations import declared
from world_model.safe_io import load_json

ROUND=Path(__file__).resolve().parent
WEST=ROUND.parent/'la33'

def main(out,work):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    sys.path.insert(0,str(WEST))
    from carve import carve_task
    from location import POLICY,write
    cases=[]
    native=network_first._breach
    def checked(z,parent,fixed,pits):
        trial=z.copy()
        captures=[]
        for start in pits:
            node=int(start);seen={}
            while True:
                nxt=int(parent[node])
                if node in seen:
                    seq=list(seen)[seen[node]:]
                    captures.append(dict(start=int(start),length=len(seq),cycle=seq[:12]))
                    break
                seen[node]=len(seen)
                if fixed[node] or nxt<0 or trial[nxt]<trial[node] or fixed[nxt]:break
                trial[nxt]=np.nextafter(trial[node],np.float32(-np.inf))
                node=nxt
        result=native(z,parent,fixed,pits)
        assert result[1]>=len(captures)
        if captures:cases[-1]['cycles'].extend(captures)
        return result
    network_first._breach=checked
    store=Path(load_json(POLICY)['destination'])
    sites=load_json(WEST/'survey_r1/out/CONTACTS.json')['contacts']
    for name in ['front-W-1393-2968-2971','front-W-3421-5930-5933','front-W-5778-5009-5012']:
        site=next(r for r in sites if r['id']==name)
        declared.require_inside('lp',site['owner'],root=root)
        desc=dict(id=name,cycles=[]);cases.append(desc);start=time.monotonic()
        result=carve_task((site,work,store));desc.update(seconds=time.monotonic()-start,result=result)
        write(out/'CYCLES.json',dict(cases=cases))
    assert any(r['cycles'] for r in cases)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('work','out'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args()
    for f in (a.work,a.out):f.mkdir(exist_ok=True,parents=True)
    try:main(a.out,a.work)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
