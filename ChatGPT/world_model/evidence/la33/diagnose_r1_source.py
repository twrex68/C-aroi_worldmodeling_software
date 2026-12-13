"""Identify the stranded fixed donors on the two reproducible rim fixtures."""
import argparse
import heapq
from pathlib import Path
import numpy as np
from world_model.lp_plain_catchment import raw_receivers,OFFSETS
from relief import connect_fixed_depressions
from location import write

def read_case(h,w):
    yy,xx=np.mgrid[:h,:w]
    base=.001*xx+.00002*(yy-h//2)**2
    z=base.copy();z[h//2-5:h//2+6,-7:-2]+=.040
    z[h//2,-3]=base[h//2,-3]
    fixed=np.zeros_like(z,bool);fixed[[0,-1]]=True;fixed[:,[0,1,-2,-1]]=True
    recv=np.zeros_like(fixed);recv[:,0]=True
    opened,log=connect_fixed_depressions(z,base,fixed,recv,49.,np.full(h,49.))
    def flood(eps):
        pts=[(float(opened[y,x]),int(y),int(x)) for y,x in np.argwhere(recv)]
        heapq.heapify(pts)
        hit=recv.copy()
        changed=opened.copy()
        while pts:
            lev,y,x=heapq.heappop(pts)
            for v,u in OFFSETS:
                ry,rx=y+v,x+u
                if not(0<=ry<h and 0<=rx<w) or hit[ry,rx]:continue
                dest=lev+eps if eps else np.nextafter(lev,np.inf)
                if fixed[ry,rx] and opened[ry,rx]<dest:continue
                hit[ry,rx]=True;changed[ry,rx]=max(changed[ry,rx],dest)
                heapq.heappush(pts,(changed[ry,rx],ry,rx))
        missing=np.argwhere(~hit)
        return dict(missing=len(missing),first=missing[:6].tolist(),fixed_only=bool(fixed[~hit].all()),
                    locations=[[int(y),int(x),float(z[y,x]),float(opened[y,x]),float(opened[y,x-1])] for y,x in missing[:5]])
    # Strict reachability independent of the steepest routing choices, without raising a single height.
    q=list(map(tuple,np.argwhere(recv)));hit=recv.copy()
    while q:
        y,x=q.pop()
        for v,u in OFFSETS:
            ny,nx=y+v,x+u
            if 0<=ny<h and 0<=nx<w and not hit[ny,nx] and opened[ny,nx]>opened[y,x]:
                hit[ny,nx]=True;q.append((ny,nx))
    return dict(shape=[h,w],cut=log,flood_current=flood(.000002),flood_one_ulp=flood(0),
             raw_unreachable_fixed_points=np.argwhere(fixed&~hit)[:12].tolist(),raw_unreachable_fixed=int((fixed&~hit).sum()))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args,_=p.parse_known_args()
    args.out.mkdir(exist_ok=True,parents=True);write(args.out/'DIAGNOSIS.json',dict(cases=[read_case(81,97),read_case(151,173)]))
