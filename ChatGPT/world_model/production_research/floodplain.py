"""Bank relief on a fixed channel. Positions in metres, in row-column order."""
import numpy as np
from scipy.ndimage import gaussian_filter1d


def bend_frame(axis, pitch):
    """Estimate a signed normal and bend strength from a sampled river."""
    path = np.asarray(axis, float)
    arc = np.r_[0., np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    if len(path) < 3 or pitch <= 0 or np.any(np.diff(arc) <= 0):
        raise ValueError('Need a sampled path with distinct consecutive points')
    u = np.arange(0., arc[-1]+pitch, pitch)
    uniform = np.column_stack([np.interp(u, arc, v) for v in path.T])
    smooth = gaussian_filter1d(uniform, 350/pitch, axis=0, mode='nearest')
    tangent = np.gradient(smooth, axis=0)
    tangent /= np.maximum(np.linalg.norm(tangent, axis=1, keepdims=True), 1.e-9)
    normal = np.column_stack([tangent[:, 1], -tangent[:, 0]])
    curvature = (np.gradient(tangent, pitch, axis=0)*normal).sum(axis=1)
    bend = np.tanh(3000*gaussian_filter1d(curvature, 600/pitch))
    return np.column_stack([np.interp(arc, u, a) for a in (*normal.T, bend)])


def ease(x):
    t = np.clip(x, 0., 1.)
    return t*t*(3.-2.*t)


def banks(height, stage, offset, lateral, bend, radius, fabric, weight):
    """Outer banks rise faster. Inside bars occupy the sheltered bend.
    Floodplain texture comes from the same inherited relief as the upland.
    Offset is measured from the water edge. Weight limits the study extent.
    """
    w = np.clip(fabric, -2., 2.)
    inside = np.tanh(lateral/radius*2)*bend
    scale = radius*np.exp(.31*w+.65*inside)
    distance = np.maximum(0., offset)
    toe = (.82-.64*inside)*np.exp(-distance/(2*scale))
    crest = (1.85-.85*inside+.32*w)*(1-np.exp(-distance/(.64*scale)))
    levee = crest*np.exp(-distance/(4.6*scale))
    apron = (2.3+.68*w)*(1-np.exp(-distance/(6*scale)))
    bar = .55*np.maximum(0., inside)*np.exp(-((distance/scale-1.9-.48*w)/.86)**2)
    share = weight*(1-ease((distance/scale-4)/13))
    target = stage+np.maximum(.12, toe+levee+apron+bar)
    return np.where((offset>=0)&(share>0), height+share*(target-height), height)

def spread_bend(rows, cols, curvature, pitch):
    """Blend the bend forcing across competing nearest-station regions.
    Apply before constructing relief so the channel and land retain detail.
    Supply the complete support including a four-sigma halo at tile cuts.
    """
    from scipy.ndimage import gaussian_filter
    ij = rows-rows.min(), cols-cols.min()
    mask = np.zeros(tuple(int(a.max())+1 for a in ij))
    mask[ij] = 1.
    force = np.zeros_like(mask)
    force[ij] = curvature
    def blur(field):
        return gaussian_filter(field, 690./pitch, mode='constant')[ij]
    return blur(force)/blur(mask)
