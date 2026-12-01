"""Manufactured tectonic structure, not a drainage network or height noise.

Resolved folds, thrust culminations and fault displacements provide actual
three-dimensional rock bodies before weathering, transport and river incision.
No valley centerline or repeated dendritic pattern is supplied.
"""
import numpy as np

def geology(g,family):
    x,y=g.x_of_node,g.y_of_node;sx=x.max();sy=y.max();v=y/sy
    front=sx*(.42+.065*np.sin(4.1*v+.4)+.035*np.sin(8.0*v-1.3))
    shoulder=.5*(1+np.tanh((x-front)/(sx*.05)))
    def fold(axis,width,amplitude,envelope):
        dx=x-axis;w=np.where(dx<0,width,width*.65)
        return amplitude*np.exp(-(dx/w)**2)*envelope
    primary=fold(sx*(.69+.065*np.sin(3.1*v+.2)),sx*.12,1750.,.82+.18*np.cos(4.8*v-.4))
    frontal=fold(sx*(.49+.055*np.sin(4.2*v-1.0)),sx*.09,1000.,.75+.25*np.cos(5.4*v+1.2))
    inner=fold(sx*(.88-.045*np.sin(3.7*v+.8)),sx*.10,1400.,.7+.3*np.cos(4.1*v-1.5))
    # Fault throws move every material horizon, not just the ground surface.
    fault=shoulder*(60*np.tanh((y-.30*sy-.12*x)/90.)
        -45*np.tanh((y-.72*sy+.08*x)/110.))
    base=50+.005*x
    fractured=np.ones_like(x)
    # Sparse explicit joint/fault families, bent with the folded rock. They
    # alter strength. They do not imprint a synthetic river height pattern.
    unfolded_x=x-.035*sx*np.sin(3.3*v+.4)
    planes=((.21,.17,65),(.33,-.19,70),(.48,.35,55),(.61,-.27,80),(.76,.22,60),(.90,-.11,75))
    for offset,tilt,width in planes:
        distance=np.abs(unfolded_x-offset*sx-tilt*(y-sy/2))/np.sqrt(1+tilt*tilt)
        fractured+=.8*np.exp(-(distance/width)**2)
    if family=='sharp_alpine':
        bed=base+primary+frontal+inner+fault
        uplift=(primary+frontal+inner)/max(primary+frontal+inner)
        p=dict(uplift=.0015,diffusivity=.006,critical=1.45,base_k=4e-5,soil=.2,production=.000012,lateral_k=6e-5)
    elif family=='hill_plain':
        bed=base+.10*primary+.15*frontal+.07*inner+.20*fault
        uplift=(bed-base)/max(bed-base)
        p=dict(uplift=.0001,diffusivity=.15,critical=.7,base_k=1.2e-4,soil=1.2,production=.00012,lateral_k=8e-5)
    else:
        broad_fold=110*np.exp(-((x-.70*sx)/(.31*sx))**2)*np.cos(3.5*v-.4)
        bed=base+850*shoulder+fault+broad_fold*shoulder
        uplift=shoulder
        p=dict(uplift=.0004,diffusivity=.015,critical=1.6,base_k=5e-5,soil=.5,production=.000025,lateral_k=5e-5,
            _strata_datum=base+fault+broad_fold*shoulder)
    p['structure_version']=2
    return bed,uplift,fractured,p
