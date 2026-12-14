"""Drainage-guided relief for existing river plains. Distances in metres."""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, maximum_filter, minimum_filter
from .alluvial_corridor import contributing_cells
from .floodplain import ease


def refine(z, wet, water, pitch, active):
    """Return a proposed surface and local minimum rise for priority flooding.

    active is a continuous edit mask supplied by the caller. Catchments
    truncate at the input perimeter. No preferred channel orientation.
    """
    if not wet.any() or pitch <= 0:
        raise ValueError("A receiving channel and positive pitch are required")
    if not (z.shape == wet.shape == water.shape == active.shape):
        raise ValueError("Mismatched fields")
    mask = np.where(wet, 0., np.clip(active, 0., 1.))
    distance = distance_transform_edt(~wet)*pitch
    def smooth(a, length):
        return gaussian_filter(a.astype(float), length/pitch)

    area = contributing_cells(np.where(wet, water, z), wet)*pitch**2
    # Fractional coverage smooths the transition as a tributary grows.
    def influence(scale, width):
        source = wet | (area >= scale)
        d = distance_transform_edt(~source)*pitch
        return smooth(np.exp(-.5*(d/width)**2), .32*width)
    small = influence(55000., 95.)
    large = influence(360000., 220.)
    # Concentrate relief in undissected terrain. Keep existing high spurs.
    n = 1 + 2*max(1, round(100/pitch))
    span = maximum_filter(z,n)-minimum_filter(z,n)
    quiet = smooth(1-ease((span-1.)/10.), 130.)
    interior = ease((distance-pitch)/175.)
    # Lower swales relative to shoulders on both sides of the tributary.
    # Use two scales so smaller branches feather into the main collector.
    shoulders = 8.*(smooth(small,180.)-small) + 11.*(smooth(large,390.)-large)
    uplift = (1.5+shoulders)*(.52+quiet)*interior
    mouths = wet & (area >= 1.e6)
    clearance = ease((distance_transform_edt(~mouths)*pitch-pitch)/120.) if mouths.any() else 1.
    bank = (8.+2.*(1.-smooth(large,320.)))*clearance*(1-ease((distance-pitch)/160.))
    target = np.maximum(water+bank, z+uplift)
    proposed = np.where(mask>0, z+mask*(target-z), z)
    grade = .0005 + mask*interior*pitch*(.0025+.008*quiet)*(.45+.8*(1-small))
    return proposed, grade
