"""Rotation-invariant irregular-mesh alternative to the failed raster solver.

Analytical experiments only. 40 m material samples evolve on an irregular
triangular graph and are evaluated onto the native 50 m delivery lattice.
No fine-source permission, geological rate, or LP water routing is inferred.
"""
import heapq
import numpy as np
from numba import njit
from scipy.spatial import Delaunay
from scipy.interpolate import LinearNDInterpolator, PchipInterpolator
from scipy.ndimage import distance_transform_edt
from world_model.evidence.qr91.structural import Frame, _lithology
from world_model.terrain_quality import require_reusable


def mesh(frame, seed):
    x0,y0=frame.origin_x_m,frame.origin_y_m
    extent=(frame.size-1)*50.
    n=int(np.ceil(extent/40.))+1
    axis=np.linspace(0.,extent,n)
    x,y=np.meshgrid(axis+x0,axis+y0)
    rng=np.random.default_rng(seed)
    boundary=np.zeros((n,n),bool)
    boundary[[0,-1],:]=True;boundary[:,[0,-1]]=True
    inside=~boundary
    x[inside]+=rng.uniform(-11.,11.,inside.sum())
    y[inside]+=rng.uniform(-11.,11.,inside.sum())
    points=np.column_stack((x.ravel(),y.ravel()))
    tri=Delaunay(points)
    indptr,indices=tri.vertex_neighbor_vertices
    v=points[tri.simplices]
    cell_area=np.abs((v[:,1,0]-v[:,0,0])*(v[:,2,1]-v[:,0,1])-
                     (v[:,1,1]-v[:,0,1])*(v[:,2,0]-v[:,0,0]))/2.
    area=np.zeros(len(points))
    for k in range(3):np.add.at(area,tri.simplices[:,k],cell_area/3.)
    return points,tri,indptr.astype(np.int64),indices.astype(np.int64),area,boundary.ravel()


def heterogeneity(x,y,seed,amplitude):
    # Broad, localized initial heterogeneity, without a handful of interfering
    # plane waves that print long repeated stripes on the growing valleys.
    rng=np.random.default_rng(seed)
    noise=np.zeros_like(x)
    for _ in range(240):
        cx,cy=rng.uniform(-30000.,30000.,2)
        scale=rng.uniform(400.,3300.)
        noise+=rng.normal()*np.exp(-((x-cx)**2+(y-cy)**2)/(2.*scale*scale))
    return amplitude*noise


def structure(family,x,y,seed):
    if family=='canyon_mesa':
        edge=1000.+1000.*np.sin(y/6100.)+430.*np.sin(y/2400.+.7)
        t=np.clip((edge-x+800.)/1700.,0.,1.)
        cap=t*t*(3.-2.*t)
        datum=1120.+.006*y+.003*x
        z=datum+950.*cap+heterogeneity(x,y,seed,6.)
        path=PchipInterpolator([-30000.,-10000.,-4000.,2000.,9000.,30000.],
                               [2000.,4100.,2400.,3100.,-2200.,-4500.])
        distance=np.abs(y-path(x))/np.sqrt(1.+path.derivative()(x)**2)
        floor=1480.-.018*(x+12000.)
        z=np.minimum(z,floor+.65*np.maximum(distance-90.,0.))
        return z,np.zeros_like(z),1900.+.006*y+.003*x
    if family=='sharp_alpine':
        axis=-2300.+700.*np.sin(y/5100.)
        ridge=np.exp(-((x-axis)/4700.)**2)
        spur=.45*np.exp(-((x+6500.+.38*y)/2900.)**2)
        long=.73+.19*np.cos(y/4400.)+.08*np.cos(y/1700.+.5)
        u=(ridge+.35*spur)*long
        z=1300.+.012*y+2150.*np.minimum(u,1.15)+heterogeneity(x,y,seed,70.)
        return z,u,np.zeros_like(z)
    if family=='hill_plain':
        edge=1500.+900.*np.sin(y/7400.)
        t=np.clip((edge-x+4000.)/8000.,0.,1.)
        hills=t*t*(3.-2.*t)
        regional=640.+.0025*y-.0015*x
        return regional+155.*hills+heterogeneity(x,y,seed,24.)*hills,hills,np.zeros_like(x)
    raise ValueError('Unknown structural family')


@njit
def routing(points,indptr,indices,cell_area,boundary,z):
    n=len(z)
    seen=np.zeros(n,np.uint8);level=z.copy();order=np.empty(n,np.int64)
    heap=[(0.,np.int64(0))];heap.pop()
    for i in range(n):
        if boundary[i]:
            seen[i]=1;heapq.heappush(heap,(level[i],np.int64(i)))
    k=0
    while heap:
        value,i=heapq.heappop(heap);order[k]=i;k+=1
        for edge in range(indptr[i],indptr[i+1]):
            j=indices[edge]
            if seen[j]:continue
            seen[j]=1
            if level[j]<=value:level[j]=np.nextafter(value,np.inf)
            heapq.heappush(heap,(level[j],np.int64(j)))
    weights=np.zeros(len(indices),np.float64)
    lengths=np.empty(len(indices),np.float64)
    for i in range(n):
        total=0.
        for edge in range(indptr[i],indptr[i+1]):
            j=indices[edge]
            lengths[edge]=np.sqrt((points[i,0]-points[j,0])**2+(points[i,1]-points[j,1])**2)
            if boundary[i]:continue
            slope=max(0.,(level[i]-level[j])/lengths[edge])
            weights[edge]=slope**1.1
            total+=weights[edge]
        if total:
            for edge in range(indptr[i],indptr[i+1]):weights[edge]/=total
    area=cell_area.copy()
    for k in range(n-1,-1,-1):
        i=order[k]
        for edge in range(indptr[i],indptr[i+1]):
            area[indices[edge]]+=area[i]*weights[edge]
    return order,weights,lengths,area


@njit
def step_surface(z,indptr,indices,order,weights,lengths,area,mobility,uplift,dt):
    out=z.copy()
    for k in range(len(order)):
        i=order[k];coefficient=0.;rhs=0.
        for edge in range(indptr[i],indptr[i+1]):
            if weights[edge]<=0.:continue
            j=indices[edge]
            c=dt*mobility[i]*np.sqrt(area[i])*weights[edge]/lengths[edge]
            coefficient+=c;rhs+=c*out[j]
        if coefficient:
            top=z[i]+dt*uplift[i]
            out[i]=min(top,(top+rhs)/(1.+coefficient))
    return out


@njit
def transport(z,indptr,indices,lengths,cell_area,boundary,strength):
    out=z.copy()
    mean_area=np.mean(cell_area)
    for i in range(len(z)):
        if boundary[i]:continue
        total=0.
        for edge in range(indptr[i],indptr[i+1]):
            j=indices[edge]
            total+=(z[j]-z[i])*(40./lengths[edge])**2
        out[i]+=strength*mean_area/cell_area[i]*total
    return out


@njit
def distance_envelope_1d(f,c):
    """Exact lower envelope f[j] + c*(i-j)^2, not nearest-channel height."""
    n=len(f);v=np.empty(n,np.int64);z=np.empty(n+1,np.float64)
    k=0;v[0]=0;z[0]=-np.inf;z[1]=np.inf
    for q in range(1,n):
        s=((f[q]+c*q*q)-(f[v[k]]+c*v[k]*v[k]))/(2.*c*(q-v[k]))
        while s<=z[k] and k>0:
            k-=1
            s=((f[q]+c*q*q)-(f[v[k]]+c*v[k]*v[k]))/(2.*c*(q-v[k]))
        k+=1;v[k]=q;z[k]=s;z[k+1]=np.inf
    out=np.empty(n);k=0
    for q in range(n):
        while z[k+1]<q:k+=1
        out[q]=c*(q-v[k])**2+f[v[k]]
    return out


def troughs(height,area):
    # Explicit experiment: only major connected drainage, with a continuous
    # minimum of longitudinal stages instead of nearest-point Voronoi seams.
    channel=area>7.e6
    if not channel.any():return height.copy()
    seeds=np.where(channel,height-55.,1.e12)
    coefficient=55.*(50./260.)**2
    temp=np.empty_like(height)
    for row in range(height.shape[0]):temp[row]=distance_envelope_1d(seeds[row],coefficient)
    trough=np.empty_like(height)
    for col in range(height.shape[1]):trough[:,col]=distance_envelope_1d(temp[:,col],coefficient)
    return np.maximum(height-400.,np.minimum(height,trough))


def evolve_mesh(family,frame,seed,*,steps=120,structural_effect=True):
    quality=dict(schema='terrain-quality-state-v1',origins=[dict(run_id='qr91-mesh-analytical')],
                 morphology_state='development')
    require_reusable(quality,'development_input')
    points,tri,indptr,indices,cell_area,boundary=mesh(frame,seed)
    initial,uplift,layers=structure(family,points[:,0],points[:,1],seed)
    z=initial.copy()
    for step in range(steps):
        order,weights,lengths,area=routing(points,indptr,indices,cell_area,boundary,z)
        if family=='canyon_mesa':
            mobility=_lithology(z,layers,structural_effect);u=np.zeros_like(z);dt=300.;diffuse=.009
        elif family=='sharp_alpine':
            mobility=np.full_like(z,.00012);u=.0018*uplift;dt=300.;diffuse=.008
        else:
            mobility=np.full_like(z,.00013);u=.000015*uplift;dt=100.;diffuse=.025
        z=step_surface(z,indptr,indices,order,weights,lengths,area,mobility,u,dt)
        z=transport(z,indptr,indices,lengths,cell_area,boundary,diffuse)
    x,y=frame.coordinates()
    def sample(values):return np.asarray(LinearNDInterpolator(tri,values)(x,y))
    height=sample(z);area_grid=sample(area);before=height.copy()
    if family=='sharp_alpine' and structural_effect:height=troughs(height,area_grid)
    return dict(height=height,initial=sample(initial),pre_overprint=before,area_m2=area_grid,
                quality=quality,mesh_nodes=len(z),mesh_spacing_m=40.,terminal_area_m2=float(area[boundary].sum()),
                domain_area_m2=float(cell_area.sum()))
