"""Round the two grade changes per bed without averaging neighboring terrain cells."""
import numpy as np

def rounded_phase(q, half_width=.14):
    shelf=.68
    gentle=.18
    steep=(1-gentle*shelf)/(1-shelf)
    if not (0 < half_width < min(shelf,1-shelf)/2):
        raise ValueError('Transition windows must be positive and disjoint')
    q=np.asarray(q)
    if not np.all((q>=0)&(q<1)):
        raise ValueError('Expected phase in [0,1)')
    old=np.where(q<shelf,gentle*q,gentle*shelf+(q-shelf)*steep)
    # Integrating a triangular kernel against a linear hinge gives this
    # compact cubic correction. Opposite jumps at the two contacts cancel
    # over a full period. Values and first two derivatives join continuously.
    def hinge_delta(distance):
        return np.maximum(half_width-distance,0.)**3/(6*half_width**2)
    return old+(steep-gentle)*(hinge_delta(abs(q-shelf))-hinge_delta(np.minimum(q,1-q)))
