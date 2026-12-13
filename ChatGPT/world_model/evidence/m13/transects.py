"""Matched transects. Section peaks and troughs are proxies for divides and draws."""
import numpy as np
from scipy.signal import find_peaks,peak_widths
from scipy.ndimage import gaussian_filter1d
from show106 import grid

def metrics(z,ns,ew):
    out={}
    for name,sign in [('crest',1),('draw',-1)]:
        rows=[]
        for a,d,c in [(z,ew,ns),(z.T,ns,ew)]:
            for row in a[::round(500/c)]:
                y=gaussian_filter1d(sign*row,80/d)
                k,p=find_peaks(y,distance=400/d,prominence=100,wlen=2*round(2000/d)+1)
                if not k.size:continue
                widths=peak_widths(y,k,rel_height=.5,prominence_data=(p['prominences'],p['left_bases'],p['right_bases']))[0]
                rows.extend(zip(p['prominences'],widths*d,np.r_[np.nan,np.diff(k)*d]))
        out[name]=dict(n=len(rows),median_prominence_width_spacing_m=np.nanmedian(rows,axis=0).tolist())
    return out

def compare(g):
    d=g['D']
    def crop(z):return grid(g,z,[1564,2417],[1581,2452])
    base=g['z'].copy()
    a=dict(original=crop(base))
    with np.load(d/'build_r3/out/SURFACE.npz') as f:
        for key in ('structure','before','height'):
            base[g['stamp']]=f[key]
            a[key]=crop(base)
    with np.load(d/'gis_r1/out/graham.npz') as f:a['graham']=f['height']
    g['save']('TRANSECTS.json',{k:metrics(z,g['ns'],g['ew'][g['core'][0]]) for k,z in a.items()})

