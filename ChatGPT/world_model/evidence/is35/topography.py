"""A geographically continuous shore, plateau, escarpment and drainage surface for an island."""
import heapq

import numpy as np
from numba import njit
from scipy import ndimage
from erosion import irregular_relief, diffuse_runoff

DIRECTIONS = ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1))


@njit
def noise(y,x,size,angle,seed,aspect=1.):
    out=np.empty(y.shape,np.float32)
    ca,sa=np.cos(angle),np.sin(angle)
    for i in range(y.shape[0]):
        for j in range(y.shape[1]):
            a=(ca*y[i,j]+sa*x[i,j])/(size*aspect)+seed*.618
            b=(-sa*y[i,j]+ca*x[i,j])/size-seed*.927
            r,k=int(np.floor(a)),int(np.floor(b))
            ay,ax=a-r,b-k
            uy=ay**3*(ay*(ay*6-15)+10)
            ux=ax**3*(ax*(ax*6-15)+10)
            v=0.
            for m in range(2):
                for n in range(2):
                    h=((m+r)*1597334677+(n+k)*3812015801+seed*1013904223)&0xffffffff
                    h=((h^(h>>15))*2246822519)&0xffffffff
                    theta=(h^(h>>16))*(2*np.pi/4294967296.)
                    v+=(uy if m else 1-uy)*(ux if n else 1-ux)*(np.cos(theta)*(ay-m)+np.sin(theta)*(ax-n))
            out[i,j]=v
    return out


def ease(v):
    f=np.clip(v,0,1)
    return f*f*(3-2*f)


def interpolate(native,rows,cols,order):
    return ndimage.map_coordinates(native.astype('float32'),[rows,cols],order=order,mode='nearest')


def shore(native,sy,sx,hy,hx,seed):
    # Native pixel centres are integer coordinates; both charts share their exact geographic faces.
    row,col=np.indices((len(native)*sy,native.shape[1]*sx),dtype='float32')
    rr=(row+.5)/sy-.5
    cc=(col+.5)/sx-.5
    y=row*(hy/1000.)
    x=col*(hx/1000.)
    sign=ndimage.distance_transform_edt(native,sampling=(sy*hy,sx*hx))-ndimage.distance_transform_edt(~native,sampling=(sy*hy,sx*hx))
    # Limit the source footprint to its own edges; distant cell centres do not
    # control local curvature at a straight coast.
    distance=interpolate(sign.clip(-5000,5000),rr,cc,3)
    scale=min(sy*hy,sx*hx)
    exposure=.75+.45*noise(y,x,7.1,-.27,seed+8)
    # Carry embayments and headlands between the coarse authored centre points.
    # Cross-shore displacement is bounded below one native half-cell on either
    # side after division by the local two-sided distance gradient. The area
    # adjustment and all authored centres are checked below.
    coast_shape=(1.22*noise(y,x,6.3,.71,seed+72,1.24)
                 +.85*noise(y,x,2.14,-.54,seed+4)+.32*noise(y,x,.81,.33,seed+7)
                 +.12*noise(y,x,.29,-.74,seed+17))
    pert=.86*scale*np.tanh(1.5*exposure*coast_shape)
    distance += pert
    # Preserve the authored island area to one fine cell before spherical weighting.
    count=int(native.sum()*sy*sx)
    threshold=np.partition(distance.ravel(),distance.size-count)[distance.size-count]
    dry=distance>=threshold
    actual=interpolate(dry.astype('float32'),(np.indices(native.shape)[0]+.5)*sy-.5,
                       (np.indices(native.shape)[1]+.5)*sx-.5,1)>=.5
    if not np.array_equal(actual,native):
        raise ValueError('Shore correction crossed an authored native centre')
    return y,x,rr,cc,dry


@njit
def fill_and_route(source,dry,hy,hx):
    # Ocean is the only outlet. A low point may rise only until it can spill.
    z=source.copy()
    h,w=dry.shape
    reached=~dry
    q=[(0.,0)];q.pop()
    for i in range(1,h-1):
        for j in range(1,w-1):
            if dry[i,j]:continue
            for dy,dx in DIRECTIONS:
                if dry[i+dy,j+dx]:
                    heapq.heappush(q,(0.,i*w+j));break
    while q:
        elev,pos=heapq.heappop(q)
        r,c=pos//w,pos%w
        for dr,dc in DIRECTIONS:
            i,j=r+dr,c+dc
            if i<0 or i>=h or j<0 or j>=w or reached[i,j]:continue
            reached[i,j]=True
            z[i,j]=max(z[i,j],elev+.00006*np.hypot(dr*hy,dc*hx))
            heapq.heappush(q,(np.float64(z[i,j]),i*w+j))
    codes=np.zeros((h,w),np.uint8)
    acc=np.zeros((h,w),np.float32)
    order=np.argsort(z.ravel())
    for k in range(len(order)-1,-1,-1):
        pos=order[k];i,j=pos//w,pos%w
        if not dry[i,j]:continue
        acc[i,j]+=hy*hx*1.e-6
        best=0.;dst=-1
        for d,(dr,dc) in enumerate(DIRECTIONS):
            slope=(z[i,j]-z[i+dr,j+dc])/np.hypot(dr*hy,dc*hx)
            if slope>best:best=slope;dst=d
        if dst<0:raise ValueError('Island has an inland pit')
        dr,dc=DIRECTIONS[dst]
        codes[i,j]=dst+1
        acc[i+dr,j+dc]+=acc[i,j]
    return z,codes,acc


def choose_blocks(score,dry,y,x,n):
    peaks=[]
    pick=score.copy()
    radius=np.sqrt(dry.sum()/np.pi)
    pitch=float(y[1,0]-y[0,0])
    for _ in range(n):
        i,j=np.unravel_index(np.argmax(np.where(dry,pick,-np.inf)),dry.shape)
        peaks.append((float(y[i,j]),float(x[i,j])))
        distance=np.hypot(y-y[i,j],x-x[i,j])
        pick=score*np.minimum(1.,distance/max(2*pitch,.95*radius*pitch))**2
        for a,b in peaks:
            pick[np.hypot(y-a,x-b)<.4*radius*pitch]=-np.inf
    return peaks


def build(native,guide,sy,sx,hy,hx,contract):
    seed=int(contract['body'])*23+117
    y,x,rr,cc,dry=shore(native,sy,sx,hy,hx,seed)
    distance=ndimage.distance_transform_edt(dry,sampling=(hy,hx)).astype('float32')
    radius=float(np.sqrt(contract['area_km2']/np.pi))
    mean_pitch=(hy+hx)*.5
    depth=ndimage.gaussian_filter(distance,min(8.,max(2.,radius*1000/mean_pitch*.035)))
    interior=np.maximum(depth/max(float(depth.max()),1.),0)
    native_scale=max(1.,float(np.percentile(guide[native],95))-float(np.percentile(guide[native],5)))
    regional=interpolate(ndimage.gaussian_filter(guide.astype("float32"),.72),rr,cc,3)
    regional=np.clip((regional-float(np.percentile(guide[native],5)))/native_scale,0,1)
    y1=y+radius*.15*noise(y,x,max(3.,radius*.72),.62,seed+1)
    x1=x+radius*.20*noise(y,x,max(3.,radius*.83),-.87,seed+3)
    rock=noise(y1,x1,max(1.3,radius*.46),.14+seed%11/7,seed+5,1.65)
    folds=noise(y1,x1,max(.68,radius*.19),-.27+seed%7/5,seed+11,1.8)
    material=rock+.42*folds+.17*noise(y1,x1,.93,.73,seed+6)+.066*noise(y1,x1,.36,-.44,seed+7)
    score=.71*interior+.24*regional+.16*material
    peaks=choose_blocks(score,dry,y1,x1,int(contract['plateau_blocks']))
    if len(peaks)>1:
        reach=np.sort(np.stack([np.hypot(y1-a,x1-b) for a,b in peaks]),axis=0)
        gap=(reach[1]-reach[0])/max(radius,.5)
        score-=.58*np.exp(-(gap/.16)**2)
    score-=np.maximum(0.,.10-interior)*2.
    threshold=float(np.quantile(score[dry],1-contract['plateau_cover_target']))
    core=dry&(score>=threshold)
    inside=ndimage.distance_transform_edt(core,sampling=(hy,hx)).astype('float32')
    outside=ndimage.distance_transform_edt(~core,sampling=(hy,hx)).astype('float32')
    high=float(contract['plateau_top_proposed_m'])
    tex={'low':.67,'medium':1.,'busy':1.35}[contract['feature_category']]
    scarp_width=np.maximum(470.,np.minimum(6700.,radius*1000*.40)*(1+1.05*rock+.41*folds))
    # Round the distances at convex parts of the plateau, where the distance
    # to a fine-cell corner would otherwise engrave that corner onto the flank.
    outer=ndimage.gaussian_filter(outside,sigma=max(2.,min(7.,radius*.38)))
    scarp=ease(1-outer/scarp_width)
    apron=ease(distance/np.maximum(390.,radius*1000*(.23+.09*folds)))
    platform=.90+.098*material+.041*ease(inside/max(600.,radius*130))
    lowland=high*(.12+.14*material+.21*interior)*apron
    relief=lowland+(high*platform-lowland)*scarp*apron
    # Resistant outcrops follow local structure across a hillside. Tying their
    # phase to absolute elevation produces concentric steps around every cape.
    seams=noise(y1,x1,max(.42,radius*.11),.35+seed%5/3,seed+36,2.1)
    resistant=ease((folds+.16)/.63)*ease((seams-.025)/.34)
    relief+=high*.031*tex*resistant*scarp*(1-scarp)*4*apron
    boundary=dry&~ndimage.binary_erosion(dry)
    cliff_field=noise(y1,x1,max(2.,radius*.76),-.34,seed+21)+.42*noise(y1,x1,max(.6,radius*.19),.91,seed+27)
    coast_length=np.zeros_like(cliff_field)
    coast_length[1:]+=hx*(dry[1:]&~dry[:-1])
    coast_length[:-1]+=hx*(dry[:-1]&~dry[1:])
    coast_length[:,1:]+=hy*(dry[:,1:]&~dry[:,:-1])
    coast_length[:,:-1]+=hy*(dry[:,:-1]&~dry[:,1:])
    order=np.argsort(cliff_field[boundary])
    lengths=np.cumsum(coast_length[boundary][order])
    cliff_cut=cliff_field[boundary][order][np.searchsorted(lengths,.8*lengths[-1])]
    cli=ease((cliff_field-cliff_cut+.035)/.07)
    cliff=np.minimum(90.,high*.20)*(1+.23*rock)*cli*ease(distance/135.)*np.exp(-distance/max(380.,radius*155.))
    fine=noise(y1,x1,1.3,.47,seed+41)+.37*noise(y1,x1,.43,-.63,seed+43,1.3)+.13*noise(y1,x1,.16,.78,seed+49)
    relief+=cliff+np.minimum(39.,high*.092)*tex*fine*ease(distance/260.)
    # One or several subdued promontories have connected shoulders and occupy a
    # small fraction of the plateau. They are tracked separately from its envelope.
    bumps=np.zeros_like(relief)
    for a,b in peaks:
        bumps+=high*.095*np.exp(-((y1-a)**2+1.7*(x1-b)**2)/max(.35,radius*.12)**2)*ease(inside/450.)
    template=np.where(dry,np.maximum(relief+bumps,.02),0).astype('float32')
    adjust,incision=irregular_relief(template,dry,hy,hx,seed,high,tex)
    raw=np.where(dry,np.maximum(.02,template+adjust),0.).astype('float32')
    raw-=np.minimum(raw*.38,incision*ease(distance/280.))
    z,_,_=fill_and_route(raw,dry,hy,hx)
    runoff=diffuse_runoff(z,dry,hy,hx)
    tributary=np.log1p(runoff/.7)
    tributary=ndimage.gaussian_filter(tributary,1.85)
    # Respect the original lowland gradient across the last approach to the sea.
    # Giving most of a shallow coastal bank to the incision would flatten it at sea level.
    fine_cut=np.minimum(raw*.11,high*.014*tex*tributary*ease(distance/190.))
    z=np.where(dry,np.maximum(.02,raw-fine_cut),0.).astype('float32')
    z,codes,flow=fill_and_route(z,dry,hy,hx)
    return z,codes,flow,dry,core,bumps,cli,peaks
