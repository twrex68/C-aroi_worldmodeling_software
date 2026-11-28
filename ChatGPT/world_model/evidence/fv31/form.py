"""Continuous valley margins, coupled bank and bed geometry, and tributary-incised bedrock."""
import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

PITCH=50.

def ease(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)

def noise(x,y,seed):
    """Smooth, coordinate-anchored lattice. A second crop samples the same bedrock."""
    i=np.floor(x).astype(np.int64);j=np.floor(y).astype(np.int64)
    u=ease(x-i);v=ease(y-j)
    def lattice(a,b):
        h=np.sin(a*127.1+b*311.7+seed*53.13)*43758.5453123
        return 2*(h-np.floor(h))-1
    return ((1-v)*((1-u)*lattice(i,j)+u*lattice(i+1,j))+
            v*((1-u)*lattice(i,j+1)+u*lattice(i+1,j+1)))

def fabric(x,y):
    # Two sets of discontinuities and a broader belt of varied rock resistance.
    a=.79*x+.61*y;b=-.61*x+.79*y
    warp=810*noise(x/6700,y/6400,71)+275*noise(x/2300,y/3000,9)
    belt=noise((a+warp)/5100,b/3700,13)
    joint=1080*noise(x/4400,y/4700,53)+320*noise(x/2310,y/1600,22)
    ribs=noise((a+.6*warp)/2370,(b+warp+joint)/890,32)
    slabs=noise((.45*x-.89*y+.72*joint)/1690,(.89*x+.45*y+.75*warp-.35*joint)/550,25)
    ledges=noise((a+warp)/1100,(b+.28*joint)/310,19)
    return belt,ribs,slabs,ledges

def fair_path(path,extra,role,start_shift):
    s=path[:,0]
    q=np.unique(np.r_[np.arange(s[0],s[-1],25.),s[-1],extra,s[0]])
    xy=np.column_stack([np.interp(q,s,path[:,j]) for j in (1,2)])
    out=[]
    # Extrapolate the endpoint tangent, so fairing cannot shorten an arm.
    for j in range(2):
        unif=np.arange(0.,s[-1]+25,25.)
        v=np.interp(unif,s,path[:,j+1])
        pad=150
        a=np.r_[v[0]-np.arange(pad,0,-1)*(v[1]-v[0]),v,v[-1]+np.arange(1,pad+1)*(v[-1]-v[-2])]
        filt=nd.gaussian_filter1d(a,35 if role<=4 else 18,mode='nearest')[pad:-pad]
        out.append(np.interp(q,unif,filt))
    out=np.column_stack(out)
    controls=np.unique(np.r_[s[0],extra,s[-1]])
    residual=np.column_stack([np.interp(controls,q,xy[:,k]-out[:,k]) for k in range(2)])
    residual[0]+=start_shift
    out+=PchipInterpolator(controls,residual,axis=0)(q)
    # Limit fairing inside the width of the marked corridor. Generated arms
    # can swing around resistant rock but still meet their assigned parent.
    if role<=4:
        delta=out-xy
        limit=np.minimum(265.,.14*np.interp(q,s,path[:,4]))
        out=xy+delta*np.minimum(1.,limit/np.maximum(1.e-9,np.linalg.norm(delta,axis=1)))[:,None]
    else:
        t=q/s[-1];chord=out[-1]-out[0];length=np.linalg.norm(chord)
        normal=np.array([-chord[1],chord[0]])/max(1.,length)
        field=noise((out[:,0]+.42*out[:,1])/3700.,(out[:,1]-.38*out[:,0])/2550.,47)
        out+=np.sin(np.pi*t)[:,None]**2*(np.minimum(700.,length*.19)*field[:,None])*normal
    return np.column_stack([q,out,np.interp(q,s,path[:,3]),np.interp(q,s,path[:,4])])

def network_surface(x,y,paths,features):
    pts=np.stack((x,y),axis=-1);shape=x.shape
    bank=np.full(shape,-5.e4);floor=np.zeros(shape);weights=np.zeros(shape)
    axis_distance=np.full(shape,1e5);strong=np.zeros(shape)
    belt,ribs,slabs,ledges=fabric(x,y)
    # Rock noses can influence two banks at once across an interfluve.
    displacement=310*belt+142*ribs+63*slabs+22*ledges
    # Resistant headlands and preferentially eroded recesses vary in length and orientation.
    warp=1120*noise(x/4100,y/5600,49)
    recess=noise((.76*x+.65*y+warp)/1480.,(-.65*x+.76*y-.4*warp)/790.,81)
    recess=205*np.sign(recess)*abs(recess)**.83
    for record in features:
        name=str(record['i']);path=paths[name];role=record['role']
        xy=path[:,1:3];width=path[:,4];st=path[:,0]
        margin=width.max()*.75+1500
        sl=(x>=xy[:,0].min()-margin)&(x<=xy[:,0].max()+margin)&(y>=xy[:,1].min()-margin)&(y<=xy[:,1].max()+margin)
        if not sl.any():continue
        dist,k=cKDTree(xy).query(pts[sl])
        direction=np.gradient(xy,axis=0)
        direction/=np.maximum(np.linalg.norm(direction,axis=1)[:,None],1e-10)
        normal=np.column_stack([-direction[:,1],direction[:,0]])
        dp=pts[sl]-xy[k];side=np.sum(dp*normal[k],axis=1)
        along=np.sum(dp*direction[k],axis=1)
        u=st[k]/st[-1];phase=record['i']*.61803399
        radius=width[k]/2
        if role>=5:
            radius*=.85-.61*ease(u)
        # Unequal, smoothly varying wall retreat along each side of the ice stream.
        regional=noise(st[k]/3700,np.full_like(u,phase),11)
        local=noise(st[k]/1180,np.full_like(u,phase),27)
        sided=np.tanh(side/np.maximum(radius*.35,40))
        radius*=1.+(.13*regional+.055*local)*sided+.068*regional
        threshold=np.where(role>=5,.38,.75)
        radius=np.maximum(115.,radius+threshold*(displacement[sl]+recess[sl])+
                          (1.-threshold)*.64*recess[sl])
        longitudinal=np.where(k==0,np.maximum(-along,0.),np.where(k==len(st)-1,np.maximum(along,0.),0.))
        # Euclidean distance outside a bend prevents tangent-line wedges.
        tip=longitudinal/np.maximum(radius*(.7 if role<=4 else .85),60.)
        effective=np.sqrt(np.maximum(0.,dist**2-longitudinal**2)+(tip*radius)**2)
        sdf=radius-effective
        # Smooth union rounds the interfluve at a confluence without merging remote valleys.
        blend=185. if role<5 else 90.
        bank[sl]=np.logaddexp(bank[sl]/blend,sdf/blend)*blend
        spread=np.maximum(radius*1.8,480.)
        importance=np.exp(-.5*(dist/spread)**2)*(1. if role<5 else .27)
        z=-path[k,3]
        if role>=5:z*=1.-(.48+.12*regional)*ease(u)
        floor[sl]+=importance*z;weights[sl]+=importance
        if role<=4:
            axis_distance[sl]=np.minimum(axis_distance[sl],dist)
            strong[sl]=np.maximum(strong[sl],np.exp(-.5*(dist/np.maximum(110.,.12*radius))**2)*z)
    target=np.divide(floor,weights,out=np.zeros_like(floor),where=weights>1e-8)
    return bank,target,weights,axis_distance,strong

def distance(mask):
    return (nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask))*PITCH

def drainage(z,wet):
    """Variable contributing area concentrates gullies on the flanks, with talus at their foot."""
    h,w=z.shape
    best=np.zeros_like(z);idx=np.arange(h*w).reshape(h,w);donor=idx.copy()
    for dy,dx in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)):
        a=(slice(max(0,-dy),min(h,h-dy)),slice(max(0,-dx),min(w,w-dx)))
        b=(slice(max(0,dy),min(h,h+dy)),slice(max(0,dx),min(w,w+dx)))
        fall=(z[a]-z[b])/np.hypot(dy,dx)
        take=(fall>best[a])&~wet[a]
        best[a][take]=fall[take];donor[a][take]=idx[b][take]
    area=np.ones(z.size);r=donor.ravel()
    for i in np.argsort(z.ravel())[::-1]:
        if r[i]!=i:area[r[i]]+=area[i]
    return area.reshape(z.shape)

def joined_controls(plane,required):
    wet=plane>0.
    missing=np.argwhere(required&~wet)
    if not len(missing):return plane
    distance_cells,nearest=nd.distance_transform_edt(~wet,return_indices=True)
    assert distance_cells[required].max()*PITCH<1250.,'Inherited water lies outside the local shore corridor'
    channels=np.zeros_like(wet)
    for r,c in missing:
        ry,cx=nearest[:,r,c]
        count=1+max(abs(ry-r),abs(cx-c))
        rr=np.rint(np.linspace(r,ry,count)).astype(int)
        cc=np.rint(np.linspace(c,cx,count)).astype(int)
        channels[rr,cc]=True
    dist=nd.distance_transform_edt(~channels)*PITCH
    inlet=185.-dist
    graded=np.logaddexp(plane/105.,inlet/105.)*105.
    return nd.gaussian_filter(graded,1.25,mode='nearest')

def carve(x,y,bank,sea,target,weight,daxis,spine,upland,required=None):
    belt,ribs,slabs,edges=fabric(x,y)
    # The coarse map locates the outer water. Its sampled, stair-stepped boundary
    # has no geomorphic significance between actual geographic controls.
    sealine=sea+210*belt+95*ribs+48*slabs+22*edges
    plane=np.logaddexp(bank/210.,sealine/210.)*210.
    plane=nd.gaussian_filter(plane,3.2,mode='nearest')
    # Give the heads a continuous rock face at valley scale. Shallow-angle
    # banks keep their irregular traces as convex tips and deep notches retreat.
    local_distance=nd.gaussian_filter(distance(plane>0.),2.4,mode='nearest')
    headwall=nd.gaussian_filter(local_distance,10.8,mode='nearest')
    branch_scale=nd.gaussian_filter(local_distance,4.2,mode='nearest')
    detail=branch_scale-headwall
    # Preserve the short side valleys and vary how far the rock noses between them
    # resist retreat. A single smoothing scale erases plausible minor inlets.
    keep=np.where(detail>0.,.71+.15*ribs,.43+.18*belt)
    plane=headwall+keep*detail+.065*(local_distance-branch_scale)
    rock=85.*slabs+39.*edges+52.*ribs
    plane+=rock*np.exp(-.5*(plane/860.)**2)
    # A drawn tributary remains open to its parent even through a very narrow head.
    corridor=165.+52.*ribs+28.*belt-np.minimum(daxis,25000.)
    plane=np.logaddexp(plane/105.,corridor/105.)*105.
    # Small convergent valleys weather back the shore locally. The footprint
    # follows their actual contributing ground and the coarse rock structure.
    initial=plane>0.
    rise=np.maximum(0.,-plane)*(.27+.09*belt+.05*ribs)
    feed=drainage(np.where(initial,-.005,rise),initial)
    channels=np.clip(np.log1p(feed/35.),0.,5.)*np.exp(-.5*(np.minimum(0.,plane)/600.)**2)
    coves=nd.gaussian_filter(nd.maximum_filter(channels,size=7),4.9)
    plane+=22.*coves*np.exp(-.5*(plane/880.)**2)
    plane=nd.gaussian_filter(plane,2.,mode='nearest')
    wet=plane>0.
    # A hanging hollow outside the marine network has a dry valley floor.
    # Only a connected inlet or native marine water receives sea stage.
    groups,_=nd.label(wet)
    exits=np.unique(np.r_[groups[0],groups[-1],groups[:,0],groups[:,-1],groups[wet&(sea>500.)]])
    disconnected=wet&~np.isin(groups,exits[exits>0])
    if disconnected.any():
        plane[disconnected]=-np.maximum(.5,nd.distance_transform_edt(disconnected)[disconnected]*PITCH)
        wet=plane>0.
    if required is not None:
        plane=joined_controls(plane,required)
        wet=plane>0.
    sd=distance(wet)
    # Subcell zero from the continuous coast; preserve smooth gradients through the shore.
    sd=nd.gaussian_filter(sd,3.,mode='nearest')*.75+.25*sd
    offshore=np.maximum(0.,sd);inland=np.maximum(0.,-sd)
    # Individual basins, rock thresholds and smooth sediment-covered floors.
    # This local marine reference continues the inhabited fjord depth into its adjoining bay.
    open_depth=94.+19*belt+11*ribs+4*slabs+.0007*np.maximum(0,sealine)
    share=weight/(weight+.11)
    core=nd.gaussian_filter(share*target+(1-share)*open_depth,12.,mode='nearest')
    typical=nd.gaussian_filter(np.clip(np.maximum(bank,0.)+np.minimum(daxis,3000),350.,2600.),19.,mode='nearest')
    climb=1.-np.exp(-1.92*(offshore/np.maximum(300.,.86*typical))**1.22)
    # Ice from confluent valleys overdeepens a broad basin. Uneven rock thresholds
    # and benches on the way into it break up what would otherwise be a single plane.
    convergence=nd.gaussian_filter(weight,15.,mode='nearest')
    basin=19.*ease((convergence-.9)/1.95)
    fracture=750*noise(x/4600,y/5200,82)
    shoulder=noise((.66*x+.75*y+fracture)/2800.,(-.75*x+.66*y-.5*fracture)/1680.,44)
    threshold=16.*shoulder+9.*belt+4.2*ribs+1.6*slabs
    depth=(core+basin)*climb+ease(offshore/730.)*threshold
    axial=nd.gaussian_filter(spine,7.5,mode='nearest')
    depth+=.32*ease(offshore/650.)*np.maximum(0.,axial-depth)
    depth=.18*depth+.82*nd.gaussian_filter(depth,7.0,mode='nearest')
    # Upland ridges and spurs share a rock structure with the underwater walls.
    retreat=np.clip(.255+.15*belt+.093*ribs+.040*slabs,.13,.54)
    terrain=upland*(1-np.exp(-inland*retreat/np.maximum(upland,1.)))
    local=ease(inland/850.)
    relief=local*(139*belt+53*ribs+25*slabs+9*edges)
    terrain=terrain*(1.+.80*np.tanh(relief/np.maximum(30.,.8*terrain)))
    accumulation=drainage(np.where(wet,-depth,terrain),wet)
    drainage_depth=np.log1p(accumulation/8.)
    incision=nd.gaussian_filter(drainage_depth,1.7)*11.+nd.gaussian_filter(drainage_depth,5.1)*6.5
    terrain=np.maximum(.035,terrain-incision*ease(inland/300.))
    depth=np.maximum(.04,depth)
    # Gives a physical zero crossing, avoiding one-cell vertical cliffs after filtering.
    coastfactor=shore_factor(plane,wet,inland)
    return wet,np.where(wet,-depth,terrain)*coastfactor,accumulation,plane

def shore_factor(plane,wet,inland):
    """Subcell interpolation belongs at the marine bank, including its immediate dry flank."""
    factor=np.clip(np.abs(plane)/85.,.002,1.)
    return np.where(wet,factor,factor+(1.-factor)*ease((inland-70.)/115.))
