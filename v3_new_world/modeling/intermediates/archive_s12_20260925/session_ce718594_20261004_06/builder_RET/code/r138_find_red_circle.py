import numpy as np
from PIL import Image

p = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\Review\overlays and ai output\S13_routing\4 lake system.png"
im = Image.open(p).convert("RGB")
arr = np.array(im)
print("size:", im.size)

r, g, b = arr[..., 0].astype(int), arr[..., 1].astype(int), arr[..., 2].astype(int)
red = (r > 200) & (g < 80) & (b < 80)
print("red px:", red.sum())
ys, xs = np.nonzero(red)
print("red bbox: y", ys.min(), ys.max(), " x", xs.min(), xs.max())

# find gridline tick label positions -- approximate by locating the plot's axes box (black border) and the
# gridline pixel columns/rows (lighter grey lines within the blue/grey map area)
# simpler: find the plot area's black bounding box (axis frame)
black = (r < 60) & (g < 60) & (b < 60)
# look at a horizontal slice through the middle for the left/right frame columns
mid_row = arr.shape[0] // 2
row_black_cols = np.nonzero(black[mid_row, :])[0]
print("black px in mid row (candidates for frame):", row_black_cols[:5], "...", row_black_cols[-5:] if len(row_black_cols) else None)
