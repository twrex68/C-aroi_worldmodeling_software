"""Fit unsampled shore cells to the registered planform, tide and local signed soundings."""
import numpy as np
from scipy import ndimage as nd
from build import NO
from form import fabric

def factor(x):
    q=np.clip(x,0.,1.)
    return q*q*(3.-2.*q)

def revise(data,source,accepted,geo,aff,control):
    area=data.shape[1:];covered,mapped,weight=control.classify(aff,area)
    stage=source[1];old=source[0]!=NO;ref=accepted[0]!=NO;oldwet=stage!=NO
    exact=(weight>=1.)
    if np.any(exact&old&(oldwet!=mapped)):raise ValueError('Known older control disagrees inside the signed redrawing')
    # In the outer 8-native-cell registration taper, measured samples keep their
    # numerical owner. Inside the drawn bounds the author supplied the waterline.
    marine=np.where(covered,mapped,data[1]!=NO);marine[old]=oldwet[old]
    dsea=nd.distance_transform_edt(marine)*50.-25.;dland=nd.distance_transform_edt(~marine)*50.-25.
    rr,cc=np.indices(area);xx=aff.c+(cc+.5)*50.;yy=aff.f-(rr+.5)*50.
    belt,ribs,slabs,edges=fabric(xx,yy)
    # Extend soundings only along the same four-connected basin, up to the same
    # 26 km limit already used by the regional marine constructor.
    labels,n=nd.label(marine);bed=data[0].astype(float).copy()
    for label in np.unique(labels[covered&marine]):
        if not label:continue
        body=labels==label;where=body&covered&~old&~ref
        if not where.any():continue
        donors=body&oldwet&(stage==0.)
        if not donors.any():raise ValueError('Registered wet component lacks a signed bed')
        distance,nearest=nd.distance_transform_edt(~donors,return_indices=True);distance*=50.
        if distance[where].max()>26000:raise ValueError('Registered bay exceeds its signed local bed domain')
        depth=nd.gaussian_filter(-source[0][tuple(nearest)],9.)
        wetshape=np.maximum(0.,dsea)
        ramp=-np.expm1(-wetshape/(470.+75.*ribs))
        sound=depth+.00035*distance+6.*belt+2.*slabs
        model=-np.maximum(.04,ramp*np.maximum(1.,sound))
        present=(data[1]==0.)&(data[0]!=NO)
        taper=factor((wetshape-150.)/1050.)*present
        bed[where]=((1.-taper)*model+taper*data[0])[where]
    dry=covered&~marine&~old&~ref
    depth=np.maximum(0.,dland)
    model=(.115+.035*belt+.02*ribs)*depth+(.20+.07*slabs)*depth*(-np.expm1(-depth/400.))
    drybase=(data[0]!=NO)&(data[1]==NO)
    blend=factor((depth-75.)/900.)*drybase
    bed[dry]=np.maximum(.01,((1.-blend)*model+blend*data[0])[dry])
    exposed=covered&~old&~ref
    data[0,exposed]=bed[exposed].astype('float32');data[1,exposed]=np.where(marine[exposed],0.,NO)
    data[:,covered&old]=source[:,covered&old]
    data[:,ref]=accepted[:,ref]
    return covered,marine,exact
