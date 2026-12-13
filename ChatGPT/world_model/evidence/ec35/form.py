"""Fit local floodplain grades to the two adjoining coasts and test registered relief."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.ndimage import gaussian_filter1d, grey_erosion

from world_model.evidence.la33.alluvium import cut_connected, measures
from world_model.obligations import declared
from world_model.evidence.la33.location import WHOLE,write
import os


def falloff(t):
    t=np.clip(t,0.,1.)
    return 1.-t*t*(3.-2.*t)


def grade(trial,anchor):
    side=np.zeros_like(anchor)
    side[[0,-1]]=True
    z=cut_connected(trial,anchor,side)
    floor=np.where(trial-z>.035,z,1.e6)
    u,v=np.mgrid[-6:7,-6:7]
    slopes=.095*np.hypot(u,v)+.017*(u*u+v*v)
    shaped=np.minimum(trial,grey_erosion(floor,structure=-slopes,mode='nearest'))
    shaped[anchor]=trial[anchor]
    return cut_connected(shaped,anchor,side)


def build(folder):
    declared.require_inside('lp',WHOLE,root=Path(os.environ['CEAROI_ROOT']))
    meta=json.loads((folder/'input.json').read_text(encoding='utf-8'))
    f=meta['frame'];seam=meta['seam']
    with np.load(folder/'input.npz') as p:
        old=p['original'];prev=p['previous'];target=p['target']
    h,w=old.shape
    valid=np.isfinite(target);rows=np.arange(h);cols=np.arange(w)
    delta=target[valid]-old[valid,0]
    interpolated=np.interp(rows,rows[valid],delta)
    baseline=float(np.median(delta))
    contacts=np.zeros(old.shape,bool);contacts[valid,0]=True;contacts[:,-1]=True
    # Keep the earlier qualifying surface where it has independent raw elevation support.
    # Extend the broad grade through the unconstrained field. A geographically narrow
    # transition was previously carrying an unnecessary cross-valley escarpment.
    regimes=[('prior',0,0)] if prev.size else []
    regimes += [('broad',width,sigma) for width,sigma in ((.18,10),(.30,14),(.48,9),(.70,18),(.95,12),(.10,6),(.06,8),(.42,5))]
    boundary=falloff(cols/max(6.,min(w*.04,36.)))
    history=[]
    for label,reacht,sigma in regimes:
        if label=='prior':
            trial=prev.copy()
        else:
            broad=gaussian_filter1d(interpolated,float(sigma),mode='nearest')
            weight=falloff(cols/max(1.,w*reacht))
            # Subdivide the lateral component by scale. Local variation at the measured
            # bank dissipates near the bank; the regional grade crosses the whole reach.
            trial=old+baseline*weight[None,:]+(broad-baseline)[:,None]*falloff(cols/max(18.,w*reacht*.6))[None,:]
            trial+=(interpolated-broad)[:,None]*boundary[None,:]
        trial[valid,0]=target[valid];trial[:,-1]=old[:,-1]
        z=grade(trial,contacts)
        frames,fail=measures(z,f,1)
        # An interior storage seam samples continuous terrain. If a rare abrupt
        # depression exceeds the cross-panel step, sculpt both shoulders locally.
        if np.max(np.abs(z[seam]-z[seam-1]))>.795:
            diff=z[seam]-z[seam-1]
            shift=.5*(diff-np.clip(diff,-.65,.65))
            for off in range(6):
                weight=falloff(off/6.)
                trial[seam-1-off]+=weight*shift
                trial[seam+off]-=weight*shift
            trial[valid,0]=target[valid];trial[:,-1]=old[:,-1]
            z=grade(trial,contacts)
            frames,fail=measures(z,f,1)
        gap=float(np.max(np.abs(z[seam]-z[seam-1])))
        history.append(dict(grade=label,reach=reacht,sigma=sigma,failed=fail,seam=gap,windows=frames))
        if not fail and gap<=.800001:
            np.save(folder/'ground.npy',z)
            write(folder/'form.json',dict(status='PASS',selection=history[-1],history=history))
            return
    write(folder/'form.json',dict(status='HOLD',history=history))


if __name__=='__main__':build(Path(sys.argv[1]))
