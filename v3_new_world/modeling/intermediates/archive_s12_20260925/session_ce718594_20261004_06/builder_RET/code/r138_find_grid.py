import numpy as np
from PIL import Image

p = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\Review\overlays and ai output\S13_routing\4 lake system.png"
im = Image.open(p).convert("RGB")
arr = np.array(im)
H, W = arr.shape[:2]
r, g, b = arr[..., 0].astype(int), arr[..., 1].astype(int), arr[..., 2].astype(int)
black = (r < 60) & (g < 60) & (b < 60)

mid_col = 800  # somewhere inside the plot area horizontally
col_black_rows = np.nonzero(black[:, mid_col])[0]
print("black px in a middle column (candidates for top/bottom frame):", col_black_rows[:10], "...", col_black_rows[-10:] if len(col_black_rows) else None)

# gridlines inside the map are lighter grey -- find thin horizontal/vertical grey lines across the full plot area
grey = (np.abs(r - g) < 6) & (np.abs(g - b) < 6) & (r > 150) & (r < 210)
# count grey pixels per row/col within the plot box x=124..1623
row_counts = grey[:, 124:1623].sum(axis=1)
col_counts = grey[100:1500, :].sum(axis=0)
top_rows = np.argsort(row_counts)[::-1][:20]
top_cols = np.argsort(col_counts)[::-1][:20]
print("rows with most grey (gridline candidates):", sorted(top_rows.tolist()))
print("cols with most grey (gridline candidates):", sorted(top_cols.tolist()))
