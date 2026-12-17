"""Paired aligned hollows in the native ground. No drainage input."""
import numpy as np
from scipy.ndimage import convolve


def parallel_hollows(h,mask):
    marked=np.zeros_like(mask)
    for dy,dx in ((0,1),(1,0),(1,1),(1,-1)):
        n=7 if dx*dy else 9
        kernel=(np.eye(n,dtype=int)[::dx] if dy*dx else
                np.ones((n if dy else 1,n if dx else 1),int))
        a=np.roll(h,(dx,-dy),(0,1))
        b=np.roll(h,(-dx,dy),(0,1))
        low=(np.minimum(a,b)>h+.20)&mask
        low[[0,-1],:]=False
        low[:,[0,-1]]=False
        centre=convolve(low.astype('u1'),kernel,mode='constant')==n
        complete=convolve(centre.astype('u1'),kernel,mode='constant')>0
        padded=np.pad(complete,12)
        for offset in range(3,1+int(10/np.hypot(dx,dy))):
            for sign in (-1,1):
                y=12+offset*sign*dx
                x=12-offset*sign*dy
                marked|=complete&padded[y:y+h.shape[0],x:x+h.shape[1]]
    return int(marked.sum())
