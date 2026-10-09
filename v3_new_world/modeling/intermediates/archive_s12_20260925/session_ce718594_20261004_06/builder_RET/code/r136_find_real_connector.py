import numpy as np
from pathlib import Path
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
cls = part["cls"]
lake_id_arr = part["lake_id"]

lake1 = lake_id_arr == 1
lake1_dist = ndimage.distance_transform_edt(~lake1)

# every cls==3 (channel) component: min distance to lake1
ch_lab, ch_n = ndimage.label(cls == 3, structure=np.ones((3, 3), int))
print("=== channel components distance to LAKE 1 (Carrand) ===")
for i in range(1, ch_n + 1):
    ys, xs = np.nonzero(ch_lab == i)
    d = float(lake1_dist[ys, xs].min())
    if d < 50:
        print(f"  channel {i}: size={len(ys)} min_dist_to_lake1_px={d:.1f} y=({ys.min()}-{ys.max()}) x=({xs.min()}-{xs.max()})")

# every cls==1 (fjord) component: min distance to lake1
fj_lab, fj_n = ndimage.label(cls == 1, structure=np.ones((3, 3), int))
print(f"\n=== fjord components (n={fj_n}) distance to LAKE 1 ===")
sizes = ndimage.sum(np.ones_like(fj_lab), fj_lab, index=np.arange(1, fj_n + 1))
order = np.argsort(sizes)[::-1][:10]
for i0 in order:
    i = int(i0) + 1
    ys, xs = np.nonzero(fj_lab == i)
    d = float(lake1_dist[ys, xs].min())
    print(f"  fjord {i}: size={len(ys)} min_dist_to_lake1_px={d:.1f} y=({ys.min()}-{ys.max()}) x=({xs.min()}-{xs.max()})")

# does lake1 touch ocean (cls0) directly anywhere?
lake1_dilated = ndimage.binary_dilation(lake1, iterations=2)
ocean = cls == 0
touch = lake1_dilated & ocean
print("\nlake1 dilated-by-2 touches ocean directly:", touch.sum(), "px")
if touch.sum() > 0:
    ys, xs = np.nonzero(touch)
    print("  touch region y=", ys.min(), ys.max(), " x=", xs.min(), xs.max())

# what's the single closest ocean pixel to lake1 overall, and via what class does the path mostly run?
ocean_dist_from_lake1 = None
ys_l, xs_l = np.nonzero(lake1)
ocean_mask_dist = ndimage.distance_transform_edt(~ocean)
d_to_ocean = ocean_mask_dist[ys_l, xs_l]
imin = np.argmin(d_to_ocean)
print("closest lake1 pixel to ocean:", ys_l[imin], xs_l[imin], "dist_px=", d_to_ocean[imin])
