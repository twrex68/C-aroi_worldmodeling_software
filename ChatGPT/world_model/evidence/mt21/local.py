"""Audit the same footprints across C-019, C-020 and C-021."""
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
from show106 import shade,BG,ACC,INK,label

def examine(g,crop,final):
    dy,dx=g['ns'],g['ew'][g['core'][0]]
    sets=[crop(g['older']),crop(g['prior']),crop(final)]
    def rms(a):return float(np.sqrt(np.mean(a**2)))
    def blur(z,r):return gaussian_filter(z,(r/dy,r/dx))
    residual=[z-blur(z,350) for z in sets]
    local=[np.sqrt(blur(r*r,740)) for r in residual]
    masks={'smooth':local[1]<30,'rugged':local[1]>55,'all':np.ones_like(local[1],bool)}
    info={}
    for name,mask in masks.items():
        info[name]=dict(n=int(mask.sum()),rms_m=[rms(r[mask]) for r in residual],
            below30_pct=[float(100*np.mean(a[mask]<30)) for a in local])
    info['coarse_rms_change_m']=rms(blur(sets[2]-sets[1],1500))
    info['changed_in_stamp']=int(np.sum(g['prior']!=final))
    info['repeated_directions']=[]
    for z in sets:
        y,x=np.gradient(z,dy,dx)
        sl=np.hypot(x,y)
        dirs=np.degrees(np.arctan2(y,x))%180
        # Share of sloping cells within 4 degrees of a raster direction.
        diag=np.degrees(np.arctan2(dy,dx))
        diff=np.minimum.reduce([abs(dirs-a) for a in [0,diag,90,180-diag,180]])
        info['repeated_directions'].append(float(np.mean(diff[sl>.22]<4)*100))
    im=Image.new('RGB',(2240,1620),BG)
    label(im,44,21,'Stamp 106    /    Where the spurs stopped',44,True)
    label(im,45,93,'Upper central shoulder    •    Same 15 × 13 km window    •    North up    •    Northwest light above, southeast below',25)
    for i,z in enumerate(sets):
        x=44+730*i
        label(im,x,165,['C-019    /    Earlier relief','C-020    /    Smooth shoulder','C-021    /    New tributaries'][i],29,True,ACC if i==2 else INK)
        for row,light in enumerate([1,-1]):
            a=shade(z,dy,dx,light)[70:330,260:618]
            im.paste(Image.fromarray(a).resize((690,598),Image.Resampling.LANCZOS),(x,230+row*632))
    label(im,44,1510,'The same elevations drive both lighting directions. No river lines or vertical exaggeration.',24)
    im.save(g['out']/'SHOULDER.png')
    im.resize((1120,810),Image.Resampling.LANCZOS).save(g['out']/'shoulder_small.png')
    g['save']('LOCAL.json',info)
