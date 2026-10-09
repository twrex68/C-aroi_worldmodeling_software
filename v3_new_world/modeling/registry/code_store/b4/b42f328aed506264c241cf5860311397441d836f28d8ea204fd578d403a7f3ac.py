import numpy as np, json
from pathlib import Path
from scipy import ndimage
RF=Path("../intermediates/rf1"); sp=Path(r"C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad")
y0,x0=384,3264
zs=np.load(sp/"pf2_D/lp_lem_start.npy"); zr=np.load(sp/"pf2_D/lp_lem_raw.npy"); zd=np.load(sp/"pf2_D/lp_lem.npy")
ze=np.load(sp/"pf2_Ea/lp_glacial.npy"); zf=np.load(sp/"pf2_Fa/lp_elev_v17.npy"); zi=np.load(sp/"pf2_Ia/lp_elev_integrity.npy")
H,W=zs.shape; sw=(slice(y0,y0+H),slice(x0,x0+W))
F=np.load(sp/"ufv10_lp_test/lp_uplift_field.npz"); cls=np.load(RF/"partition_20260924_v17d_lp/lp_partition.npz")["cls"][sw]
lt=F["lone_target"][sw]; zrec=np.load(RF/"partition_20260924_v17d_lp/lp_elev_feathered.npy",mmap_mode="r")[sw]
lab,n=ndimage.label(cls==5,np.ones((3,3),bool))
d,(iy,ix)=ndimage.distance_transform_edt(lab==0,return_indices=True)
for (yy,xx) in [(1377,3771),(849,3935),(846,3432),(524,4092)]:
    cy,cx=yy-y0,xx-x0
    li=lab[iy[cy,cx],ix[cy,cx]]
    m=lab==li
    print((yy,xx),"lone",li,"px",int(m.sum()),"target",float(lt[m].max()),"rec max",float(zrec[m].max()))
    for nm,z in (("start",zs),("raw",zr),("D",zd),("E",ze),("F",zf),("I",zi)):
        print("   ",nm,"min",round(float(z[m].min())),"max",round(float(z[m].max())),"median",round(float(np.median(z[m]))),"at pt",round(float(z[cy,cx])))
    edge=m&~ndimage.binary_erosion(m); ring=ndimage.binary_dilation(m,iterations=2)&~m
    print("    edge median D",round(float(np.median(zd[edge]))),"outer ring median D",round(float(np.median(zd[ring]))), "outer ring min D", round(float(zd[ring].min())))
