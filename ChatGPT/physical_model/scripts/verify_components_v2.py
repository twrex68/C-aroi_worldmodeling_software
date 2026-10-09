"""Check accelerated labeling against the existing raster-order implementation."""
import numpy as np
from c1_registration_review_v1 import components as reference
from connected_components_v2 import components

rng=np.random.default_rng(240)
for shape in ((1,1),(3,1),(1,8),(10,13),(41,57)):
    for diagonal in (False,True):
        for wrap in (False,True):
            for fill in (0.,.25,.6,1.):
                mask=rng.random(shape)<fill
                a,sa=reference(mask,diagonal,wrap)
                b,sb=components(mask,diagonal,wrap)
                np.testing.assert_array_equal(a,b)
                np.testing.assert_array_equal(sa,sb)
print("80 label/connectivity comparisons passed")
