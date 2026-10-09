import numpy as np
from pathlib import Path
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
cls = part["cls"]
lake_id_arr = part["lake_id"]

lake1 = lake_id_arr == 1
# restrict to the northern arm (y < 1715, where the authored strokes actually live)
north_lake1 = lake1.copy()
north_lake1[1716:, :] = False
print("northern-arm lake1 px:", north_lake1.sum(), "y range:",
      np.nonzero(north_lake1)[0].min() if north_lake1.any() else None,
      np.nonzero(north_lake1)[0].max() if north_lake1.any() else None)

ocean = cls == 0
lake1_dil = ndimage.binary_dilation(north_lake1, iterations=3)
touch = lake1_dil & ocean
print("northern-arm lake1 (dilated 3px) touches ocean directly:", touch.sum(), "px")
if touch.sum():
    ys, xs = np.nonzero(touch)
    print("  touch region y:", ys.min(), ys.max(), " x:", xs.min(), xs.max(), " centroid:", ys.mean(), xs.mean())

# also check channel (cls3) and fjord (cls1) adjacency to the northern arm specifically
for name, mask in [("channel(cls3)", cls == 3), ("fjord(cls1)", cls == 1), ("valley(cls8)", cls == 8),
                    ("pass_authored(cls7)", cls == 7), ("margin(cls11)", cls == 11)]:
    touch2 = lake1_dil & mask
    if touch2.sum():
        ys, xs = np.nonzero(touch2)
        print(f"northern-arm lake1 touches {name}: {touch2.sum()} px, y=({ys.min()}-{ys.max()}) x=({xs.min()}-{xs.max()})")
    else:
        print(f"northern-arm lake1 touches {name}: 0 px")
