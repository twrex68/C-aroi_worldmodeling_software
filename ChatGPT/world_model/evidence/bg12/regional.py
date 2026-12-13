"""Drain a 400 m regional grid. Coordinates increase north and east."""
import heapq
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt
from landlab import RasterModelGrid,NodeStatus
from landlab.components import FlowDirectorD8
from landlab.components.flow_accum.flow_accum_bw import flow_accumulation

R=10512070.
M=R*np.pi/180
step=400.

def solve(p,z,t,r,c,chart,shift):
    lat,lon,dy,dx=chart
    n,h,w=z.shape
    origin_lat=lat-(p[t,0]*h+r+.5-h/2)*dy
    origin_lon=lon+(p[t,1]*w+c+.5-w/2)*dx
    mean_lat=lat-p[:,0].mean()*h*dy
    # Local equirectangular coordinates with the exact inherited point at (0,0).
    x=(p[:,1,None]*w+np.arange(w)-p[t,1]*w-c)*dx*M*np.cos(np.radians(mean_lat))
    y=(p[t,0]*h+r-p[:,0,None]*h-np.arange(h))*dy*M
    ix=np.floor((x-shift)/step+.5).astype('i4')
    iy=np.floor((y-shift)/step+.5).astype('i4')
    west,south=int(ix.min()-3),int(iy.min()-3)
    ix-=west
    iy-=south
    W,H=int(ix.max()+4),int(iy.max()+4)
    cell=np.zeros(H*W)
    floor=np.full_like(cell,np.inf)
    for j in range(0,n,256):
        b=slice(j,j+256)
        pos=iy[b,:,None]*W+ix[b,None,:]
        heights=z[b]
        latitudes=origin_lat+y[b]/M
        areas=M*M*dx*dy*np.cos(np.deg2rad(latitudes))
        valid=np.isfinite(heights)
        if j<=t<j+256:valid[t-j]=False
        ids=pos[valid]
        np.add.at(cell,ids,np.broadcast_to(areas[:,:,None],valid.shape)[valid])
        np.minimum.at(floor,ids,heights[valid])
    root=int(iy[t,r]*W+ix[t,c])
    floor[root]=z[t,r,c]
    active=np.isfinite(floor)
    # Priority flood, seeded only at the inherited crossing. This internal
    # scalar is discarded and is never exported as a bed or stage.
    level=np.full_like(cell,np.nan)
    level[root]=floor[root]
    queue=[(level[root],root)]
    offsets=(-W-1,-W,-W+1,-1,1,W-1,W,W+1)
    while queue:
        a,i=heapq.heappop(queue)
        for d in offsets:
            k=i+d
            if active[k] and np.isnan(level[k]):
                level[k]=max(a+1e-6,floor[k])
                heapq.heappush(queue,(level[k],k))
    assert np.array_equal(np.isfinite(level),active)
    grid=RasterModelGrid((H,W),xy_spacing=step)
    grid.status_at_node[~active]=NodeStatus.CLOSED
    grid.status_at_node[root]=NodeStatus.FIXED_VALUE
    grid.add_field('topographic__elevation',np.where(active,level,level[active].max()+100),at='node')
    FlowDirectorD8(grid).run_one_step()
    rec=np.asarray(grid.at_node['flow__receiver_node']).copy()
    ids=np.flatnonzero(active)
    assert np.all(active[rec[ids]]) and np.array_equal(ids[rec[ids]==ids],[root])
    assert np.all(level[rec[ids[ids!=root]]]<level[ids[ids!=root]])
    acc,_,_=flow_accumulation(rec,node_cell_area=cell)
    assert abs(acc[root]/1e6-24443.2970945663)<1e-5
    mask=active.reshape(H,W)
    support=gaussian_filter(mask.astype(float),2,mode='constant')
    order=np.log1p(acc/1e6)/np.log1p(acc[root]/1e6)
    strength=gaussian_filter((order*active).reshape(H,W),2,mode='constant')/np.maximum(support,1e-12)
    strength[support<.001]=0
    trunk=mask&(acc.reshape(H,W)>=1e8)
    proximity=np.exp(-.5*(distance_transform_edt(~trunk)*step/1200)**2)
    fields=dict(basin_weight=support,relative_flow=strength,corridor_weight=proximity*support)
    frame=dict(shape=[H,W],south_m=south*step+shift,west_m=west*step+shift,pitch_m=step,
               origin_lat_deg=origin_lat,origin_lon_deg=origin_lon,standard_parallel_deg=mean_lat,
               metres_per_degree=M,outlet_index=root)
    evidence=dict(active=active,receiver=rec,area_m2=cell,contributing_m2=acc)
    stats=dict(nodes=len(ids),trunk=int(trunk.sum()),area_km2=acc[root]/1e6,
               raised_over_cm=int((level[ids]-floor[ids]>.01).sum()),max_raise_m=float((level[ids]-floor[ids]).max()))
    return fields,frame,evidence,stats
