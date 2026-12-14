"""Recover low banks and give filled floodplain hollows a variable fall."""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, maximum_filter, minimum_filter
from .alluvial_corridor import contributing_cells
from .floodplain import ease
from .valley_landscape import drain, fabric


def rebuild(z, wet, axis, station, levels, radius, depth, seam, pitch, seed):
    """Use wet-edge distance for banks and catchment area for tributary gaps.

    Lengths and heights in metres. Parameters are experimental. The caller
    enforces district routing after blending back to the unchanged perimeter.
    """
    y, x = np.indices(z.shape)
    water = levels[station]
    rise = z - water
    off = np.hypot(y-axis[station, 0], x-axis[station, 1])*pitch - radius[station]
    weight = ((1-ease((off-2350)/1050)) * (1-ease((rise-45)/30))
              * ease(np.minimum(x, z.shape[1]-1-x)*pitch/1200))
    rng = np.random.default_rng(seed)
    def field(*scales):
        return fabric(z.shape, pitch, rng, scales)

    # Leave receiving points open, without lowering a whole reach to their level.
    area = contributing_cells(np.where(wet, water, z), wet)*pitch**2
    mouths = wet & (area >= 1.e6)
    opening = ease((distance_transform_edt(~mouths)*pitch-50)/95) if mouths.any() else 1.
    dist = np.maximum(0., (distance_transform_edt(~wet)-1)*pitch)
    belt = np.tanh(field((890,.85), (270,.5), (100,.2)))
    width = 325 + 125*belt
    crest = (9. + 3.5*belt) * opening * (1-ease(dist/width))

    # Broad uneven deposits break up the former spill flats. Shorter lobes
    # concentrate at their margins, tapering into already dissected ground.
    n = 2*max(1, round(100/pitch))+1
    span = maximum_filter(z,n)-minimum_filter(z,n)
    quiet = gaussian_filter(1-ease(span/6), 145/pitch)
    lobes = field((455,.8), (175,.65), (80,.28))
    shoulders = field((230,.7), (95,.45))
    relief = (3.8 + 2.9*np.tanh(lobes*1.4) + 1.35*np.tanh(shoulders))
    deposit = ease(dist/205)*(.19+1.32*quiet)*np.maximum(0., relief)
    proposal = np.where(wet, water, np.maximum(z+deposit, water+crest))
    # Raise from the spill path with a finite variable slope, not a level fill.
    grade = .0005 + weight*(pitch/50)*(.33+.17*np.tanh(shoulders)+.12*quiet)
    graded = drain(np.pad(proposal,1), np.pad(np.ones_like(wet),1),
                   np.pad(wet,1), np.pad(grade,1))[1:-1,1:-1]
    # Deposit above the connected grade. A spill fill applied after a low
    # deposit can bury the entire landform. Keep inherited shoulders above
    # the fill and leave convergent paths between the lobes.
    fill = np.maximum(0., graded-z)
    base = z + gaussian_filter(np.where(wet,0.,fill), 175/pitch)
    field_height = np.maximum(graded, base)
    flow = gaussian_filter(np.log1p(area/50000.), 65/pitch)
    support = (1-ease(flow/2.4))*ease(dist/165)
    tongues = ease((lobes+.32*shoulders+.28)/1.32)
    caps = (13.+4.*np.tanh(shoulders))*tongues
    added = support*(.36+quiet)*caps
    result = field_height + added
    return np.where(wet, z, z+weight*(result-z))
