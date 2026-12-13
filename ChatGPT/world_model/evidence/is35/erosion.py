"""Route on irregular bedrock samples and distribute surface runoff across hillslopes."""
import numpy as np
from numba import njit
from scipy import ndimage
from scipy.sparse import csr_matrix
from scipy.spatial import Delaunay
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'hm33'))
from realism import ordered_grades


def irregular_relief(source,dry,hy,hx,seed,high,tex):
    h,w=source.shape
    pitch=8
    ny,nx=(h+pitch-1)//pitch,(w+pitch-1)//pitch
    iy,ix=np.indices((ny,nx))
    rng=np.random.default_rng(seed)
    y=np.clip((iy+.5+rng.uniform(-.41,.41,(ny,nx)))*pitch,0,h-1).ravel()
    x=np.clip((ix+.5+rng.uniform(-.41,.41,(ny,nx)))*pitch,0,w-1).ravel()
    wet=~dry[np.rint(y).astype(int),np.rint(x).astype(int)]
    coords=np.column_stack((y*hy,x*hx))
    triangles=Delaunay(coords).simplices
    edges=np.unique(np.sort(np.vstack((triangles[:,[0,1]],triangles[:,[0,2]],triangles[:,[1,2]])),axis=1),axis=0)
    a,b=edges.T
    gra=csr_matrix((np.ones(2*len(a),np.int8),(np.r_[a,b],np.r_[b,a])),shape=(len(y),len(y)))
    val=ndimage.map_coordinates(source,[y,x],order=1).astype(float)
    val[wet]=0.
    graded,parents,area=ordered_grades(val,np.maximum(val-high*.37,0.),wet,gra.indptr,gra.indices,coords)
    # Smoothly extend the change in rock elevation from irregular sites. Interpolating
    # only the change preserves the pre-existing hillside and bedrock curvature.
    def spread(yy,xx,mass,weight,sigma):
        yy=np.clip(yy/pitch,0,ny-1.0001)
        xx=np.clip(xx/pitch,0,nx-1.0001)
        r,c=yy.astype(int),xx.astype(int)
        v=np.zeros((ny,nx));q=np.zeros_like(v)
        for j in (0,1):
            for k in (0,1):
                part=weight*(yy-r if j else 1-yy+r)*(xx-c if k else 1-xx+c)
                np.add.at(v,(r+j,c+k),part*mass);np.add.at(q,(r+j,c+k),part)
        v=ndimage.gaussian_filter(v,sigma)/np.maximum(1.e-9,ndimage.gaussian_filter(q,sigma))
        return v
    gy,gx=np.indices((h,w),dtype='float32')/pitch
    change=spread(y,x,graded-val,np.ones_like(val),1.05)
    delta=ndimage.map_coordinates(change,[gy,gx],order=3,mode='nearest').astype('float32')
    physical=area*pitch*pitch*hy*hx/1.e6
    # Active streams grow downstream. Sample the segments in physical space and
    # use curvature across tributary junctions instead of cutting raster-aligned rays.
    use=(parents>=0)&~wet
    p=parents[use];u=np.flatnonzero(use)
    stream_change=np.zeros(source.shape,np.float32)
    for thresh,width,amt in ((.9,150.,.029),(3.5,300.,.037),(15.,520.,.046),(60.,780.,.035)):
        ids=physical[u]>=thresh
        if not np.any(ids):continue
        j=u[ids];k=p[ids]
        line=np.zeros(source.shape,bool)
        for f in np.linspace(0.,1.,15):
            yy=np.rint(y[j]*(1-f)+y[k]*f).astype(int)
            xx=np.rint(x[j]*(1-f)+x[k]*f).astype(int)
            line[yy,xx]=True
        dist=ndimage.distance_transform_edt(~line,sampling=(hy,hx))
        band=np.exp(-(dist/width)**1.7)
        stream_change+=high*tex*amt*ndimage.gaussian_filter(band,width*.35/(hx*hy)**.5)
    return delta,stream_change


@njit
def diffuse_runoff(z,dry,hy,hx):
    h,w=z.shape
    result=np.zeros((h,w),np.float32)
    order=np.argsort(z.ravel())
    for i in range(len(order)-1,-1,-1):
        p=order[i];r,c=p//w,p%w
        if not dry[r,c]:continue
        result[r,c]+=hy*hx*1.e-6
        weight=0.
        for dy in range(-1,2):
            for dx in range(-1,2):
                if dy==0 and dx==0:continue
                d=np.hypot(dx*hx,dy*hy);weight+=max(0.,(z[r,c]-z[r+dy,c+dx])/d)**1.1
        if weight<=0:continue
        for dy in range(-1,2):
            for dx in range(-1,2):
                if dy==0 and dx==0:continue
                v=max(0.,(z[r,c]-z[r+dy,c+dx])/np.hypot(dx*hx,dy*hy))**1.1
                result[r+dy,c+dx]+=result[r,c]*v/weight
    return result
