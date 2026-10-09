import sys; sys.path.insert(0, r".")
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import spsolve
import c1_l4_overflow_v2 as O
import cearoi_climate_loader_v1 as CL
core = np.load(O.CORE); LAT = core["lat"]
oc,_ = CL.load("ocean_psi", purpose="solve", expect_keys=["land"])
ocean = ~oc["land"]; MR, MC = ocean.shape
G = O.Grid(LAT, MC); LON = (np.arange(MC)+0.5)*360/MC; LA = np.repeat(LAT[:,None],MC,1)
sea = ocean & (LA>=56)&(LA<75)& O.lonband(LON,160,272.1)[None,:]
mouth = sea & (np.abs(LA-56)<1.2) & O.lonband(LON,165,267.1)[None,:]
Q=6.76e6; h=300.0
lab3,_ = ndimage.label(np.concatenate([sea]*3,1)); lab=lab3[:,MC:2*MC]
hs=np.unique(lab[mouth&(lab>0)]); print("mouth components", len(hs), [int((lab==L).sum()) for L in hs])
print("mouth cells", mouth.sum(), "sea cells", sea.sum())
uo,vo,lim = O.overturning_limb(G, sea, mouth, Q, h); print(lim)
