"""Native water-only spherical adjacency, including explicit dry-corner refusal."""
import numpy as np
from scipy.sparse import coo_matrix


def graph(domain, origin, transform, radius_m):
    oy,ox=origin;h,w=domain.shape;yy,xx=np.nonzero(domain);ny=yy+oy;nx=xx+ox;t=transform;n=len(yy)
    index=np.full(domain.shape,-1,np.int32);index[domain]=np.arange(n,dtype=np.int32)
    lat=np.radians(t[3]+t[4]*nx+t[5]*ny);lon=np.radians(t[0]+t[1]*nx+t[2]*ny)
    rows=[];cols=[];weights=[]
    for sy,sx in ((0,1),(1,-1),(1,0),(1,1)):
        qy=yy+sy;qx=xx+sx;ok=(qy>=0)&(qy<h)&(qx>=0)&(qx<w);src=np.flatnonzero(ok);qy=qy[ok];qx=qx[ok];ok=domain[qy,qx]
        if sy and sx:ok&=domain[yy[src],qx]&domain[qy,xx[src]]
        src=src[ok];dst=index[qy[ok],qx[ok]]
        a=np.sin((lat[dst]-lat[src])/2)**2+np.cos(lat[src])*np.cos(lat[dst])*np.sin((lon[dst]-lon[src])/2)**2
        distance=2*radius_m*np.arcsin(np.sqrt(np.clip(a,0,1)))/1000
        rows.extend((src,dst));cols.extend((dst,src));weights.extend((distance,distance))
    return coo_matrix((np.concatenate(weights),(np.concatenate(rows),np.concatenate(cols))),shape=(n,n)).tocsr(),index,yy,xx
