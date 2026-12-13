"""Resolve ordinary prototype bed ownership separately from authored fork and water controls."""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from scipy import ndimage as nd
from world_model.safe_io import file_identity,load_json
from ownership import tile_arrays

ATLAS='atlas-63dad9d9932539'

def classified_bed(store,aff,old,slots):
    """Positive ownership requires a signed numerical atlas and bit-exact old bed."""
    h,w=old.shape[1:]
    valid=old[0]!=-9999.
    select=np.zeros((h,w),bool)
    y,x=np.nonzero(valid)
    y0=int(round(-aff.f/50.));x0=int(round(aff.c/50.))
    gy=y+y0;gx=x+x0
    if not len(y):return select
    blocks=np.column_stack((gy//512,gx//512))
    groups=np.column_stack((gy//4096,gx//4096))
    for ry,rx in np.unique(groups,axis=0):
        tag=f'r{"m" if ry<0 else "p"}{abs(ry):03}c{"m" if rx<0 else "p"}{abs(rx):03}'
        path='terrain/fjords/s13/'+ATLAS+'/'+tag+'.npz'
        doc=store/('releases/fjord-'+ATLAS+'-'+tag+'.json')
        if not doc.exists():continue
        assert file_identity(store/path)==load_json(doc)['files'][path]
        group=(groups[:,0]==ry)&(groups[:,1]==rx)
        with ZipFile(store/path) as source:
            members=set(source.namelist())
            for by,bx in np.unique(blocks[group],axis=0):
                ly,lx=by%8,bx%8
                if f'{ly}_{lx}/role.npy' not in members:continue
                use=group&(blocks[:,0]==by)&(blocks[:,1]==bx)
                a,b=y[use],x[use];iy,ix=gy[use]%512,gx[use]%512
                role,bed,slot=tile_arrays(source,ly,lx)
                select[a,b]=(role[iy,ix]==1)&np.isin(slot[iy,ix],slots)&(bed[iy,ix]==old[0,a,b])&(old[1,a,b]==0.)
    return select

def pins(aff,shape,paths,features,p,available):
    anchor=np.zeros(shape,bool)
    for rec in features:
        if rec['role']>4:continue
        i=rec['i'];a,b=p['feature_offsets'][i:i+2]
        st=p['chainage_m'][a:b]
        forks=p['parent_station_m'][(p['parent_index']==i)&(p['source_role']<=4)]
        path=paths[str(i)]
        st=np.unique(np.clip(np.r_[st,forks],path[0,0],path[-1,0]))
        x=np.interp(st,path[:,0],path[:,1]);y=np.interp(st,path[:,0],path[:,2])
        r=np.floor((aff.f-y)/50.).astype(int);c=np.floor((x-aff.c)/50.).astype(int)
        inside=(r>=0)&(r<shape[0])&(c>=0)&(c<shape[1])
        anchor[r[inside],c[inside]]=True
    return anchor & available

def fixed_section(bank,old,fixed):
    if not fixed.any():return bank
    margin=np.full(bank.shape,-50000.)
    for depth,radius in [(0.,260.),(8.,310.),(25.,500.),(55.,820.),(85.,1040.),(120.,1370.)]:
        witness=fixed&(old<-depth)
        if witness.any():
            margin=np.maximum(margin,radius-nd.distance_transform_edt(~witness)*50.)
    return np.logaddexp(bank/160.,nd.gaussian_filter(margin,3.1)/160.)*160.

def fit(bed,wet,fixed,old):
    # Multiscale correction from the reviewed v4 bed-fitting operator.
    if not fixed.any():return bed
    if not np.all(wet[fixed]):raise ValueError('Fixed submerged controls miss their wet cross section')
    distance=nd.distance_transform_edt(~fixed);bank=nd.distance_transform_edt(wet)
    for width in (25.,10.,4.,1.4):
        residual=np.where(fixed,old-bed,0.)
        denominator=nd.gaussian_filter(fixed.astype(float),width)
        correction=nd.gaussian_filter(residual,width)/np.maximum(denominator,1.e-10)
        t=np.clip(bank/np.maximum(1.,.48*distance),0.,1.)
        reach=t*t*(3.-2.*t)*np.exp(-.5*(distance/(width*1.5))**2)
        bed=np.where(wet,np.minimum(-.002,bed+reach*correction),bed)
    bed[fixed]=old[fixed]
    return bed
