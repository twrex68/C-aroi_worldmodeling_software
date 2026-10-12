"""Finite-context fjord geometry and original global noise at native points."""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,file_identity
from carrand_source_context_v1 import Members
from adopt_saral_feature_cuts_v2 import arrays
import carrand_source_noise_v1 as noise


def packed(doc,key):
    row=doc['payloads'][key];assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    with np.load(ROOT/row['path'],allow_pickle=False) as f:return f['packed_'+key]


def crop(bits,b,w):
    x0,x1=b[2]//8,(b[3]+7)//8
    return np.unpackbits(bits[b[0]:b[1],x0:x1],axis=1,bitorder='little')[:,b[2]-x0*8:b[3]-x0*8].astype(bool)


def indices(doc,lo,hi):
    bits=packed(doc,'eligible_fjord');h,w=doc['native_shape'];parts=[];cursor=0
    for y in range(0,h,64):
        take=np.flatnonzero(np.unpackbits(bits[y:y+64],axis=1,count=w,bitorder='little')).astype(np.int32)+y*w
        end=cursor+len(take)
        if max(lo,cursor)<min(hi,end):parts.append(take[max(lo-cursor,0):min(hi-cursor,len(take))])
        cursor=end
    assert cursor==doc['counts']['eligible_fjord'] and 0<=lo<hi<=cursor
    return np.concatenate(parts)


def coordinate_t(axis,gy,gx,index,w):
    yy,xx=np.divmod(index,w)
    p=(yy*gy[yy]-axis['mean_km'][0])*axis['axis'][0]+(xx*gx[yy]-axis['mean_km'][1])*axis['axis'][1]
    return np.clip((p-axis['centre_km'])/axis['half_length_km'],-1.,1.).astype(np.float32)


def taper(doc,index,dy,dx):
    h,w=doc['native_shape'];yy,xx=np.divmod(index,w);bits=packed(doc,'nonregion_land');out=np.empty(len(index),np.float32)
    columns=(w+127)//128;tile=(yy//128)*columns+xx//128;hy=int(np.ceil(150./dy))+2;hx=int(np.ceil(150./dx))+2
    for t in np.unique(tile):
        sel=np.flatnonzero(tile==t);ty,tx=divmod(int(t),columns);b=[max(0,ty*128-hy),min(h,(ty+1)*128+hy),max(0,tx*128-hx),min(w,(tx+1)*128+hx)]
        mask=crop(bits,b,w)
        if mask.any():
            dist=ndi.distance_transform_edt(~mask,sampling=(dy,dx));v=np.clip(dist[yy[sel]-b[0],xx[sel]-b[2]]/150.,0.,1.)
            out[sel]=(v*v*(3.-2.*v)).astype(np.float32)
        else:out[sel]=1.
    return out


def water_geometry(doc,index,gy,gx):
    h,w=doc['native_shape'];edge=arrays(doc['payloads']['water_boundary'])['native_index'];ey,ex=np.divmod(edge,w);yy,xx=np.divmod(index,w)
    tree=cKDTree(np.column_stack((ey,ex)));d,near=tree.query(np.column_stack((yy,xx)),k=2,workers=1)
    ambiguous=d[:,1]-d[:,0]<=1e-9;donor=edge[near[:,0]].copy();columns=(w+127)//128;tile=(yy//128)*columns+xx//128
    bits=packed(doc,'water');proofs=[]
    for t in np.unique(tile[ambiguous]):
        sel=np.flatnonzero((tile==t)&ambiguous);ty,tx=divmod(int(t),columns);halo=int(np.ceil(d[sel,0].max()))+2
        b=[max(0,ty*128-halo),min(h,(ty+1)*128+halo),max(0,tx*128-halo),min(w,(tx+1)*128+halo)]
        assert (b[1]-b[0])*(b[3]-b[2])<=2500000,('water EDT preflight',b)
        mask=crop(bits,b,w);assert mask.any();dd,(iy,ix)=ndi.distance_transform_edt(~mask,return_indices=True);ly,lx=yy[sel]-b[0],xx[sel]-b[2]
        sides=[]
        if b[0]>0:sides.append(ly+1)
        if b[1]<h:sides.append(b[1]-b[0]-ly)
        if b[2]>0:sides.append(lx+1)
        if b[3]<w:sides.append(b[3]-b[2]-lx)
        clearance=float(np.min(np.minimum.reduce(sides)-dd[ly,lx])) if sides else float(h+w)
        assert clearance>0 and np.array_equal(dd[ly,lx],d[sel,0])
        donor[sel]=(iy[ly,lx]+b[0])*w+ix[ly,lx]+b[2]
        proofs.append(dict(tile=int(t),points=len(sel),bbox=b,minimum_omitted_distance_clearance_pixels=clearance))
    sy,sx=np.divmod(donor,w);native_distance=np.sqrt((yy-sy).astype(np.float64)**2+(xx-sx).astype(np.float64)**2)
    assert np.array_equal(native_distance,d[:,0])
    distance=np.hypot((yy-sy)*gy[yy],(xx-sx)*gx[yy]).astype(np.float32)
    return distance,dict(maximum_native_distance_pixels=float(native_distance.max()),ambiguous_water_points=int(ambiguous.sum()),tie_proofs=proofs),donor


def density(partition,shape,index,sigma):
    h,w=shape;yy,xx=np.divmod(index,w);source=Members(dict(cls=(partition,'cls')));radius=int(4*sigma+.5)
    buf=np.empty((0,w),bool);origin=consumed=0;peak=0.;out=np.empty(len(index),np.float32)
    for start in range(0,h,128):
        end=min(h,start+128);need=min(h,end+radius)
        if consumed<need:buf=np.concatenate((buf,np.isin(source.rows(need-consumed)['cls'],(5,6))));consumed=need
        full=ndi.gaussian_filter(buf.astype(np.float32),sigma);field=full[start-origin:end-origin];peak=max(peak,float(field.max()))
        i,j=np.searchsorted(index,[start*w,end*w]);out[i:j]=field[yy[i:j]-start,xx[i:j]]
        keep=max(0,end-radius);buf=buf[keep-origin:].copy();origin=keep
    source.close();return out,peak


def noise_points(shape,index,stats,normalization,block_rows=8):
    h,w=shape;assert list(shape)==stats.get('shape',stats.get('native_shape')) and stats['global_cells']==h*w
    assert (np.diff(index)>0).all();yy,xx=np.divmod(index,w);values=np.zeros(len(index),np.float64);persistence=stats.get('persistence',.5)
    for octave in range(stats['octaves']):
        coeff,step,pad=noise.coefficients(shape,stats['scale_px'],stats['seed_keys'],octave)
        for y in np.unique((yy//block_rows)*block_rows):
            n=min(block_rows,h-int(y));i,j=np.searchsorted(index,[int(y)*w,(int(y)+n)*w])
            field=ndi.affine_transform(coeff,np.diag(step),offset=[(int(y)+.5)*step[0]-.5+pad,.5*step[1]-.5+pad],output_shape=(n,w),order=3,mode='nearest',prefilter=False)
            values[i:j]+=persistence**octave*field[yy[i:j]-y,xx[i:j]]
        del coeff,field
    values/=sum(persistence**k for k in range(stats['octaves']))
    mean,sd=(stats['raw_mean'],stats['raw_std']) if normalization=='value' else (stats['first_mean'],stats['first_std'])
    out=((values-mean)/sd).astype(np.float32)
    if normalization=='unit':out=np.clip((out-np.float32(stats['stagec_mean']))/np.float32(stats['stagec_std']),-2.5,2.5)
    return out
