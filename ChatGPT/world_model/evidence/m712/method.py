"""One Landlab implicit stream-power step with fixed native flow directions."""
import numpy as np
from time import perf_counter
from landlab import RasterModelGrid
from landlab.components import FastscapeEroder
from landlab.components.flow_accum.flow_accum_bw import flow_accumulation

def compare(s,ns,ew,widths,locked,out,save):
    t=perf_counter()
    z=s['retained']
    H,W=z.shape
    grid=RasterModelGrid((H,W),xy_spacing=(ew,ns))
    ids=np.arange(z.size).reshape(z.shape)
    u=ids[1:-1,1:-1].ravel()
    code=s['codes'].ravel()[u]
    shifts=np.array([0,-W,W,-1,1,-W-1,-W+1,W-1,W+1])
    rec=ids.flatten()
    rec[u]+=shifts[code]
    assert np.all(z.flat[u]>z.flat[rec[u]])
    links=np.full(z.size,-1,int)
    a,b=grid.nodes_at_d8.T
    edges=np.arange(len(a))
    for x,y in [(a,b),(b,a)]:
        active=rec[x]==y
        links[x[active]]=edges[active]
    assert np.all(links[u]>=0)
    area,_,order=flow_accumulation(rec,node_cell_area=np.broadcast_to(widths[:,None]*ns,z.shape).flatten())
    for key,field in [('topographic__elevation',z.flatten()),('drainage_area',area),
        ('flow__receiver_node',rec),('flow__upstream_node_order',order),('flow__link_to_receiver_node',links)]:
        grid.add_field(key,field,at='node')
    # Dimensionless exposure K*dt = 0.01. No calibrated geological duration.
    K=np.where(locked.ravel(),0.,.001)
    method=FastscapeEroder(grid,K_sp=K,m_sp=.5,n_sp=1.)
    t1=perf_counter()
    method.run_one_step(10.)
    raw=grid.at_node['topographic__elevation'].copy().reshape(z.shape)
    t2=perf_counter()
    assert (raw<=z+1e-9).all()
    # Protect every original steepest descent. Share each slope margin
    # between lowering its donor and lowering a competing neighbour.
    flat=z.ravel()
    dy,dx=np.divmod(rec[u],W)
    y,x=np.divmod(u,W)
    dist=np.hypot((dy-y)*ns,(dx-x)*(widths[dy]+widths[y])*.5)
    slope=(flat[u]-flat[rec[u]])/dist
    cut=np.maximum(0.,flat-raw.ravel())
    cut[locked.ravel()]=0.
    cut[u]=np.minimum(cut[u],.95*dist*slope)
    for shift in shifts[1:]:
        v=u+shift
        r,c=np.divmod(v,W)
        length=np.hypot((r-y)*ns,(c-x)*(widths[r]+widths[y])*.5)
        gap=np.maximum(0,slope-(flat[u]-flat[v])/length)
        gap[v==rec[u]]=np.inf
        cut[v]=np.minimum(cut[v],.49*gap*length)
        factor=1/dist-1/length
        bound=np.divide(.49*gap,factor,out=np.full_like(gap,np.inf),where=factor>0)
        cut[u]=np.minimum(cut[u],bound)
    final=z-cut.reshape(z.shape)
    t3=perf_counter()
    np.savez_compressed(out/'SURFACE.npz',**s,proposed=raw,final=final,area=area.reshape(z.shape),
        locked=locked,ns=ns,ew=ew,widths=widths,receivers=rec.reshape(z.shape))
    save('TIMING.json',dict(setup=t1-t,erode=t2-t1,guard=t3-t2,write=perf_counter()-t3))
