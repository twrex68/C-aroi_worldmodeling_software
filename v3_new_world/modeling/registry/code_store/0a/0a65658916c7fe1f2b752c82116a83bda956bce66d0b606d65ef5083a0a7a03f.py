import numpy as np
from pathlib import Path
from scipy import ndimage
RF=Path("../intermediates/rf1"); sp=Path(r"C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad")
y0,x0=384,3264
zs=np.load(sp/"pf2_D/lp_lem_start.npy"); zr=np.load(sp/"pf2_D/lp_lem_raw.npy"); zd=np.load(sp/"pf2_D/lp_lem.npy")
H,W=zs.shape; sw=(slice(y0,y0+H),slice(x0,x0+W))
F=np.load(sp/"ufv10_lp_test/lp_uplift_field.npz")
cls=np.load(RF/"partition_20260924_v17d_lp/lp_partition.npz")["cls"][sw]
for k in ("upl_type","protect","pass_col","lone_target","ceiling","z_start","u_shape","family","upl_peak","upl_mean"):
    globals()[k]=F[k][sw]
dom=np.load(sp/"pf2_D/lp_lem_domain.npy")
diff=zd-zr
bad=(diff< -1000)
print("cells lowered > 1 km by the fits:", int(bad.sum()), "classes", np.unique(cls[bad], return_counts=True), "upl", np.unique(upl_type[bad], return_counts=True))
ys,xs=np.nonzero(bad)
for j in np.linspace(0, ys.size-1, min(8, ys.size)).astype(int):
    y,x=ys[j],xs[j]
    print((y+y0,x+x0),"cls",cls[y,x],"upl",upl_type[y,x],"dom",dom[y,x],"prot",protect[y,x],"pcol",pass_col[y,x],"ceil",round(float(ceiling[y,x])),"lt",round(float(lone_target[y,x])),"zs",round(float(zs[y,x])),"raw",round(float(zr[y,x])),"D",round(float(zd[y,x])),"peak",round(float(upl_peak[y,x])))
