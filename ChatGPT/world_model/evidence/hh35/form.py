"""Keep the R19 relief amplitude within its signed range across a continuous foothill-to-plain fade."""
import numpy as np

from world_model.evidence.hd35.form import collector,drainage,eased,neighbors,raw_land as alluvial,saddle_smoothing
from realism import gradnoise,rock


def raw_land(y,x,base,coast,hill,curve,head,chainage,tree):
    hill=np.clip(hill,0.,1.)
    # The adjoining alluvium supplies the freely varying grade at the exterior of the hill country.
    apron,bottom=alluvial(y,x,base,coast,np.ones_like(hill),curve,head,chainage,tree)
    a=y+1.05*gradnoise(y,x,8.3,.41,183)
    b=x+1.25*gradnoise(y,x,11.2,-.69,373)
    broad=rock(a,b)
    weathered=8.*gradnoise(a,b,2.65,.84,117,1.42)+2.3*gradnoise(a,b,.72,-.64,673)
    variation=98.*np.tanh((1.13*broad+weathered)/98.)
    surface=apron+hill*(base+variation-apron)
    lower=bottom+hill*(base-100.-bottom)
    return np.maximum(surface,lower),np.maximum(.004,lower)
