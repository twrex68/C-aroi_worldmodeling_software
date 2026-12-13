"""Exterior alluvial and dissected rim terrain on a geographically continuous band."""
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

HM=Path(__file__).resolve().parents[1]/'hm33'
sys.path.insert(0,str(HM))
from hills import drainage
from realism import gradnoise, raw_grade, rock
from hollows import spill_cuts


def neighbors(coords):
    idx={tuple(p):k for k,p in enumerate(coords)}
    return np.array([[[idx.get((y+a,x+b),-1) for b in (-1,0,1)] for a in (-1,0,1)] for y,x in coords],np.int32)


def eased(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)


def collector(path,spacing,background,origin):
    """Lay a sinuous low thread inside the measured passable swath, ending on its native sea face."""
    raw=path*spacing
    t=np.r_[0.,np.cumsum(np.hypot(*np.diff(raw,axis=0).T))]
    s=np.linspace(0,t[-1],int(np.ceil(t[-1]/.13))+1)
    coords=np.column_stack([np.interp(s,t,q) for q in raw.T])
    curved=ndimage.gaussian_filter1d(coords,5.5,axis=0,mode='nearest')
    tangent=np.gradient(curved,axis=0)
    normal=tangent[:,::-1]*[1.,-1.]
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    amp=(.41*np.sin(s/2.85+.99*np.sin(s/10.2))+.33*np.sin(s/6.7+1.6*np.sin(s/21.))+
         .18*np.sin(s/1.36+.45*np.cos(s/4.41)))
    taper=eased(s/5.)*eased((s[-1]-s)/5.)
    curve=coords+taper[:,None]*(curved-coords+amp[:,None]*normal)
    yz,xz=(curve/spacing-origin).T
    heights=ndimage.map_coordinates(background,[yz,xz],order=1,mode='nearest')
    heights[-1]=0.
    # Reserve a gently graded exterior channel through each broad alluvial reach.
    s2=np.r_[0.,np.cumsum(np.hypot(*np.diff(curve,axis=0).T))]
    above_sea=.009*(s2[-1]-s2)
    heights=np.maximum(above_sea,np.minimum.accumulate(heights-above_sea)+above_sea)
    h=ndimage.gaussian_filter1d(heights,8.,mode='nearest')
    h=np.maximum(above_sea,np.minimum.accumulate(h-above_sea)+above_sea)
    h[-1]=0.
    return curve,h,s2


def raw_land(y,x,base,coast,plain_share,curve,head,chainage,tree):
    """The broad rim follows its signed share. Dissected shoulders relax into a regional alluvial apron."""
    rim=np.clip(1.-plain_share,0.,1.)
    broad=base+300.*rim
    # The irregular bedrock surfaces and smooth alluvial ground use the same
    # world coordinates on consecutive native cells and independently rendered windows.
    bedrock=rock(y,x)
    wy=y+.84*gradnoise(y,x,7.6,-.36,87)
    wx=x+1.16*gradnoise(y,x,9.1,.71,24)
    banks=(13.7*gradnoise(wy,wx,3.8,.74,874,1.32)+7.9*gradnoise(wy,wx,1.52,-.61,432)+
           2.9*gradnoise(wy,wx,.68,-.26,627)+.82*gradnoise(wy,wx,.26,1.14,936))
    # D-111 varies relief with distance through the shoulder, while R9
    # sets the height of the rim over the native regional plain.
    wave=eased(coast/14.)
    pot=broad+wave*((.11+.72*rim)*bedrock+(1.-.58*rim)*banks)
    pts=np.stack((y,x),axis=-1)
    distance,near=tree.query(pts)
    s=chainage[near]
    curvature=1.15+.42*np.cos(s/9.1+np.sin(s/18.))
    width=1.2+curvature*.72
    floodplain=head[near]+(.46+curvature*.45)*distance + (distance/width)**1.52*4.7
    low=1.-eased(distance/(width*2.8))
    low*=eased(s/5.)*(1.-eased(rim/.17))
    # The far-field interfluves retain the regional grade. Narrow free bends cut
    # into the apron at a continuously varying width, well above the ocean stage.
    pot-=low*np.maximum(0.,pot-floodplain)
    taper=eased(coast/2.2)
    pot=np.maximum(.009,pot*taper)
    lower=np.maximum(.004,broad*taper-wave*(40.+62.*rim)-6.)
    pot=np.maximum(pot,lower)
    return pot,lower


def saddle_smoothing(target,lower,sea,adj,coords,ns,ew,iterations=2):
    z=raw_grade(target,lower,sea,adj,ns,ew)
    counts=[]
    h,w=target.shape[1:]
    halo=int(np.ceil(3400./min(ns,ew.min())))
    lookup={tuple(p):k for k,p in enumerate(coords)}
    for iteration in range(iterations):
        code,_,_=drainage(z,sea,adj,ns,ew,False)
        marks,number=spill_cuts(target,z,lower,code,sea,adj,ns,ew)
        counts.append(dict(hollows=int(number),max_saddle_cut_m=float(marks.max()),
                           filled_over_1m=int(np.sum(z-target>1.))))
        if not number:break
        revised=target.copy()
        for cell in np.unique(coords//13,axis=0):
            ids=np.flatnonzero(((coords//13)==cell).all(axis=1))
            a,b=coords[ids].min(axis=0)*[h,w]-halo
            c,d=(coords[ids].max(axis=0)+1)*[h,w]+halo
            view=np.zeros((c-a,d-b),np.float32)
            for yy in range(a//h,(c-1)//h+1):
                for xx in range(b//w,(d-1)//w+1):
                    k=lookup.get((yy,xx))
                    if k is None:continue
                    t,l=yy*h-a,xx*w-b
                    t0,l0=max(0,t),max(0,l);t1,l1=min(c-a,t+h),min(d-b,l+w)
                    view[t0:t1,l0:l1]=marks[k,t0-t:t1-t,l0-l:l1-l]
            correction=np.zeros_like(view)
            limits=(0.,.55,1.6,3.3,6.8,12.,19.,30.,48.,75.,120.,190.)
            for start,end in zip(limits,limits[1:]):
                m=view>(start+end)*.5
                if not m.any():break
                width=min(900.,155.+14.*(start+end)*.5)
                dist=ndimage.distance_transform_edt(~m,sampling=(ns,ew[ids].mean()))
                correction+=(end-start)*np.exp(-(dist/width)**2)
            correction=ndimage.gaussian_filter(correction,1.65)
            for k in ids:
                ry,rx=coords[k]*[h,w]-[a,b]
                revised[k]=np.maximum(lower[k],target[k]-correction[ry:ry+h,rx:rx+w])
        revised[sea]=0.
        target=revised
        z=raw_grade(target,lower,sea,adj,ns,ew)
    return z,counts
