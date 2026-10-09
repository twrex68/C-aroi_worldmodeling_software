"""S13 W0.5 proof 1 -- rasterize control_design.json into a design-delta field and an edited copy of the Stage C
uplift field npz. Writes, in THIS workspace only:
  control_design.npz   -- delta_z_start (context-window shaped), per-feature masks/frac fields, bbox metadata
  field_edited/ela_tarem_uplift_field.npz   -- a full-sheet COPY of the Stage C field with z_start edited
  field_edited/ela_tarem_uplift_table.json  -- unchanged copy (the driver needs it beside the npz)
Nothing under MOD/scripts, MOD/intermediates/rf1, or the archive is read-write here except as a read-only source.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
import cearoi_s12_sheet_geom_v3 as G3

HERE = Path(__file__).parent
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
SLUG = "ela_tarem"
FIELD_DIR = RF / "uplift_field_20261003_m1_ela_tarem"

SY = 1.9339523  # km / row cell, constant across this window (no shear; gxy=gyx=0 measured)

design = json.loads((HERE / "control_design.json").read_text(encoding="utf-8"))
CORE = design["window"]["core"]
Y0C, X0C, HC, WC = CORE["y0"], CORE["x0"], CORE["h"], CORE["w"]
CONTEXT = design["window"]["context"]
YCX, XCX, HCX, WCX = CONTEXT["y0"], CONTEXT["x0"], CONTEXT["h"], CONTEXT["w"]

g = G3.sheet_geom(SLUG)


def gxx_of_y(y_global):
    """gxx (km / col cell) at native row y_global -- measured constant in x (gxy=gyx=0), varies smoothly with y."""
    y_arr = np.atleast_1d(np.asarray(y_global, np.float64))
    gp = g.geom_point(float(y_arr[0]), X0C + WC / 2.0) if y_arr.size == 1 else None
    if gp is not None:
        return float(gp["gxx"][0, 0])
    raise ValueError


# precompute a lookup table of gxx for every row we might touch (padded region), cheap (<=1200 rows)
Y_LO, Y_HI = YCX, YCX + HCX  # stay within context, which is within the sheet
_rows = np.arange(Y_LO, Y_HI)
_gp = g.geom_grid(_rows, np.array([X0C + WC / 2.0]))
GXX_BY_ROW = np.asarray(_gp["gxx"], np.float64)[:, 0]  # shape (len(_rows),)


def gxx_at_row(y_global):
    idx = int(round(y_global)) - Y_LO
    idx = min(max(idx, 0), len(GXX_BY_ROW) - 1)
    return float(GXX_BY_ROW[idx])


def dense_centreline(points_global):
    """points_global: list of (y, x) native cells. Returns y_s, x_s (float arrays), frac_s (cumulative arc length
    fraction 0..1), total_km."""
    ys_all, xs_all, cum_all = [], [], [0.0]
    total = 0.0
    pts = [(float(y), float(x)) for y, x in points_global]
    for (ya, xa), (yb, xb) in zip(pts[:-1], pts[1:]):
        n = max(int(np.hypot(yb - ya, xb - xa) / 0.2), 4)
        ts = np.linspace(0.0, 1.0, n + 1)
        ys = ya + (yb - ya) * ts
        xs = xa + (xb - xa) * ts
        for i in range(len(ys)):
            if i == 0 and ys_all:
                continue  # avoid duplicating the shared endpoint between segments
            ys_all.append(ys[i]); xs_all.append(xs[i])
            if len(ys_all) >= 2:
                y0, x0 = ys_all[-2], xs_all[-2]
                y1, x1 = ys_all[-1], xs_all[-1]
                dy_km = (y1 - y0) * SY
                dx_km = (x1 - x0) * gxx_at_row(0.5 * (y0 + y1))
                seg = float(np.hypot(dy_km, dx_km))
                total += seg
                cum_all.append(total)
    y_s = np.array(ys_all); x_s = np.array(xs_all)
    cum = np.array(cum_all)
    frac = cum / max(total, 1e-9)
    return y_s, x_s, frac, total


def width_at_frac(stations, frac):
    fracs = np.array([s["frac"] for s in stations])
    widths = np.array([s["width_km"] for s in stations])
    order = np.argsort(fracs)
    return np.interp(frac, fracs[order], widths[order])


def rasterize_feature(points_global, stations, pad_extra_km=1.0):
    y_s, x_s, frac_s, total_km = dense_centreline(points_global)
    max_half_w = 0.5 * max(s["width_km"] for s in stations) + pad_extra_km
    ys_pts = [p[0] for p in points_global]; xs_pts = [p[1] for p in points_global]
    y_min = int(np.floor(min(ys_pts) - max_half_w / SY)) - 2
    y_max = int(np.ceil(max(ys_pts) + max_half_w / SY)) + 2
    x_min = int(np.floor(min(xs_pts) - max_half_w / 0.6)) - 2  # 0.6 ~ conservative (smaller) gxx -> wider pad
    x_max = int(np.ceil(max(xs_pts) + max_half_w / 0.6)) + 2
    Yg, Xg = np.meshgrid(np.arange(y_min, y_max), np.arange(x_min, x_max), indexing="ij")
    # distance of every pixel to every centreline sample, in physical km, using the PIXEL's own row gxx
    gxx_pix = np.array([gxx_at_row(y) for y in np.arange(y_min, y_max)])[:, None]  # (ny,1)
    gxx_full = np.broadcast_to(gxx_pix, Yg.shape)
    ny, nx = Yg.shape
    ns = len(y_s)
    best_d = np.full((ny, nx), np.inf)
    best_frac = np.zeros((ny, nx))
    # chunk over samples to bound memory
    CH = 400
    for i0 in range(0, ns, CH):
        y_chunk = y_s[i0:i0 + CH]; x_chunk = x_s[i0:i0 + CH]; f_chunk = frac_s[i0:i0 + CH]
        dy = (Yg[:, :, None] - y_chunk[None, None, :]) * SY
        dx = (Xg[:, :, None] - x_chunk[None, None, :]) * gxx_full[:, :, None]
        d = np.sqrt(dy * dy + dx * dx)
        idx = np.argmin(d, axis=2)
        dmin = np.take_along_axis(d, idx[:, :, None], axis=2)[:, :, 0]
        upd = dmin < best_d
        best_d = np.where(upd, dmin, best_d)
        best_frac = np.where(upd, f_chunk[idx], best_frac)
    width = width_at_frac(stations, best_frac)
    halfw = width / 2.0
    w = np.where(best_d <= halfw, 0.5 * (1.0 + np.cos(np.pi * np.minimum(best_d / np.maximum(halfw, 1e-9), 1.0))), 0.0)
    return dict(y0=y_min, x0=x_min, h=ny, w=nx, weight=w.astype(np.float32), dist_km=best_d.astype(np.float32),
                frac=best_frac.astype(np.float32), length_km=total_km, centre_y=y_s, centre_x=x_s, centre_frac=frac_s)


def paste_max(canvas_y0, canvas_x0, canvas, sub, y0, x0, combine="max"):
    h, w = sub.shape
    yy0 = y0 - canvas_y0; xx0 = x0 - canvas_x0
    region = canvas[yy0:yy0 + h, xx0:xx0 + w]
    if combine == "max":
        canvas[yy0:yy0 + h, xx0:xx0 + w] = np.maximum(region, sub)
    else:
        canvas[yy0:yy0 + h, xx0:xx0 + w] = sub
    return canvas


print("Loading Stage C field + partition ...")
F = np.load(FIELD_DIR / f"{SLUG}_uplift_field.npz")
Z0_full_shape = F["z_start"].shape
import numpy as _np

PART = _np.load(RF / "partition_20260925_v17e_ela_tarem" / f"{SLUG}_partition.npz")

# ---- padded region for the local-upland background (UPL_BG_KM = 30 km gaussian of the UNEDITED z_start) --------
PAD_Y0, PAD_Y1 = Y0C - 200, Y0C + HC + 200
PAD_X0, PAD_X1 = X0C - 200, X0C + WC + 200
PAD_Y0 = max(PAD_Y0, 0); PAD_X0 = max(PAD_X0, 0)
PAD_Y1 = min(PAD_Y1, Z0_full_shape[0]); PAD_X1 = min(PAD_X1, Z0_full_shape[1])
z0_pad = np.array(F["z_start"][PAD_Y0:PAD_Y1, PAD_X0:PAD_X1], dtype=np.float32)
gxx_centre = gxx_at_row(Y0C + HC / 2.0)
sigma_y_cells = 30.0 / SY
sigma_x_cells = 30.0 / gxx_centre
print(f"UPL_BG_KM=30km local-upland smoothing: sigma_y={sigma_y_cells:.2f} px, sigma_x={sigma_x_cells:.2f} px "
      f"(gxx at core centre = {gxx_centre:.4f} km/col)")
local_upland_pad = ndimage.gaussian_filter(z0_pad, sigma=(sigma_y_cells, sigma_x_cells), mode="nearest")


def local_upland_at(y0, x0, h, w):
    """Crop the padded local-upland background to a sub-window given in GLOBAL native coords."""
    yy0 = y0 - PAD_Y0; xx0 = x0 - PAD_X0
    return local_upland_pad[yy0:yy0 + h, xx0:xx0 + w]


# ---- rasterize the three features -------------------------------------------------------------------------------
feats = {f["id"]: f for f in design["features"]}


def pts_of(feat):
    return [(p["y"], p["x"]) for p in feat["centreline_native"]]


trunk = rasterize_feature(pts_of(feats["trunk_valley_1"]), feats["trunk_valley_1"]["stations"])
trib = rasterize_feature(pts_of(feats["tributary_1"]), feats["tributary_1"]["stations"])
divide = rasterize_feature(pts_of(feats["divide_1"]), feats["divide_1"]["stations"])

print("trunk length_km", trunk["length_km"], "bbox", trunk["h"], trunk["w"])
print("trib  length_km", trib["length_km"], "bbox", trib["h"], trib["w"])
print("divide length_km", divide["length_km"], "bbox", divide["h"], divide["w"])

# combined canvas covering all three features' bboxes, generous pad
all_y0 = min(trunk["y0"], trib["y0"], divide["y0"]) - 2
all_x0 = min(trunk["x0"], trib["x0"], divide["x0"]) - 2
all_y1 = max(trunk["y0"] + trunk["h"], trib["y0"] + trib["h"], divide["y0"] + divide["h"]) + 2
all_x1 = max(trunk["x0"] + trunk["w"], trib["x0"] + trib["w"], divide["x0"] + divide["w"]) + 2
CH_, CW_ = all_y1 - all_y0, all_x1 - all_x0
print("combined canvas", all_y0, all_x0, CH_, CW_)

valley_w = np.zeros((CH_, CW_), np.float32)
valley_w = paste_max(all_y0, all_x0, valley_w, trunk["weight"], trunk["y0"], trunk["x0"])
valley_w = paste_max(all_y0, all_x0, valley_w, trib["weight"], trib["y0"], trib["x0"])
divide_w = np.zeros((CH_, CW_), np.float32)
divide_w = paste_max(all_y0, all_x0, divide_w, divide["weight"], divide["y0"], divide["x0"])

overlap = (valley_w > 0) & (divide_w > 0)
n_overlap = int(overlap.sum())
print("valley/divide pixel overlap:", n_overlap, "(must be 0)")
assert n_overlap == 0, "valley and divide corridors overlap -- placement must be revised"

z0_canvas = np.array(F["z_start"][all_y0:all_y0 + CH_, all_x0:all_x0 + CW_], dtype=np.float32)
bg_canvas = local_upland_at(all_y0, all_x0, CH_, CW_).astype(np.float32)

floor_target = bg_canvas - 300.0
crest_target = bg_canvas + 150.0

delta_valley = valley_w * np.minimum(floor_target - z0_canvas, 0.0)
delta_divide = divide_w * np.maximum(crest_target - z0_canvas, 0.0)
delta = (delta_valley + delta_divide).astype(np.float32)

# ---- exclusions: never touch protect, water (cls 0/1/2), range/lone (cls 4/5) ------------------------------------
prot_canvas = np.array(F["protect"][all_y0:all_y0 + CH_, all_x0:all_x0 + CW_])
cls_canvas = np.array(PART["cls"][all_y0:all_y0 + CH_, all_x0:all_x0 + CW_])
excluded = prot_canvas | np.isin(cls_canvas, (0, 1, 2, 4, 5))
n_excl_hit = int(((delta != 0) & excluded).sum())
print("design pixels landing on excluded cells (forced back to 0):", n_excl_hit)
delta[excluded] = 0.0

z_new_canvas = z0_canvas + delta
n_edited = int((delta != 0).sum())
print("edited cells:", n_edited, "min delta", float(delta.min()), "max delta", float(delta.max()))

# ---- write the edited full-sheet field npz copy -------------------------------------------------------------
out_field_dir = HERE / "field_edited"
out_field_dir.mkdir(exist_ok=True)
z_full_new = np.array(F["z_start"])
z_full_new[all_y0:all_y0 + CH_, all_x0:all_x0 + CW_] = z_new_canvas
data = {k: (z_full_new if k == "z_start" else F[k]) for k in F.files}
np.savez(out_field_dir / f"{SLUG}_uplift_field.npz", **data)
shutil.copy(FIELD_DIR / f"{SLUG}_uplift_table.json", out_field_dir / f"{SLUG}_uplift_table.json")
print("wrote", out_field_dir / f"{SLUG}_uplift_field.npz")

# ---- write control_design.npz (context-window crop, for later measurement) --------------------------------------
# crop the canvas fields into the CONTEXT window's own frame (offsets relative to context origin)
ctx_y0, ctx_x0 = YCX, XCX
# the canvas sits inside context; express canvas offset relative to context origin for the record
rel_y0 = all_y0 - ctx_y0; rel_x0 = all_x0 - ctx_x0
np.savez(HERE / "control_design.npz",
         canvas_y0=all_y0, canvas_x0=all_x0, canvas_h=CH_, canvas_w=CW_,
         context_y0=ctx_y0, context_x0=ctx_x0, context_h=HCX, context_w=WCX,
         rel_y0=rel_y0, rel_x0=rel_x0,
         delta_z_start=delta, z_start_original=z0_canvas, z_start_edited=z_new_canvas,
         local_upland_bg=bg_canvas, valley_weight=valley_w, divide_weight=divide_w,
         excluded_mask=excluded,
         trunk_y0=trunk["y0"], trunk_x0=trunk["x0"], trunk_feat_weight=trunk["weight"],
         trunk_centre_y=trunk["centre_y"], trunk_centre_x=trunk["centre_x"], trunk_centre_frac=trunk["centre_frac"],
         trib_y0=trib["y0"], trib_x0=trib["x0"], trib_feat_weight=trib["weight"],
         trib_centre_y=trib["centre_y"], trib_centre_x=trib["centre_x"], trib_centre_frac=trib["centre_frac"],
         divide_y0=divide["y0"], divide_x0=divide["x0"], divide_feat_weight=divide["weight"],
         divide_centre_y=divide["centre_y"], divide_centre_x=divide["centre_x"], divide_centre_frac=divide["centre_frac"],
         trunk_length_km=trunk["length_km"], trib_length_km=trib["length_km"], divide_length_km=divide["length_km"])
print("wrote", HERE / "control_design.npz")

# update control_design.json with measured lengths
feats["trunk_valley_1"]["length_km_measured"] = float(trunk["length_km"])
feats["tributary_1"]["length_km_measured"] = float(trib["length_km"])
feats["divide_1"]["length_km_measured"] = float(divide["length_km"])
(HERE / "control_design.json").write_text(json.dumps(design, indent=1), encoding="utf-8")
print("trunk_km", trunk["length_km"], "trib_km", trib["length_km"], "divide_km", divide["length_km"])
print("DONE")
