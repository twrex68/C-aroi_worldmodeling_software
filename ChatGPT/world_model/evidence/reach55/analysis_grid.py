"""Recompute all links on the joined grid before applying any view mask."""
import numpy as np
from world_model.evidence.e024rake47.check import route
from world_model.evidence.e024rake47.trace_network import count


def inspect(h,water,edge,pad):
    w=h.shape[1]
    frame=np.zeros_like(water)
    frame[pad:pad+801,pad:pad+801]=True
    seeds=(water|edge).ravel()
    rec=route(h).ravel()
    rec[seeds]=np.flatnonzero(seeds)
    area,n=count(rec,np.ones(h.size,bool),seeds)
    assert n==h.size and area[seeds].sum()==h.size
    assert (h.ravel()[~seeds]>h.ravel()[rec[~seeds]]).all()
    end=rec.copy()
    for _ in range(h.size.bit_length()):end=end[end]
    assert seeds[end].all()
    reaches=water.ravel()[end]
    src=np.flatnonzero((area>=400)&~seeds)
    dst=rec[src]
    view=frame.ravel()
    mapped=np.zeros(h.size,bool)
    mapped[src]=True
    links=dict(zip(src.tolist(),dst.tolist()))
    runs=[]
    maximum=visible_max=0.
    for i,j in links.items():
        delta=j-i
        if links.get(i-delta)==i:continue
        u=i
        steps=visible=0
        while links.get(u)==u+delta:
            steps+=1
            visible+=int(view[u] and view[u+delta])
            u+=delta
        length=50*float(np.hypot(i//w-j//w,i%w-j%w))
        maximum=max(maximum,steps*length)
        visible_max=max(visible_max,visible*length)
        if steps*length>=1000:
            runs.append(dict(start=[i//w-pad,i%w-pad],end=[u//w-pad,u%w-pad],length_m=steps*length,
                             visible_m=visible*length,river=bool(reaches[i])))
    runs.sort(key=lambda r:-r['length_m'])
    shown=[r for r in runs if r['visible_m']>=1000]
    intersects=[r for r in runs if r['visible_m']>0]
    s=dict(connected=int(n),links=len(src),visible_links=int(view[src].sum()),
           incoming=int((~view[src]&view[dst]).sum()),outgoing=int((view[src]&~view[dst]).sum()),
           full_runs=len(runs),max_m=maximum,touching=len(intersects),
           visible_runs=len(shown),visible_to_river=sum(r['river'] for r in shown),
           longest_visible_m=visible_max,
           river_mouths=len(np.unique(dst[water.ravel()[dst]])),
           area_in_frame_to_river_km2=float((reaches&view).sum()*.0025),
           relief_m=float(np.ptp(np.percentile(h[frame],[5,95]))))
    return s,runs,mapped.reshape(h.shape),reaches.reshape(h.shape),src,dst,area[src]
