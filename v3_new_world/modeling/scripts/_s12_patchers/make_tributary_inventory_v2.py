"""Extend the existing scratch inventory to select complete support by size.
REUSE CHECK: prior inventory already owns E4/route-v3 call and saved masks.
Its source point gives only ten cells; reuse destinations with every receiving
path node temporarily terminal to label upstream entry, then union full groups.
No new routing kernel, terrain change, empirical relief tuning or clipped basin.
"""
from pathlib import Path
import ast,hashlib

HERE=Path(__file__).resolve().parents[1]
SELECT=r'''
        original_recv=recv.copy()
        route=np.asarray(context['downhill_path'])[:,:2].astype(int)
        route_ids=route[:,0]*w+route[:,1]
        recv[route_ids]=-1
        order,acyclic=njit(cache=False)(R.kahn_order.py_func)(recv,np.ones(z.size,bool));assert acyclic
        dest=njit(cache=False)(R.destinations.py_func)(order,recv,seeds.ravel())
        lookup=np.full(z.size,-1,np.int16);lookup[route_ids]=np.arange(len(route_ids),dtype=np.int16)
        groups=lookup[dest];inside=np.flatnonzero(groups>=0);labels=groups[inside]
        ys,xs=np.divmod(inside,w);count=len(route_ids)
        ymin=np.full(count,h,int);xmin=np.full(count,w,int);ymax=np.full(count,-1,int);xmax=ymax.copy()
        np.minimum.at(ymin,labels,ys);np.minimum.at(xmin,labels,xs)
        np.maximum.at(ymax,labels,ys);np.maximum.at(xmax,labels,xs)
        ymin=np.minimum.accumulate(ymin);xmin=np.minimum.accumulate(xmin)
        ymax=np.maximum.accumulate(ymax);xmax=np.maximum.accumulate(xmax)
        sizes=np.cumsum(np.bincount(labels,minlength=count))
        candidates=[]
        for i,(ry,rx) in enumerate(route[:-1]):
            lt,ln=map(float,geom.latlon(ry,rx));hy,hx=[int(np.ceil(a.halo_km/s))+2 for s in geom.step_at(ry,rx)]
            ya,yb,xa,xb=ymin[i]-hy,ymax[i]+hy+1,xmin[i]-hx,xmax[i]+hx+1
            if min(ya,xa)<0 or yb>h or xb>w:continue
            la,lo=geom.latlon(np.array([ya-.5,yb-.5,ya-.5,yb-.5]),np.array([xa-.5,xa-.5,xb-.5,xb-.5]))
            ns=(la-lt)*S.M.KM_PER_DEG;ew=((lo-ln+180)%360-180)*S.M.KM_PER_DEG*np.cos(np.radians(lt))
            fine_count=int(np.ceil(np.ptp(ns)/.25)*np.ceil(np.ptp(ew)/.25))
            candidates.append({'route_index':i,'native_cells':int(sizes[i]),'fine_cells':fine_count})
        admitted=[r for r in candidates if r['fine_cells']<=3_000_000]
        assert admitted
        selection=max(admitted,key=lambda r:(r['native_cells'],r['route_index']))
        cy,cx=map(int,route[selection['route_index']]);cut=cy*w+cx
        downstream=int(original_recv[cut]);assert downstream>=0
        basin=((groups>=0)&(groups<=selection['route_index'])).reshape(h,w)
        assert int(basin.sum())==selection['native_cells']
        # Independent equality with a single cut and the existing destination kernel.
        original_recv[cut]=-1
        order,acyclic=njit(cache=False)(R.kahn_order.py_func)(original_recv,np.ones(z.size,bool));assert acyclic
        dest=njit(cache=False)(R.destinations.py_func)(order,original_recv,seeds.ravel())
        assert np.array_equal(basin,(dest==cut).reshape(h,w))
        del groups,lookup,original_recv
'''


def render():
    source=HERE/'_scratch/tributary_inventory_20261031.py'
    raw=source.read_bytes()
    # Parent retained verbatim in Git and source SHA carried by every receipt.
    expected='cd2fbed091943ebb774d3a1343ffbcf55868a27b971f6c99cf5ebfe552202965'
    if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('changed parent inventory')
    text=raw.decode('utf-8')
    start=text.index('        downstream=int(recv[cut]);')
    end=text.index('        box=[int(yy.min())',start)
    text=text[:start]+SELECT+'\n        yy,xx=np.nonzero(basin)\n'+text[end:]
    text=text.replace("path=np.array(context['downhill_path']);assert list(path[0,:2])==[cy,cx]",
                      "path=np.array(context['downhill_path'])[selection['route_index']:];assert list(path[0,:2])==[cy,cx]")
    text=text.replace("'downstream_context':context['downhill_path'],","'downstream_context':path.tolist(),'selection':selection,'candidate_sizes':candidates,")
    ast.parse(text)
    return text.encode('utf-8')


if __name__=='__main__':
    target=HERE/'_scratch/tributary_inventory_20261031_v2.py';raw=render()
    if target.exists():
        if target.read_bytes()!=raw:raise ValueError('preserve existing different inventory')
    else:
        with target.open('xb') as f:f.write(raw)
    print(target.name,hashlib.sha256(raw).hexdigest())
