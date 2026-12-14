"""Read back sustained alignment, allowing small zigzags on the saved bed."""
import numpy as np
from numba import njit


@njit
def lengths(links, allowed, normals, pitch, width):
    # Extend until no tested bearing can span all the points inside a
    # strip of the specified width. Do not cross an excluded sample.
    result = np.zeros(links.shape)
    for y,x in zip(*np.nonzero(allowed & (links>=0))):
        lo = np.zeros(len(normals))
        hi = np.zeros(len(normals))
        active = np.arange(len(normals))
        n = len(active)
        i,j = y,x
        while links[i,j]>=0:
            k,l = divmod(links[i,j],links.shape[1])
            if not allowed[k,l]:
                break
            left = 0
            for r in range(n):
                u = active[r]
                v = ((k-y)*normals[u,0]+(l-x)*normals[u,1])*pitch
                hi[u] = max(hi[u],v)
                lo[u] = min(lo[u],v)
                if hi[u]-lo[u] <= width+1.e-6:
                    active[left] = u
                    left += 1
            if not left:
                break
            n = left
            result[y,x] += pitch*np.hypot(k-i,l-j)
            i,j = k,l
    return result


def inspect(d):
    shape = d['ground'].shape
    y,x = d['origin']
    w = d['watershed'].shape[1]
    links = np.full(shape,-1,dtype=int)
    for i,j in zip(d['donors'],d['receivers']):
        r,c = divmod(i,w)
        a,b = divmod(j,w)
        if min(r-y,c-x,a-y,b-x)>=0 and max(r-y,a-y)<shape[0] and max(c-x,b-x)<shape[1]:
            links[r-y,c-x]=(a-y)*shape[1]+b-x
    angles = np.deg2rad(np.arange(180))
    normals = np.column_stack((np.cos(angles),np.sin(angles)))
    answer = {}
    for label,mask in [('editable',d['mobile']),('fixed',~d['mobile'])]:
        dist = lengths(links,mask,normals,50.,200.)
        highlight = np.zeros(shape,dtype=bool)
        for y,x in zip(*np.nonzero(dist>=2000.)):
            budget = dist[y,x]
            while budget>1.e-6:
                highlight[y,x] = True
                a,b = divmod(links[y,x],shape[1])
                budget -= np.hypot(a-y,b-x)*50.
                y,x = a,b
        longest = np.unravel_index(dist.argmax(),shape)
        answer[label] = dict(pixels=np.flatnonzero(highlight).tolist(),max_m=float(dist.max()),start=list(map(int,longest)),
                             starts_2km=int((dist>=2000).sum()),starts_4km=int((dist>=4000).sum()))
    return answer


def compare(D,save,digest):
    from transfer import source, BUILD
    result = {}
    with source(D,digest) as old, np.load(D/BUILD/'out/SURFACE.npz') as new:
        for name in ('rolling','level'):
            result[name]={}
            for label,data in [('prior',old),('final',new)]:
                d={k[len(name)+1:]:data[k] for k in data if k.startswith(name+'_')}
                d['mobile']=new[name+'_mobile']
                result[name][label]=inspect(d)
    save('CORRIDORS.json',result)
