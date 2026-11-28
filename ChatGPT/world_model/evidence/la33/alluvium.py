"""Continuous alluvial microrelief, keyed to geographic position, with a single drainage solve per parcel."""
import heapq
import numpy as np
from numba import njit
from scipy.ndimage import grey_erosion
import cearoi_metric_v1 as planet
from world_model.district_descriptors import _DY, _DX
from world_model.evidence.dl29.terrain import measured,profile
from world_model.evidence.la33.relief import ShapeLimit

@njit(cache=True)
def knot(x,y,salt):
    i=np.uint64(x)*np.uint64(0x9e3779b97f4a7c15)+np.uint64(y)*np.uint64(0xbf58476d1ce4e5b9)+np.uint64(salt)
    i=(i^(i>>np.uint64(30)))*np.uint64(0xbf58476d1ce4e5b9)
    i=(i^(i>>np.uint64(27)))*np.uint64(0x94d049bb133111eb)
    return float((i^(i>>np.uint64(31)))>>np.uint64(11))/4503599627370496.-1.

@njit(cache=True)
def noise(x,y,length,angle,seed):
    xx=(x*np.cos(angle)-y*np.sin(angle))/length
    yy=(x*np.sin(angle)+y*np.cos(angle))/length
    i=int(np.floor(xx));j=int(np.floor(yy))
    u=xx-i;v=yy-j
    u=u*u*(3.-2.*u);v=v*v*(3.-2.*v)
    return ((1.-u)*knot(i,j,seed)+u*knot(i+1,j,seed))*(1.-v)+((1.-u)*knot(i,j+1,seed)+u*knot(i+1,j+1,seed))*v

@njit(cache=True)
def deposits(latitudes,longitudes):
    out=np.empty((latitudes.size,longitudes.size),np.float64)
    # The coordinates of a nearby point on the spherical surface remain nearby
    # across district and parcel boundaries, even when their sample pitches differ.
    for i,lat in enumerate(latitudes):
        for j,lon in enumerate(longitudes):
            lam=(lon-67.)*np.pi/180.;phi=lat*np.pi/180.
            origin=22.*np.pi/180.
            radius=10512070./50.*np.sqrt(2./(1.+np.sin(origin)*np.sin(phi)+np.cos(origin)*np.cos(phi)*np.cos(lam)))
            x=radius*np.cos(phi)*np.sin(lam)
            y=radius*(np.cos(origin)*np.sin(phi)-np.sin(origin)*np.cos(phi)*np.cos(lam))
            u=x+19.*noise(x,y,75.,.43,211)+5.*noise(x,y,19.,1.17,313)
            v=y+21.*noise(x,y,62.,1.03,419)+4.*noise(x,y,16.,2.13,523)
            swale=noise(u,v,33.,.33,631)+.38*noise(u,v,13.,1.12,733)
            crest=1.-np.exp(-(swale/.22)**2)
            out[i,j]=(.33*crest+.74*noise(u,v,19.,1.63,839)+.48*noise(u,v,7.4,-.44,941)
                       +.28*noise(u,v,3.3,.81,1049)+.13*noise(u,v,1.42,2.1,1151))
    return out

@njit(cache=True)
def cut_connected(z,anchor,side):
    """Use the least-spill forest, cutting the narrow escape from each low swale."""
    h,w=z.shape
    source=z.ravel()
    boundary=anchor.ravel()
    protected=side.ravel()
    order=np.empty(source.size,np.int64)
    preceding=np.full(source.size,-1,np.int64)
    done=boundary.copy()
    q=[(0.,np.int64(0))];q.pop()
    for k in range(source.size):
        if boundary[k]:heapq.heappush(q,(source[k],np.int64(k)))
    n=0
    while q:
        peak,k=heapq.heappop(q)
        order[n]=k;n+=1
        i,j=divmod(k,w)
        if protected[k] and not boundary[k]:continue
        for p in range(8):
            a,b=i+_DY[p],j+_DX[p]
            if a<0 or b<0 or a>=h or b>=w:continue
            m=a*w+b
            if done[m]:continue
            done[m]=True;preceding[m]=k
            # Prefer the lower spill; its small travel cost avoids azimuthal tie lines on level sills.
            level=max(peak,source[m])+.000006*(1.4142 if _DX[p] and _DY[p] else 1.)
            heapq.heappush(q,(level,np.int64(m)))
    assert n==source.size
    bed=source.copy()
    for k in order[::-1]:
        p=preceding[k]
        if p>=0 and not boundary[p] and not protected[p]:bed[p]=min(bed[p],bed[k]-.000008)
    for k in order:
        p=preceding[k]
        if p>=0:bed[k]=max(bed[k],bed[p]+.000008)
    return bed.reshape(z.shape)

def fit(base,frame,coast,site,scale=1.):
    h,w=base.shape
    lat=frame['lat_n']-(np.arange(h)+.5)*frame['dlat_deg']
    lon=frame['lon_w']+(np.arange(w)+.5)*frame['dlon_deg']
    signal=deposits(lat,lon)
    cross=np.arange(w)[None,:] if coast=='W' else (np.arange(h) if coast=='N' else np.arange(h)[::-1])[:,None]
    # Exact downstream strip protects original marine receivers. All other borders
    # sample the same geographic relief as the adjoining parcel.
    amplitude=-np.expm1(-(np.maximum(cross-1,0)/(4.+np.exp(.6*signal)))**2)
    from world_model.evidence.la33.alluvial_contacts import fit_sides
    regional,contacts=fit_sides(site,base.astype(float),frame,coast,1.42+scale*signal,amplitude)
    z=regional+amplitude*(1.42+scale*signal)
    anchors=np.broadcast_to(cross<=1,base.shape).copy()
    z[anchors]=base[anchors]
    side=np.zeros_like(anchors)
    if coast=='W':side[[0,-1],:]=True
    else:side[:,[0,-1]]=True
    trial=cut_connected(z,anchors,side)
    # A filled least-spill path locates the thalweg. Its floodplain banks are
    # gently sloped concave profiles radiating out from each reach.
    a,b=np.mgrid[-6:7,-6:7]
    deepest=np.where(z-trial>.035,trial,1.e6)
    banks=grey_erosion(deepest,structure=-(.095*np.hypot(a,b)+.017*(a*a+b*b)),mode='nearest')
    softened=np.minimum(z,banks)
    radius=np.minimum(np.arange(h),np.arange(h)[::-1])[:,None] if coast=='W' else np.minimum(np.arange(w),np.arange(w)[::-1])[None,:]
    envelope=np.minimum(radius/4.,1.)
    softened=z+envelope*(softened-z)
    softened[anchors]=base[anchors]
    fitted=cut_connected(softened,anchors,side)
    assert np.array_equal(fitted[anchors],base[anchors])
    return fitted,dict(source='continuous geographic swales and deposits',depressed=int(np.sum(fitted<z-.01)),
            maximum_cut_m=float(np.max(z-fitted)),maximum_rise_m=float(np.max(fitted-base)),scale=scale,contacts=contacts)

def measures(z,frame,axis):
    n=z.shape[axis];span=235000//z.shape[1-axis]
    windows=[(0,n)] if n<=span else [(k,k+span) for k in range(0,n-span+1,max(1,span//2))]
    if windows[-1][1]<n:windows.append((n-span,n))
    output=[];fail=[]
    for left,right in windows:
        if axis==1:
            window=z[:,left:right];f=dict(frame,W=right-left,lon_w=frame['lon_w']+left*frame['dlon_deg'])
        else:
            window=z[left:right];f=dict(frame,H=right-left,lat_n=frame['lat_n']-left*frame['dlat_deg'])
        values,bad=measured(window,np.zeros_like(window,bool),f,profile()['referee_ranges'])
        output.append(dict(span=[left,right],measures=values));fail.extend(bad)
    return output,fail

def build(base,fr,coast,site):
    axis=1 if coast=='W' else 0
    keep=np.s_[:,1:] if coast=='W' else (np.s_[1:,:] if coast=='N' else np.s_[:-1,:])
    f=dict(fr,W=fr['W']-(coast=='W'),H=fr['H']-(coast!='W'),
           lon_w=fr['lon_w']+fr['dlon_deg']*(coast=='W'),lat_n=fr['lat_n']-fr['dlat_deg']*(coast=='N'))
    for scale in (1.,.86,1.16,.72,1.28):
        full,report=fit(base,fr,coast,site,scale)
        dry=full[keep];windows,bad=measures(dry,f,axis)
        if not bad:
            return dry,f,windows,[dict(**window,**report) for window in windows]
    raise ShapeLimit(str(dict(geographic_relief=windows,failed=bad)))

def west(site,edge,latitude,source):
    from world_model.evidence.la33.relief import regional_base
    dx=source['dlon_deg']*planet.KM_PER_DEG*1000*np.cos(np.radians(latitude))
    dy=source['dlat_deg']*planet.KM_PER_DEG*1000
    base=regional_base(edge,dx,site['sub'],np.asarray(site['coast_km'],float))
    frame=dict(source,H=len(edge),W=base.shape[1],lon_w=source['lon_w']+(source['W']-1)*source['dlon_deg'])
    dry,f,metrics,forms=build(base,frame,'W',site)
    return dry,f,forms,metrics,dy,dx

def meridional(site,edge,source):
    from world_model.evidence.ln33.relief import native_grade,panel_frame
    north=site['shore']=='N'
    base=native_grade(site,edge,source)
    count=base.shape[0]-1
    frame,_,_=panel_frame(source,north,0,count)
    dry,f,metrics,forms=build(base if north else base[::-1],frame,site['shore'],site)
    expected,lat,pitch=panel_frame(source,north,1,count)
    assert abs(f['lat_n']-expected['lat_n'])<2.e-12
    return dry,f,lat,forms,metrics,source['dlat_deg']*planet.KM_PER_DEG*1000,pitch
