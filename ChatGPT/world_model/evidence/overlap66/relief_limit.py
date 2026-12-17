"""Limit a whole connected slope pass once, before distributing its shared gain."""
import numpy as np
from scipy import ndimage as nd
from world_model.evidence.slope64.valley_sides import restore

def medians(z, wet, windows):
    span=nd.maximum_filter(z,21)-nd.minimum_filter(z,21)
    values=[]
    for window in windows:
        s=span[window][10:-10,10:-10]
        dry=~wet[window][10:-10,10:-10]
        y,x=np.indices(s.shape)
        cy,cx=(np.array(s.shape)-1)/2
        for mask in (dry,dry&(y<cy)&(x<cx),dry&(y>cy)&(x>cx)):
            if not mask.any():raise ValueError('No dry support for relief')
            values.append(np.median(s[mask]))
    return np.array(values)

def apply_gain(base, proposal, q, terminal, gain):
    if not 0<gain<=1:raise ValueError('Invalid gain')
    h=np.ascontiguousarray(proposal if gain==1 else base+gain*(proposal-base))
    if gain<1:
        restore(base.ravel(),h.ravel(),q.ravel(),terminal.ravel(),base.shape[1])
    return h

def limit(base, proposal, q, terminal, wet, windows):
    original=medians(base,wet,windows)
    if original.min()<=0:raise ValueError('Nonpositive reference relief')
    def drift(values):return float(np.max(np.abs(values/original-1)))
    raw=medians(proposal,wet,windows)
    gain=min(1.,.008/max(drift(raw),1e-12))
    steps=[]
    for _ in range(6):
        h=apply_gain(base,proposal,q,terminal,gain)
        final=medians(h,wet,windows)
        err=drift(final)
        steps.append([gain,err])
        if err<.01:
            return h,dict(before=original.tolist(),raw=raw.tolist(),after=final.tolist(),
                          initial=drift(raw),drift=err,gain=gain,steps=steps)
        # Medians can move nonlinearly as the controlling cells switch.
        gain*=min(.8,.008/err)
    raise ValueError('Relief guard did not converge')
