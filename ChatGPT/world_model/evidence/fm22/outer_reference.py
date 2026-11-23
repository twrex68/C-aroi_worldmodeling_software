"""Screen the retained Sognefjorden analogue between two published station locations."""
from collections import deque
import heapq
import numpy as np
from scipy import ndimage
from mouth import RF,checked,output,save


def run(out):
    p=checked(RF/'etopo2022_windows_20260924_v1/norway_fjords.npz',
              '65f16461dd830804e59f6c8677749c40fd51ad4be729022daaad20522a9fb3d2')
    with np.load(p) as f:
        lat,lon=f['lat'],f['lon']
        rows=(lat>=60.90)&(lat<=61.18)
        cols=(lon>=4.77)&(lon<=5.50)
        depth=-f['z'][np.ix_(rows,cols)].astype(float)
        lat,lon=lat[rows],lon[cols]
    sites={'Brekke':[61+2.42/60,5+25.01/60],'Sognesjoen':[61+1/60+4/3600,4+50/60+4/3600]}
    start,end=[(int(np.argmin(abs(lat-la))),int(np.argmin(abs(lon-lo)))) for la,lo in sites.values()]
    assert depth[start]>0 and depth[end]>0
    # Deepest connected four-neighbor route, without prescribing a target depth.
    values=np.unique(depth[depth>0])
    lo,hi=0,len(values)
    while lo+1<hi:
        mid=(lo+hi)//2
        groups,_=ndimage.label(depth>=values[mid])
        if groups[start]!=0 and groups[start]==groups[end]:
            lo=mid
        else:
            hi=mid
    cutoff=values[lo]
    ok=depth>=cutoff
    prev={start:None}
    queue=deque([start])
    while queue:
        y,x=queue.popleft()
        if (y,x)==end:
            break
        for dy,dx in ((0,-1),(1,0),(-1,0),(0,1)):
            q=y+dy,x+dx
            if 0<=q[0]<len(lat) and 0<=q[1]<len(lon) and ok[q] and q not in prev:
                prev[q]=(y,x)
                queue.append(q)
    points=[]
    q=end
    while q is not None:
        points.append(q)
        q=prev[q]
    yy,xx=np.array(points[::-1]).T
    z=depth[yy,xx]
    assert z.min()==cutoff
    # Report if the search window truncates the witness route.
    on_boundary=(yy==0)|(xx==0)|(yy==len(lat)-1)|(xx==len(lon)-1)
    higher,_=ndimage.label(depth>cutoff)
    assert higher[start]==0 or higher[start]!=higher[end]
    save(out/'SOGNEFJORD.json',dict(sites_latlon=sites,window_s_n_w_e=[60.90,61.18,4.77,5.50],
        grid_step_deg=[float(abs(lat[1]-lat[0])),float(abs(lon[1]-lon[0]))],
        stations_depth_m=[float(z[0]),float(z[-1])],controlling_depth_m=float(cutoff),
        bottleneck_latlon=np.column_stack([lat[yy[z==cutoff]],lon[xx[z==cutoff]]]).tolist(),
        boundary_vertices=int(on_boundary.sum()),vertices=len(z),route_latlon_depth=np.column_stack([lat[yy],lon[xx],z]).tolist(),
        use='Coarse analogue screen. Use survey-source and datum metadata before numerical transfer.'))


if __name__=='__main__':
    run(output())
