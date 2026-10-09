"""R138 refinement 1: rasterize the red circle's TRUE INTERIOR (not just its bbox) from the staged routing-ledger
plate, close the curve, fill, and invert through the calibrated ledger-pixel -> LP-native affine (derived from the
same two-corner correspondence used for the bbox, since composing two axis-aligned affines is itself affine) to
get a native-cell raised-area mask + polygon outline. Also measures Saral's (lake_id=3) current baseline level.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
LEDGER = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\Review\overlays and ai output\S13_routing\4 lake system.png")

im = Image.open(LEDGER).convert("RGB")
arr = np.array(im)
r, g, b = arr[..., 0].astype(int), arr[..., 1].astype(int), arr[..., 2].astype(int)
# looser threshold than the bbox-only pass, to catch anti-aliased edge pixels so the curve closes cleanly
red = (r > 170) & (g < 110) & (b < 110) & (r - g > 60) & (r - b > 60)
print("red px (loose):", red.sum())

# close small gaps (the hand-drawn stroke has variable width/breaks at self-overlap) then fill the interior
red_closed = ndimage.binary_closing(red, structure=np.ones((9, 9)), iterations=2)
filled = ndimage.binary_fill_holes(red_closed)
# keep only the largest connected filled region (in case of stray red pixels elsewhere, e.g. small islands' boundary ink)
lab, n = ndimage.label(filled)
sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
biggest = int(np.argmax(sizes)) + 1
interior = lab == biggest
print(f"filled interior: {interior.sum()} px (component {biggest} of {n}, sizes top5: {sorted(sizes)[-5:]})")

ys, xs = np.nonzero(interior)
print("interior bbox (ledger px):", ys.min(), ys.max(), xs.min(), xs.max())

# affine ledger-px -> LP-native, from the SAME two-corner correspondence already computed (linear in each axis
# independently, since both the ledger's lat/lon gridlines and the LP sheet's own transform are axis-aligned)
reg = json.loads((RET / "code" / "r138_red_circle_registration.json").read_text(encoding="utf-8"))
cpx = reg["circle_px"]
nb = reg["lp_native_bbox"]
# y: ledger cpx['y0']->nb['y0'], cpx['y1']->nb['y1']; x: cpx['x0']->nb['x0'], cpx['x1']->nb['x1']
ay = (nb["y1"] - nb["y0"]) / (cpx["y1"] - cpx["y0"])
by = nb["y0"] - ay * cpx["y0"]
ax = (nb["x1"] - nb["x0"]) / (cpx["x1"] - cpx["x0"])
bx = nb["x0"] - ax * cpx["x0"]
print(f"affine: native_y = {ay:.6f}*ledger_y + {by:.3f}   native_x = {ax:.6f}*ledger_x + {bx:.3f}")

native_ys = ay * ys + by
native_xs = ax * xs + bx
print("native extent of interior: y", native_ys.min(), native_ys.max(), " x", native_xs.min(), native_xs.max())

# rasterize onto a native-resolution boolean mask (within a tight bounding array) by resizing the ledger-space
# mask (scale differs per axis, so resize each axis by its own factor)
ny0, ny1 = int(np.floor(native_ys.min())), int(np.ceil(native_ys.max()))
nx0, nx1 = int(np.floor(native_xs.min())), int(np.ceil(native_xs.max()))
crop = interior[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
scale_y = (ny1 - ny0) / crop.shape[0]
scale_x = (nx1 - nx0) / crop.shape[1]
mask_img = Image.fromarray((crop * 255).astype(np.uint8))
mask_native = np.array(mask_img.resize((nx1 - nx0, ny1 - ny0), Image.NEAREST)) > 127
print("native mask shape:", mask_native.shape, " filled px:", mask_native.sum())

# area in km^2
lp_control = json.loads((RET / "controls" / "control_LPF-b1_full.json").read_text(encoding="utf-8")) if False else None


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


control = robust_load(RET / "controls" / "control_LPF-b1_full.json")
step = control["mean_step_km"]
cell_area_km2 = step["dy"] * step["dx"]
area_km2 = float(mask_native.sum()) * cell_area_km2
print(f"circled interior area: {area_km2:,.0f} km^2 (cell area {cell_area_km2:.3f} km^2, step dy={step['dy']:.3f} dx={step['dx']:.3f})")
bbox_area_km2 = (nx1 - nx0) * (ny1 - ny0) * cell_area_km2
print(f"(for comparison, the old bbox area was: {bbox_area_km2:,.0f} km^2)")

# contour polygon (simplified) for storage
from scipy import ndimage as ndi
# marching-squares-free simple contour: use find_contours if skimage absent, fall back to boundary pixels + hull
boundary = mask_native & ~ndi.binary_erosion(mask_native)
by_, bx_ = np.nonzero(boundary)
# subsample boundary points for a compact polygon record (every Nth point by angle around centroid)
cy, cx = by_.mean(), bx_.mean()
angles = np.arctan2(by_ - cy, bx_ - cx)
order = np.argsort(angles)
by_s, bx_s = by_[order], bx_[order]
n_keep = 200
idxs = np.linspace(0, len(by_s) - 1, min(n_keep, len(by_s))).astype(int)
polygon_native = [[float(by_s[i] + ny0), float(bx_s[i] + nx0)] for i in idxs]

# lake membership check against the FILLED interior (not bbox)
part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
lake_id_arr = part["lake_id"]
membership = {}
for lid in range(1, 6):
    m = lake_id_arr == lid
    lys, lxs = np.nonzero(m)
    # sample a subset of this lake's pixels, check if they fall inside mask_native (native-local coords)
    inside_count = 0
    sample = np.linspace(0, len(lys) - 1, min(500, len(lys))).astype(int)
    for i in sample:
        ly, lx = lys[i] - ny0, lxs[i] - nx0
        if 0 <= ly < mask_native.shape[0] and 0 <= lx < mask_native.shape[1] and mask_native[ly, lx]:
            inside_count += 1
    frac = inside_count / len(sample)
    membership[lid] = round(frac, 3)
    print(f"lake {lid}: {inside_count}/{len(sample)} sampled px inside the filled interior ({frac:.1%})")

# Saral's (lake_id=3) current level, same method as Carrand
zD_full = np.load(RET / "cropped_lem" / "lp_cropped" / "lp_lem.npy").astype(np.float64)
Zy0, Zx0 = 23, 12
m3 = lake_id_arr == 3
lys3, lxs3 = np.nonzero(m3)
lys3_l, lxs3_l = lys3 - Zy0, lxs3 - Zx0
valid3 = (lys3_l >= 0) & (lys3_l < zD_full.shape[0]) & (lxs3_l >= 0) & (lxs3_l < zD_full.shape[1])
saral_elevs = zD_full[lys3_l[valid3], lxs3_l[valid3]]
saral_level_m = float(np.median(saral_elevs))
print(f"Saral (lake_id=3) current level: {saral_level_m:.1f} m (n={valid3.sum()}, p10={np.percentile(saral_elevs,10):.1f}, p90={np.percentile(saral_elevs,90):.1f})")

result = dict(ledger_red_threshold="loose (anti-alias tolerant)", interior_px=int(interior.sum()),
              ledger_bbox=dict(y0=int(ys.min()), y1=int(ys.max()), x0=int(xs.min()), x1=int(xs.max())),
              affine=dict(ay=ay, by=by, ax=ax, bx=bx),
              native_mask_bbox=dict(y0=ny0, y1=ny1, x0=nx0, x1=nx1),
              native_mask_shape=list(mask_native.shape),
              area_km2=area_km2, bbox_area_km2_OLD=bbox_area_km2,
              cell_area_km2=cell_area_km2,
              polygon_native_sample=polygon_native,
              lake_membership_fraction_inside=membership,
              saral_level_m=saral_level_m)
(RET / "code" / "r138_circle_interior_result.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
np.save(RET / "code" / "r138_raise_mask_native.npy", mask_native)
print("\nsaved r138_circle_interior_result.json and r138_raise_mask_native.npy")
