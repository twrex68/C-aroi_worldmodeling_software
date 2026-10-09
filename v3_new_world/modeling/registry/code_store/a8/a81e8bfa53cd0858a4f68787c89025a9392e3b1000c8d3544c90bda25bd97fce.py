"""Raster-ordered SciPy labels with optional periodic longitude connectivity."""
import numpy as np
from scipy.ndimage import label, generate_binary_structure

def components(mask, diagonal=False, wrap=False):
    labels,n=label(mask,structure=generate_binary_structure(2,2 if diagonal else 1))
    if wrap and n:
        parent=np.arange(n+1)
        def root(k):
            while parent[k]!=k:
                parent[k]=parent[parent[k]]
                k=int(parent[k])
            return k
        left,right=labels[:,0],labels[:,-1]
        pairs=[(left,right)]
        if diagonal: pairs.extend([(left[1:],right[:-1]),(left[:-1],right[1:])])
        for a,b in pairs:
            for x,y in np.unique(np.stack([a,b],axis=1),axis=0):
                if x and y:
                    x,y=root(int(x)),root(int(y))
                    parent[max(x,y)]=min(x,y)
        roots=np.array([root(i) for i in range(n+1)])
        unique=np.unique(roots)
        mapping=np.searchsorted(unique,roots)
        labels=mapping[labels].astype(np.int32)
    sizes=np.bincount(labels.ravel())
    sizes[0]=0
    return labels,sizes
