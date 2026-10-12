"""Original native noise/warp sampled sparsely, without local normalization."""
import hashlib
import numpy as np
from scipy import ndimage as ndi
import carrand_source_noise_v1 as base

def noise_points(shape,index,stats,normalization,block_rows):
    h,w=shape;assert list(shape)==stats.get('shape',stats.get('native_shape')) and stats['global_cells']==h*w
    assert (np.diff(index)>0).all() and index[0]>=0 and index[-1]<h*w
    yy,xx=np.divmod(index,w);values=np.zeros(len(index),np.float64)
    persistence=stats.get('persistence',.5);rows=np.unique((yy//block_rows)*block_rows)
    for octave in range(stats['octaves']):
        coeff,step,pad=base.coefficients(shape,stats['scale_px'],stats['seed_keys'],octave)
        for y in rows:
            n=min(block_rows,h-int(y));i,j=np.searchsorted(index,[int(y)*w,(int(y)+n)*w])
            field=ndi.affine_transform(coeff,np.diag(step),offset=[(int(y)+.5)*step[0]-.5+pad,.5*step[1]-.5+pad],
                output_shape=(n,w),order=3,mode='nearest',prefilter=False)
            values[i:j]+=persistence**octave*field[yy[i:j]-y,xx[i:j]]
        del coeff,field
    values/=sum(persistence**k for k in range(stats['octaves']))
    mean,sd=(stats['raw_mean'],stats['raw_std']) if normalization=='value' else (stats['first_mean'],stats['first_std'])
    out=((values-mean)/sd).astype(np.float32)
    if normalization=='unit':out=np.clip((out-np.float32(stats['stagec_mean']))/np.float32(stats['stagec_std']),-2,2)
    return out

def warp_points(shape,dy,dx,amplitude,wavelength,slug,axis,index,rows=256):
    h,w=shape;sigma=max(wavelength/max(dy,dx)/2.,1.)
    radius=int(4.*sigma+.5);pad=int(np.ceil(3.*sigma))+8;ph,pw=h+2*pad,w+2*pad
    seed=int(hashlib.sha256(('famwarp:'+slug).encode()).hexdigest()[:8],16);rng=np.random.default_rng(seed)
    if axis=='x':
        for start in range(0,ph,rows):discarded=rng.standard_normal((min(rows,ph-start),pw))
        del discarded
    yy,xx=np.divmod(index,w);values=np.empty(len(index),np.float64)
    keep=np.empty((0,pw),np.float64);generated=keep_start=0;total=squares=0.;count=0
    for start in range(0,ph,rows):
        end=min(ph,start+rows);want_start=max(0,start-radius);want_end=min(ph,end+radius)
        extra=rng.standard_normal((want_end-generated,pw));kept=keep[want_start-keep_start:]
        raw=np.concatenate((kept,extra),axis=0);del extra,kept,keep
        filtered=ndi.gaussian_filter1d(raw,sigma,axis=0)
        ya,yb=max(start,pad),min(end,pad+h)
        if ya<yb:
            f=ndi.gaussian_filter1d(filtered[ya-want_start:yb-want_start],sigma,axis=1)[:,pad:pad+w]
            total+=float(f.sum());squares+=float(np.einsum('ij,ij->',f,f));count+=f.size
            i,j=np.searchsorted(index,[(ya-pad)*w,(yb-pad)*w]);values[i:j]=f[yy[i:j]-(ya-pad),xx[i:j]]
            del f
        del filtered
        next_start=max(0,end-radius);keep=raw[next_start-want_start:].copy();keep_start=next_start;generated=want_end;del raw
    assert count==h*w
    mean=total/count;std=max(float(np.sqrt(squares/count-mean*mean)),1e-9)
    out=((values-mean)/std*amplitude).astype(np.float32)
    stats=dict(axis=axis,native_shape=list(shape),full_native_cells=count,seed=seed,amplitude_km=amplitude,wavelength_km=wavelength,
        sigma_px=sigma,gaussian_radius_px=radius,random_padding_px=pad,full_padded_shape=[ph,pw],
        first_axis_samples_skipped=ph*pw if axis=='x' else 0,mean=mean,std=std,rows=rows,max_raw_strip_shape=[min(ph,rows+2*radius),pw],
        normalization='Whole-native float64 moments; reduction order may differ from whole-array source')
    return out,stats
