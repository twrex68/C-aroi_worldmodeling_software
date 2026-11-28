"""Check whether the signed hill-country runoff depends on the held LP-1 morphology."""

import os
from pathlib import Path

from numba import njit
import numpy as np

from world_model.evidence.ph37.carve import load_controls
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE=Path(__file__).resolve().parent
MOVES=np.array([[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[-1,1],[1,-1],[1,1]])


@njit
def reachable(p,z,code,allowed,index,lo,tid,tr,tc):
    n,h,w=z.shape; safe=np.zeros(z.shape,np.bool_);safe[tid,tr,tc]=True
    for f in np.argsort(z.ravel()):
        k=f//(h*w);r=f//w%h;c=f%w
        s=code[k,r,c]
        if not s or not allowed[k]:continue
        a,b=MOVES[s-1]; y=(r+a)//h+p[k,0]-lo[0]; x=(c+b)//w+p[k,1]-lo[1]
        j=index[y,x]
        if j>=0:safe[k,r,c]=safe[j,(r+a)%h,(c+b)%w]
    return safe


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination']);fields,_=load_controls(store)
    reports=[]
    for folder in ('route_r1','repair_r2','selective_r1'):
        proof=load_json(HERE/folder/'out/TERRAIN.json')
        data=store/proof['restart'];assert file_identity(data)==proof['identity']
        with np.load(data) as f:
            p=f['coords'];z=f['height'];code=f['codes'];signed=f['signed'];box=f['bbox']; tid=int(f['terminal_index']);tr,tc=map(int,f['terminal_rc'])
        declared.require_inside('lp',box.tolist(),root=root)
        loc=tuple((p-box[:2]).T); rough=fields['rough'][loc]==1
        lo=p.min(axis=0)-1; hi=p.max(axis=0)+2
        index=np.full(hi-lo,-1,np.int32);index[tuple((p-lo).T)]=np.arange(len(p),dtype=np.int32)
        reaches=reachable(p,z,code,~rough,index,lo,tid,tr,tc)
        blocks={}
        for q in (58,59):
            native=signed==q; usable=int(reaches[native].sum()); count=int(reaches[native].size)
            blocks[f'19/{q}']=dict(signed_fine_samples=count,independent_of_held_rough_country=usable,rough_country_route=count-usable)
        reports.append(dict(restart_release=proof['release'],trial=folder,blocks=blocks))
    write(args.out/'SIGNED_ROUTES.json',dict(status='DIAGNOSED',reports=reports))


if __name__=='__main__':dispatch(main)
