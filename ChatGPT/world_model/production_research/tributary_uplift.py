"""Resolve tributary grades on the boundary between uplift and an existing bed."""
import numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter, distance_transform_edt
from .valley_refinement import _graph, ramp


@njit
def _grade(order,to,area,bed,locked,w,dy,dx,reach):
    # Start at the first protected bed sample downstream. Integrate
    # upstream. Smaller tributaries can sustain a steeper grade.
    level=bed.copy()
    length=np.zeros(bed.size)
    joined=locked.copy()
    for i in order[::-1]:
        j=to[i]
        if locked[i] or not joined[j]:
            continue
        ds=np.hypot((i//w-j//w)*dy,(i%w-j%w)*dx)
        length[i]=ds+length[j]
        if length[i]>3.4*reach:
            continue
        joined[i]=True
        slope=.16+.45/(1.+(area[i]/(.12*reach*reach))**.65)
        level[i]=level[j]+ds*slope
    return level,length


def tributary_grade(bed,to,editable,spacing,reference,proposal,floor,reach=1350.):
    """Constrain excess tributary uplift relative to the protected bed.

    Provide a descending reference graph covering the full catchment.
    Return a proposal for final bank grading, routing and verification.
    """
    if not floor.any():
        return proposal.copy()
    step=np.array(spacing,float)
    ids=np.flatnonzero(to.ravel()!=np.arange(bed.size))
    order=ids[np.argsort(-bed.ravel()[ids])]
    area=np.full(bed.size,float(step.prod()))
    _graph(order,to.ravel(),area)
    level,length=_grade(order,to.ravel(),area,bed.ravel(),floor.ravel(),
                        bed.shape[1],*step,reach)
    area=area.reshape(bed.shape)
    length=length.reshape(bed.shape)
    excess=np.maximum(0.,reference-level.reshape(bed.shape))
    # Suppress branches originating on the face. Carry only supported
    # flow from larger catchments across the wall.
    dist=distance_transform_edt(~floor,sampling=step)
    feeding=ramp((area/reach**2-.035)/.20)*ramp(length/(.30*reach))
    feeding*=ramp((3.4*reach-length)/reach)
    def blur(a,scale):
        return gaussian_filter(a,scale*reach/step)
    deficit=.135*reach*np.tanh(excess/(.135*reach))
    def distribute(s):
        return blur(deficit*feeding,s)/(blur(feeding,s)+.16*np.sqrt(step.prod())/(s*reach))
    loss=.60*distribute(.085)+.85*distribute(.205)
    # Leave the original high interfluves standing. Do not push
    # local low points further below their computed longitudinal grade.
    side=ramp(dist/(.27*reach))*ramp(2.2-dist/reach)
    side*=ramp((distance_transform_edt(editable,sampling=step)-2*step.max())/(.32*reach))
    strength=blur(ramp((reference-blur(reference,.42)+.14*reach)/(.24*reach)),.12)
    change=side*(.52+.48*strength)*(.58*blur(loss,.43)-loss)
    # Treat the transferred uplift as a proposed ceiling. Enforce
    # the connected cuts and propagate their slope limits into
    # the spurs. Permit the steepness of existing bed transitions.
    from .uplift_valley import limit_uplift
    result=proposal+change
    mask=editable&~floor&(side>0.)
    lower=np.minimum(result,proposal-.13*reach)
    upper=result.copy()
    gy,gx=np.gradient(proposal,*step)
    grade=np.maximum(.78,np.hypot(gy,gx)+.10)
    lower[~mask]=upper[~mask]
    limit_uplift(result,mask,lower,upper,grade,side,*step)
    result[floor|~editable]=bed[floor|~editable]
    return result

