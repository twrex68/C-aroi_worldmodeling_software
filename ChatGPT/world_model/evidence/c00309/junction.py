"""One inherited canyon construction. Branch paths are material-cost drainage trees.
They initialize rock geometry only. The transient solver recomputes its own receivers.
"""
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from numba import njit
from world_model import terrain_inherited as inherited


def graph(cost):
    h,w=cost.shape
    ids=np.arange(h*w,dtype=np.int32).reshape(h,w)
    rows=[]; cols=[]; weights=[]
    for dy,dx in [(0,1),(1,0),(1,1),(1,-1)]:
        a=np.s_[0:h-dy,max(0,-dx):min(w,w-dx)]
        b=np.s_[dy:h,max(0,dx):min(w,w+dx)]
        u,v=ids[a].ravel(),ids[b].ravel()
        weight=(cost[a]+cost[b]).ravel()*25*np.hypot(dx,dy)
        rows.extend([u,v]);cols.extend([v,u]);weights.extend([weight,weight])
    return np.concatenate(rows),np.concatenate(cols),np.concatenate(weights)


@njit
def accumulate(order,receiver):
    area=np.ones(receiver.size)
    for i in order[::-1]:
        r=receiver[i]
        if r>=0: area[r]+=area[i]
    return area*.0025  # square kilometres at 50 m


@njit
def channel_profile(order,rec,area,seedfloor,width):
    floor=seedfloor.copy()
    for i in order:
        r=rec[i]
        if r>=0:
            ds=50*np.hypot(i//width-r//width,i%width-r%width)
            floor[i]=floor[r]+ds*min(.34,.11*max(.10,area[i])**(-.42))
    return floor


def construct(x,y,raw,legacy,fixed,out):
    corridor=legacy['principal_corridor_mask']
    parent=legacy['bedrock']
    cap=raw['bedrock']
    strength=gaussian_filter(np.log(raw['strength']),12)
    u=np.clip((strength+.45)/.90,0,1)
    scale=2**(2*u*u*(3-2*u)-1)
    dist,base,_,_=inherited._arrival(x,y,raw['strength'],'canyon_mesa')
    primary=inherited._canyon_height(dist*scale,base,raw)
    primary=np.minimum(primary,cap)
    # The existing belt and joint resistance selects connected upland flow paths.
    # The inherited principal courses are the sources of the outward distance solve.
    cost=np.exp(1.8*gaussian_filter(np.log(raw['strength']),5))
    a,b,w=graph(cost)
    n=x.size
    g=coo_matrix((w,(a,b)),shape=(n,n)).tocsr()
    travel,rec,_=dijkstra(g,indices=np.flatnonzero(corridor),min_only=True,return_predecessors=True)
    order=np.argsort(travel)
    area=accumulate(order,rec)
    zstream=channel_profile(order,rec,area,base.ravel(),x.shape[1]).reshape(x.shape)
    area=area.reshape(x.shape)
    # Integrate the surviving side floors into the main banks by propagating
    # their elevations outward with a local uphill grade. Small heads fade
    # continuously into the uncut parent and never become fixed channels.
    channel=(area>=.30)&(~corridor)
    head=np.clip((area-.30)/1.1,0,1);head=head*head*(3-2*head)
    bed_at_node=primary+head*(np.minimum(primary,zstream)-primary)
    src=np.flatnonzero(channel)
    a,b,w=graph(np.clip(.49*scale*raw['strength']**.12,.18,1.22))
    datum=min(0.,float(bed_at_node.min())-1)
    g=coo_matrix((np.r_[w,bed_at_node.ravel()[src]-datum],(np.r_[a,np.full(src.size,n)],np.r_[b,src])),shape=(n+1,n+1)).tocsr()
    bank=dijkstra(g,indices=n)[:n].reshape(x.shape)+datum
    combined=np.minimum(primary,bank)
    # Feather only at protected samples and external boundaries. No change in
    # the course, collar, low-relief receiving plain or overlying soil stock.
    t=np.clip(distance_transform_edt(~fixed)/8,0,1)
    relief=np.clip((cap-base-30.)/140.,0,1)
    mix=t*t*(3-2*t)*relief*relief*(3-2*relief)
    bed=parent+mix*(combined-parent)
    np.testing.assert_array_equal(bed[fixed],parent[fixed])
    assert np.isfinite(bed).all()
    np.savez_compressed(out/'JUNCTION.npz',scale=scale,area_km2=area,receiver=rec.reshape(x.shape),
                        corridor=corridor,primary=primary,source_bed=parent,cap=cap,
                        changed_by_branch_m=mix*(primary-combined))
    return bed
