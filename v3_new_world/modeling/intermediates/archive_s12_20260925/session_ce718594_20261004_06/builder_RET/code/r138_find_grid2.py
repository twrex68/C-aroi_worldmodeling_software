import numpy as np
from PIL import Image

p = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\Review\overlays and ai output\S13_routing\4 lake system.png"
im = Image.open(p).convert("RGB")
arr = np.array(im)
H, W = arr.shape[:2]
r, g, b = arr[..., 0].astype(int), arr[..., 1].astype(int), arr[..., 2].astype(int)

# sample pixels in the OCEAN area only (far left edge of the plot, x=130-145, which should be pure ocean blue,
# away from any terrain) to find gridline rows cleanly (gridlines drawn over ocean are a clean grey-ish tint)
strip = arr[:, 130:145, :].astype(int)
strip_mean = strip.mean(axis=(1, 2))
# find local minima/distinctive rows (gridlines darken the ocean blue slightly) within the frame y=152..1538
candidate_rows = []
for y in range(155, 1536):
    local = strip_mean[y]
    neigh = strip_mean[y - 3:y + 4]
    if local < neigh.mean() - 1.5:
        candidate_rows.append(y)
# cluster consecutive candidates
clusters = []
cur = [candidate_rows[0]] if candidate_rows else []
for y in candidate_rows[1:]:
    if y - cur[-1] <= 3:
        cur.append(y)
    else:
        clusters.append(cur); cur = [y]
if cur:
    clusters.append(cur)
print("row gridline clusters (ocean-strip method):", [(c[0], c[-1]) for c in clusters])

# same for columns, using a strip of pure ocean near the TOP of the plot
stripc = arr[160:175, :, :].astype(int)
stripc_mean = stripc.mean(axis=(0, 2))
candidate_cols = []
for x in range(126, 1621):
    local = stripc_mean[x]
    neigh = stripc_mean[x - 3:x + 4]
    if local < neigh.mean() - 1.5:
        candidate_cols.append(x)
clustersc = []
cur = [candidate_cols[0]] if candidate_cols else []
for x in candidate_cols[1:]:
    if x - cur[-1] <= 3:
        cur.append(x)
    else:
        clustersc.append(cur); cur = [x]
if cur:
    clustersc.append(cur)
print("col gridline clusters (ocean-strip method):", [(c[0], c[-1]) for c in clustersc])
