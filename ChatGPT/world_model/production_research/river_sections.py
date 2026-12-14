"""Local alluvial sections around a prescribed descending river axis."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from .floodplain import bend_frame, ease


def sections(axis, station, points, bed, wet, stage, radius, depth, pitch, share):
    """Shape a local set of samples using paired valley walls and curvature.

    Coordinates are in pixels. Lengths and elevations are metres. The caller
    provides a taper to protected boundaries. The centreline is fixed.
    """
    path = np.asarray(axis,float)*pitch
    arc = np.r_[0., np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    u = np.arange(0.,arc[-1]+pitch,pitch)
    frame = bend_frame(path,pitch)
    j = station
    offset = points*pitch-path[j]
    d = np.linalg.norm(offset,axis=1)
    side = np.where((offset*frame[j,:2]).sum(axis=1)>=0,1.,-1.)
    h = bed-stage[j]
    r = radius[j]
    def spread(values, length):
        v = np.bincount(np.rint(arc[j]/pitch).astype(int),weights=values,minlength=len(u))
        return np.interp(arc,u,gaussian_filter1d(v,length/pitch,mode='constant'))
    def mean(value, weight, length):
        return spread(value*weight,length)/np.maximum(spread(weight,length),1.e-9)

    # Assess both walls separately. Open low benches admit a broader wetted
    # section. Higher, resistant banks constrict the flow.
    band = (~wet)*np.exp(-.5*((d-2.45*r)/(1.05*r))**2)
    walls = [mean(np.clip(h,0,45),band*(side==s),270.) for s in (1,-1)]
    level = .5*(walls[0]+walls[1])
    regional = np.interp(arc,u,gaussian_filter1d(np.interp(u,arc,level),1700/pitch))
    # Shift scour downstream of the apex and expose the inside bar.
    curve = np.interp(arc-160.,arc,frame[:,2])
    response = np.tanh((regional-level)/3.8 + .55-1.6*abs(curve))
    bias = .19*np.tanh((walls[1]-walls[0])/6.)-.21*curve
    ratio = np.clip(1.06+.43*response[j]+side*bias[j],.66,1.69)
    width = r*(1+share*(ratio-1))
    new = np.where(share>0,d<width,wet)
    t = np.minimum(1,d/width)
    outer = -side*curve[j]
    # Skew the submerged section, then balance the local water volume
    # against the inherited reach. Account for rasterised width changes.
    shape = (1-.86*t**2)*np.exp(1.45*outer*np.sin(np.pi*t))
    mutable = (share>0)&(d>0)
    trial = depth[j]*shape
    scale = np.clip(spread(np.where(wet&mutable,-h*share,0.),260.) /
                    np.maximum(spread(trial*share*(new&mutable),260.),1.e-9),.52,1.95)
    submerged = np.maximum(.12,trial*scale[j])
    # Extend the cut into a steep outer bank and a sloping inside shelf.
    gap = np.maximum(0.,d-width)
    bank = (10.5+6.*outer)*ease((gap+.45*pitch)/(105.-50.*outer))
    target = np.where(new,-submerged,bank)
    blend = share*(1-ease((gap-65.)/165.))
    result = np.where(new!=wet,target,h+blend*(target-h))
    z = np.where(mutable&(blend>0),stage[j]+result,bed)
    return z, new, width
