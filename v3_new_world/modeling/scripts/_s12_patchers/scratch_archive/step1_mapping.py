#!/usr/bin/env python3
r"""worker_ALTB step1_mapping.py -- derive the plate-pixel -> native(y,x) mapping for the alturasia
"corrected basin" plate, by calling worker_MIP's render_overview_v1.render() UNMODIFIED (imported, not
copied/edited) with an output path inside THIS workspace, and monkeypatching plt.close (in our own driver,
not in their file) to capture the matplotlib data->display transform before the figure is discarded.

READ-ONLY on worker_MI, worker_MIP, and rf1. Writes only under worker_ALTB/.
"""
from __future__ import annotations
import sys, json
from pathlib import Path
import numpy as np

WORKSPACE = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\worker_ALTB")
WORKER_MIP_SCRIPTS = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\worker_MIP\scripts")
WORKER_MI = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\worker_MI")

sys.path.insert(0, str(WORKER_MIP_SCRIPTS))
sys.path.insert(0, str(WORKER_MI))
import render_overview_v1 as R   # noqa: E402  (unmodified import; writes only to the out_path we pass it)
import locate_interiors_v1 as L  # noqa: E402

OUT_PLATES = WORKSPACE / "plates"; OUT_PLATES.mkdir(parents=True, exist_ok=True)
OUT_DATA = WORKSPACE / "out"; OUT_DATA.mkdir(parents=True, exist_ok=True)

SLUG = "alturasia"
MAX_DIM = R.MAX_DIM  # 1500, read not redefined

# --- native shape, read cheaply (mmap, no full load) ---------------------------------------------------
e = L.CFG[SLUG]
integ = WORKER_MI_RF = None
integ_dir = R.RF / e["integrity"]
z_path = integ_dir / e["integrity_npy"]
Zmm = np.load(z_path, mmap_mode="r")
H, W = Zmm.shape
del Zmm

S = max(1, round(max(H, W) / MAX_DIM))
ys = np.arange(0, H, S); nx_rows = len(ys)
xs = np.arange(0, W, S); nx_cols = len(xs)
ny, nx = nx_rows, nx_cols
print(f"[native] H={H} W={W} S={S} ny={ny} nx={nx}")

# --- monkeypatch plt.close (our own driver, not their file) + spy on compute() to avoid a 2nd load ------
captured = {}
orig_close = R.plt.close
def spy_close(fig):
    ax = fig.axes[0]
    xlim = ax.get_xlim(); ylim = ax.get_ylim()
    fig_w_in, fig_h_in = fig.get_size_inches()
    dpi = fig.dpi
    nx_data = xlim[1]
    ny_data = ylim[0]
    pts_data = [(0.0, 0.0), (nx_data, 0.0), (0.0, ny_data), (nx_data, ny_data)]
    pts_disp = ax.transData.transform(pts_data)
    captured["fig_w_in"] = float(fig_w_in)
    captured["fig_h_in"] = float(fig_h_in)
    captured["dpi"] = float(dpi)
    captured["xlim"] = [float(v) for v in xlim]
    captured["ylim"] = [float(v) for v in ylim]
    captured["pts_data"] = pts_data
    captured["pts_disp"] = pts_disp.tolist()
    return orig_close(fig)
R.plt.close = spy_close

orig_compute = R.compute
captured_c = {}
def spy_compute(slug_):
    c = orig_compute(slug_)
    captured_c["c"] = c
    return c
R.compute = spy_compute

import matplotlib.figure
orig_savefig = matplotlib.figure.Figure.savefig
def spy_savefig(self, *a, **kw):
    captured["savefig_dpi"] = kw.get("dpi", (a[1] if len(a) > 1 else None))
    return orig_savefig(self, *a, **kw)
matplotlib.figure.Figure.savefig = spy_savefig

out_regen = OUT_PLATES / "alturasia_regen_original.png"
R.render(SLUG, out_regen)
R.plt.close = orig_close
R.compute = orig_compute
matplotlib.figure.Figure.savefig = orig_savefig

c = captured_c["c"]
print("regen plate sha256", R.sha256_file(out_regen))

# --- CRITICAL FIX: matplotlib's Figure.savefig(dpi=130) temporarily sets fig.dpi for the duration of the
# save, then RESTORES fig.dpi to its construction-time default (100) before returning -- so by the time our
# spy_close() runs (after savefig has already returned), fig.dpi/transData reflect dpi=100, not the dpi=130
# that actually sized the PNG on disk. Rather than trust matplotlib's internal restore timing, we read the
# ACTUAL saved PNG's pixel size (ground truth) and rescale our captured dpi-100 transform to match it.
from PIL import Image
with Image.open(out_regen) as _im:
    actual_w_px, actual_h_px = _im.size
fig_h_px_cap = captured["fig_h_in"] * captured["dpi"]
fig_w_px_cap = captured["fig_w_in"] * captured["dpi"]
# ground truth: the EXACT dpi passed to fig.savefig(), captured by monkeypatching Figure.savefig itself
# (not inferred from the restored post-savefig fig.dpi, and not inferred from rounded integer PNG pixel
# dimensions -- both of those have ~1e-3..1e-4 relative noise; the savefig kwarg is exact).
scale = float(captured["savefig_dpi"]) / float(captured["dpi"])
scale_w = actual_w_px / fig_w_px_cap
scale_h = actual_h_px / fig_h_px_cap
print(f"[dpi-fix] captured(dpi={captured['dpi']}) fig px=({fig_w_px_cap:.1f},{fig_h_px_cap:.1f}); "
      f"ACTUAL saved png=({actual_w_px},{actual_h_px}); savefig_dpi={captured['savefig_dpi']} -> scale={scale:.6f} "
      f"(pixel-ratio check: scale_w={scale_w:.6f} scale_h={scale_h:.6f}, expect close but noisier from int rounding)")
assert abs(scale_w - scale) < 2e-3 and abs(scale_h - scale) < 2e-3, "scale mismatch beyond rounding noise, STOP"
fig_h_px = fig_h_px_cap * scale
fig_w_px = fig_w_px_cap * scale

# --- derive the affine data(col,row) -> image-pixel(x,y) mapping (origin top-left, y down) --------------
pts_disp = np.array(captured["pts_disp"]) * scale   # mpl display coords (rescaled to the ACTUAL saved dpi): origin bottom-left, y UP
pts_img_y = fig_h_px - pts_disp[:, 1]
pts_img_x = pts_disp[:, 0]
# points: 0=(0,0) 1=(nx,0) 2=(0,ny) 3=(nx,ny)  [data_x, data_y]
ax0 = float(pts_img_x[0]); ax1 = float((pts_img_x[1] - pts_img_x[0]) / nx)
ay0 = float(pts_img_y[0]); ay1 = float((pts_img_y[2] - pts_img_y[0]) / ny)
# consistency checks
check_x2 = pts_img_x[2] - pts_img_x[0]
check_y1 = pts_img_y[1] - pts_img_y[0]
print(f"[affine] ax0={ax0:.4f} ax1={ax1:.6f} ay0={ay0:.4f} ay1={ay1:.6f} "
      f"(consistency: x-at-data_y=ny delta={check_x2:.4f}px, y-at-data_x=nx delta={check_y1:.4f}px; both should be ~0)")
print(f"[fig] {fig_w_px:.1f} x {fig_h_px:.1f} px  dpi={captured['dpi']}")

def native_to_pixel(y_nat, x_nat):
    data_x = np.asarray(x_nat, float) / S
    data_y = np.asarray(y_nat, float) / S
    px = ax0 + ax1 * data_x
    py = ay0 + ay1 * data_y
    return px, py

def pixel_to_native(px, py):
    data_x = (np.asarray(px, float) - ax0) / ax1
    data_y = (np.asarray(py, float) - ay0) / ay1
    return data_y * S, data_x * S  # y_nat, x_nat

# --- landmarks: native land-mask bounding extremes (N/S/E/W-most land cell) -----------------------------
land = c["land"]
rows_any = np.where(land.any(axis=1))[0]
cols_any = np.where(land.any(axis=0))[0]
north_y = int(rows_any.min()); north_xs = np.where(land[north_y])[0]; north_x = int(round(north_xs.mean()))
south_y = int(rows_any.max()); south_xs = np.where(land[south_y])[0]; south_x = int(round(south_xs.mean()))
west_x = int(cols_any.min()); west_ys = np.where(land[:, west_x])[0]; west_y = int(round(west_ys.mean()))
east_x = int(cols_any.max()); east_ys = np.where(land[:, east_x])[0]; east_y = int(round(east_ys.mean()))

landmarks = dict(north=(north_y, north_x), south=(south_y, south_x), west=(west_y, west_x), east=(east_y, east_x))
print("[landmarks] native (y,x):", landmarks)

pred = {}
for name, (y, x) in landmarks.items():
    px, py = native_to_pixel(y, x)
    pred[name] = (float(px), float(py))
    print(f"  {name}: native=({y},{x}) -> predicted pixel=({px:.2f},{py:.2f})")

out = dict(slug=SLUG, H=H, W=W, S=S, ny=ny, nx=nx, max_dim=MAX_DIM,
           affine=dict(ax0=ax0, ax1=ax1, ay0=ay0, ay1=ay1),
           fig=dict(dpi_captured_after_restore=captured["dpi"], fig_w_in=captured["fig_w_in"],
                    fig_h_in=captured["fig_h_in"], actual_png_w_px=actual_w_px, actual_png_h_px=actual_h_px,
                    dpi_scale_correction=scale, fig_w_px=fig_w_px, fig_h_px=fig_h_px),
           consistency_px=dict(x_at_dy_ny=float(check_x2) * scale, y_at_dx_nx=float(check_y1) * scale),
           landmarks_native=landmarks, landmarks_pred_px=pred,
           regen_plate=str(out_regen), regen_plate_sha256=R.sha256_file(out_regen))
(OUT_DATA / "mapping_v1.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print("wrote", OUT_DATA / "mapping_v1.json")
