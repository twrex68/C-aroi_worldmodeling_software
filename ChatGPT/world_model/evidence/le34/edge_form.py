"""Fit the actual opposing alluvial terrain while preserving the surveyed eastern coastal approach."""
import os,sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d,grey_erosion
from world_model.evidence.la33.alluvium import cut_connected,measures
from world_model.safe_io import load_json
from world_model.evidence.la33.location import WHOLE,write
from world_model.obligations import declared

def fit(z,west,frame):
    h,w=z.shape
    valid=np.isfinite(west);delta=west-z[:,0]
    i=np.arange(h)
    # Continue the grade at the two ends of a partial contact over a rounded shoulder.
    nearest=np.interp(i,i[valid],delta[valid])
    distance=np.min(np.abs(i[:,None]-i[valid]),axis=1)
    along=np.exp(-(distance/28.)**2)
    broad=gaussian_filter1d(nearest,9,mode='nearest')*along
    t=np.arange(w)/(w-1)
    for reach in (.85,.55,.98):
        broad_t=np.minimum(t/reach,1.)
        taper=1.-broad_t**2*(3.-2.*broad_t)
        s=np.minimum(np.arange(w)/min(max(26.,w*.07),94.),1.)
        short=1.-s*s*(3.-2.*s)
        trial=z+broad[:,None]*taper[None,:]+(along*nearest-broad)[:,None]*short[None,:]
        trial[valid,0]=west[valid];trial[:,-1]=z[:,-1]
        # Both already-built contact faces carry strict, independently traceable drainage.
        anchor=np.zeros(trial.shape,bool);anchor[:,-1]=True;anchor[valid,0]=True
        side=np.zeros_like(anchor);side[[0,-1]]=True
        carved=cut_connected(trial,anchor,side)
        thalweg=np.where(trial-carved>.035,carved,1.e6)
        u,v=np.mgrid[-6:7,-6:7]
        banks=grey_erosion(thalweg,structure=-(.095*np.hypot(u,v)+.017*(u*u+v*v)),mode='nearest')
        terrain=np.minimum(trial,banks);terrain[anchor]=trial[anchor]
        terrain=cut_connected(terrain,anchor,side)
        windows,failed=measures(terrain,frame,1)
        if not failed:return terrain,windows,[],reach
    return terrain,windows,failed,reach

if __name__=='__main__':
    declared.require_inside('lp',WHOLE,root=Path(os.environ['CEAROI_ROOT']))
    tmp=Path(sys.argv[1]);f=load_json(tmp/'frame.json')
    with np.load(tmp/'input.npz') as p:z,w,fail,reach=fit(p['z'],p['west'],f)
    np.save(tmp/'fitted.npy',z);write(tmp/'fit.json',dict(windows=w,failed=fail,reach=reach))
