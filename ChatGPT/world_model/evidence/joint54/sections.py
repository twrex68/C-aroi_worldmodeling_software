"""Cross-sections at fixed headwater stations, in physical metres."""
import numpy as np
from scipy.ndimage import map_coordinates
from world_model.evidence.e024rake47.trace_network import count


def sections(h,rec,seeds,pad,geometry=False):
    links=rec.ravel().copy()
    links[seeds.ravel()]=np.flatnonzero(seeds)
    area,n=count(links,np.ones(h.size,bool),seeds.ravel())
    assert n==h.size
    # 50 m cells. Trace 150-212 m in each direction to estimate tangent.
    src=np.flatnonzero((area>=64)&(area<400)&~seeds.ravel())
    donors=np.flatnonzero((area>=4)&~seeds.ravel())
    upstream=np.full(h.size,-1)
    ordered=donors[np.argsort(area[donors],kind='stable')]
    upstream[links[ordered]]=ordered
    a,b=src.copy(),src.copy()
    valid=np.ones(src.size,bool)
    for _ in range(3):
        a=upstream[a]
        b=links[b]
        valid&=(a>=0)&~seeds.ravel()[b]
    def point(i):return np.array(np.divmod(i,h.shape[1]))
    p=point(src)
    dy,dx=point(b)-point(a)
    length=np.hypot(dy,dx)
    normal=np.array([dx,-dy])/np.maximum(1.,length)
    valid&=(length>0)&(p>=pad+6).all(axis=0)&(p<pad+795).all(axis=0)
    walls=[]
    for sign in (-1,1):
        z=np.mean([map_coordinates(h,p+sign*k*normal,order=1,mode='nearest')
                   for k in (3.,4.,5.)],axis=0)
        walls.append(z-h.ravel()[src])
    lower=np.minimum(*walls)
    if geometry:return links,src,p,normal,valid,lower
    rise=np.mean(walls,axis=0)
    def metrics(m):
        return dict(n=int(m.sum()),mean_side_m=float(np.median(rise[m])),
                    low_side_m=float(np.median(lower[m])),
                    both_rise_pct=float(np.mean(lower[m]>0)*100))
    return dict(all=metrics(valid),southeast=metrics(valid&(p>pad+400).all(axis=0)))

def continuity(h,rec,seeds,pad,image):
    links,src,p,normal,valid,lower=sections(h,rec,seeds,pad,geometry=True)
    sides=[np.mean([map_coordinates(image,p-pad+sign*k*normal,order=1,mode='nearest')
                    for k in (3.,4.,5.)],axis=0) for sign in (-1,1)]
    contrast=np.abs(sides[0]-sides[1])
    quadrant=2*(p[0]>pad+400).astype(int)+(p[1]>pad+400)
    window=valid
    index=np.full(h.size,-1)
    index[src]=np.arange(len(src))
    at=np.arange(len(src))
    eligible=window.copy()
    track=np.where(lower>0,contrast,0.)
    minimum=track.copy()
    for _ in range(5):
        at=index[links[src[at]]]
        eligible &= (at>=0)&window[at]&(quadrant[at]==quadrant)
        minimum=np.minimum(minimum,track[at])
    def tally(m):
        return dict(n=int(m.sum()),counts={str(k):int((minimum[m]>=k).sum()) for k in (1,2,3)})
    regions={key:tally(eligible&(quadrant==j)) for j,key in enumerate(('NW','NE','SW','SE'))}
    return dict(**regions['SE'],regions=regions)

def breaks(h, rec, seeds, pad):
    _, _, p, normal, valid, lower = sections(h, rec, seeds, pad, geometry=True)
    # Difference of grades over adjacent 100 m intervals. Evaluate both
    # walls at identical stations, including the weak or inverted ones.
    walls = []
    for sign in (-1, 1):
        a, b, c = [map_coordinates(h, p + sign*k*normal, order=1, mode='nearest')
                   for k in (1., 3., 5.)]
        walls.append((b-a)-(c-b))
    def describe(mask):
        return dict(n=int(mask.sum()), median_grade_change_pct=float(np.median(np.array(walls)[:,mask])),
                    both_break_pct=float(100*np.mean((np.minimum(*walls)[mask]>0)&(lower[mask]>0))))
    return dict(all=describe(valid), southeast=describe(valid&(p>pad+400).all(axis=0)))
