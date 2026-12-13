"""Taper grade breaks where actual tributary profiles cross resistant ledges."""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter


def grade_jump(z, triples):
    i,j,k,dij,djk = triples
    return (z.flat[i]-z.flat[j])/dij - (z.flat[j]-z.flat[k])/djk


def locate_crossings(z, receiver, area, wall, wet, q, contact, spacing, thickness,
                     first_river, trunk):
    i = np.flatnonzero((area >= 24) & (area <= 2400))
    j, k = receiver[i], receiver[receiver[i]]
    ij = np.asarray(np.unravel_index(j,z.shape)) - np.asarray(np.unravel_index(i,z.shape))
    jk = np.asarray(np.unravel_index(k,z.shape)) - np.asarray(np.unravel_index(j,z.shape))
    dij = 50 * np.hypot(*ij)
    djk = 50 * np.hypot(*jk)
    take = ((dij > 0) & (dij < 71) & (djk > 0) & (djk < 71) & (i != k) &
            wall.flat[j] & (first_river[j] != 0) & (trunk[j] == 0))
    cyclic = (~wet) & (q <= contact)
    take &= cyclic.flat[i] & cyclic.flat[j] & cyclic.flat[k]
    crosses = (np.floor(q.flat[i]/spacing) != np.floor(q.flat[k]/spacing))
    crosses |= np.floor((q.flat[i]-thickness)/spacing) != np.floor((q.flat[k]-thickness)/spacing)
    triples = tuple(a[take & crosses] for a in (i,j,k,dij,djk))
    sharp = np.abs(grade_jump(z,triples)) >= .30
    triples = tuple(a[sharp] for a in triples)
    if not len(triples[0]):
        raise ValueError("No native tributary crossings qualify")
    return triples


def tapered_crossing_shift(z, triples):
    i,j,k,dij,djk = triples
    # Correct the center toward the linearly graded profile through its two
    # neighbors. Average the elevations implied by converging upstream arms.
    middle_shift = grade_jump(z,triples) * (dij*djk)/(dij+djk)
    center = np.bincount(j, weights=middle_shift, minlength=z.size)
    count = np.bincount(j, minlength=z.size)
    center = np.divide(center, count, out=np.zeros_like(center), where=count>0).reshape(z.shape)
    distance,nearest = distance_transform_edt(count.reshape(z.shape)==0, return_indices=True)
    # Blend the longitudinal correction into shoulders with the intermediate
    # wavelength relief. No change applies beyond 500 m from the stream cut.
    fade = np.clip(1-distance/10,0,1)
    fade = fade*fade*(3-2*fade)
    along = center[tuple(nearest)] * np.exp(-0.5*(distance/1.35)**2)
    shoulders = gaussian_filter(z,4.5)-gaussian_filter(z,0.85)
    return fade*(0.8*along+0.9*shoulders), distance
