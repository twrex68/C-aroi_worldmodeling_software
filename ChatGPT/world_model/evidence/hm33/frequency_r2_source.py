"""Compare actual fine hill geometry in the identical central and an independent interior crop."""
import os
from pathlib import Path

import numpy as np
from scipy import ndimage
from world_model.obligations import declared
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
SIZE=np.array([448,512])


def bands(z,pitch):
    y,x=np.indices(z.shape);y=(y-y.mean())*pitch[0];x=(x-x.mean())*pitch[1]
    a=np.stack((np.ones(z.size),x.ravel(),y.ravel()),axis=1)
    plane=np.linalg.lstsq(a,z.ravel(),rcond=None)[0]
    raw=z-(plane[0]+x*plane[1]+y*plane[2])
    hann=np.hanning(z.shape[0])[:,None]*np.hanning(z.shape[1])[None,:]
    power=np.abs(np.fft.fft2(raw*hann))**2
    ky=np.fft.fftfreq(z.shape[0],pitch[0])[:,None];kx=np.fft.fftfreq(z.shape[1],pitch[1])[None,:]
    freq=np.hypot(ky,kx);angle=np.arctan2(ky,kx)
    dist=abs((angle+np.pi/8)%(np.pi/4)-np.pi/8)
    allbands={}
    for low,high in ((200.,650.),(650.,1400.),(1400.,4000.)):
        sums=[];mom=[];ratios=[]
        for a,b in zip(np.geomspace(1./high,1./low,num=8)[:-1],np.geomspace(1./high,1./low,num=8)[1:]):
            use=(freq>=a)&(freq<b);selected=use&(dist<=np.radians(5.))
            total=power[use].sum()
            if not total:continue
            sums.append(power[selected].sum()/total)
            ratios.append(sums[-1]/(selected.sum()/use.sum()))
            mom.append(np.sum(power[use]*np.exp(8j*angle[use]))/total)
        allbands[f'{int(low)}-{int(high)}m']=dict(grid_axis_fraction=float(np.mean(sums)),
                         grid_axis_concentration=float(np.mean(ratios)),eightfold_amplitude=float(np.abs(np.mean(mom))))
    sy,sx=np.gradient(z,*pitch)
    allbands['terrain']=dict(height_m=np.percentile(z,[1,50,99]).tolist(),
          slope_degrees=np.percentile(np.degrees(np.arctan(np.hypot(sy,sx))),[10,50,90,99]).tolist(),
          ground_with_slope_under_0_05_degrees=float((np.hypot(sy,sx)<np.tan(np.radians(.05))).mean()))
    return allbands


def rect(z,ids,cent,div):
    edge=np.floor((cent+.5)*div-SIZE/2).astype(int)
    yy,xx=np.indices(tuple(SIZE));y=yy+edge[0];x=xx+edge[1]
    p=ids[y//div[0],x//div[1]]
    assert p.min()>=0
    return z[p,y%div[0],x%div[1]]


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination'])
    old=store/'restart/hill-country/35-65-v2/terrain-and-drainage.npz'
    latest=sorted(HERE.glob('carve_r*/out/HILLS.json'))[-1]
    state=load_json(latest);new=latest.parent/'HILLS.npz'
    if not new.exists():new=store/'restart/hill-country/35-65-v3/terrain-and-drainage.npz'
    assert file_identity(new)==state['packed']
    with np.load(old) as f,np.load(new) as f2:
        for key in ('coords','ruled','marine','subdivision'):
            np.testing.assert_equal(f[key],f2[key])
        cells=f['coords'];ruled=f['ruled'];div=f['subdivision']
        oz=f['height_m'];nz=f2['height_m']
        lat0=float(f['latitude_at_y0']);dlat=float(f['dlat_deg']);dlon=float(f['dlon_deg'])
    lo=cells.min(axis=0);shape=cells.max(axis=0)-lo+1
    ids=np.full(shape,-1,np.int32);ids[tuple((cells-lo).T)]=np.arange(len(cells))
    land=np.zeros(shape,bool);land[tuple((cells[ruled]-lo).T)]=True
    radius=ndimage.distance_transform_edt(np.pad(land,1))[1:-1,1:-1]
    center=np.array(np.unravel_index(radius.argmax(),radius.shape))
    ref=load_json(HERE.parent/'ma33/hillview_r2/out/RELIEF.json')
    assert (center+lo).tolist()==ref['native_center_yx']
    y,x=np.indices(shape);eligible=np.hypot(y-center[0],x-center[1])>=23.
    second=np.array(np.unravel_index(np.where(eligible,radius,0).argmax(),radius.shape))
    crops=[]
    for c in (center,second):
        pitch=[10512070*np.radians(dlat),10512070*np.cos(np.radians(lat0-(c[0]+lo[0])*div[0]*dlat))*np.radians(dlon)]
        cropped_old=rect(oz,ids,c,div);cropped_new=rect(nz,ids,c,div)
        assert np.isfinite(cropped_new).all() and np.ptp(cropped_new)>1.
        crops.append(dict(native_center_yx=(c+lo).tolist(),source_pixels=SIZE.tolist(),pitch_m=pitch,
                          v2=bands(cropped_old,pitch),v3=bands(cropped_new,pitch)))
    yy,xx=np.indices(tuple(SIZE));pitch=[50.,50.]
    aligned=bands(np.cos(xx*50*2*np.pi/410),pitch)['200-650m']['grid_axis_concentration']
    rotated=bands(np.cos((xx*np.cos(np.pi/8)+yy*np.sin(np.pi/8))*50*2*np.pi/410),pitch)['200-650m']['grid_axis_concentration']
    assert aligned>rotated
    write(args.out/'DIRECTIONS.json',dict(status='MEASURED',raw_elevations=True,old=file_identity(old),updated=file_identity(new),
         grid_directions='0, 45, 90 and 135 degrees plus or minus 5 degrees, normalized for available Fourier modes in seven frequency rings',
         calibration_410m_wave=dict(aligned=aligned,rotated_22_5_degrees=rotated),crops=crops))


if __name__=='__main__':
    dispatch(main)
