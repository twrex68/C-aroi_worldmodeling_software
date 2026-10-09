"""Cëaroi v12 map render pipeline — full run."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch
from scipy import ndimage
from PIL import Image
import os, sys, time

DATA = os.path.expanduser("~/mnt/Cëaroi Worldbuilding/reference/data-archive/v12")
OUT  = os.path.expanduser("~/mnt/Cëaroi Worldbuilding/reference/data-archive/v12/maps")
os.makedirs(OUT, exist_ok=True)

CONTINENTS = {
    "Lishan":      ( 0,  40,  12,  39),
    "Palantine":   (-15, 50,  39,  83),
    "Ulthwain":    (-50, -8,   2,  45),
    "Arisca":      (-45,-19,  45,  83),
    "Alturëasia":  (-42,   8, 100, 153),
    "Kal_Ushar":   ( 20, 50, 109, 152),
    "Kethara":     (-15, 45, 162, 227),
    "Karas_Guran": (-42, 35, 249, 317),
    "Ela_Tarëm":   (-36, 25, 324, 359),
    "Sironia":     ( 52, 78, 337,  21),
    "Maris":       ( 48, 68,  80, 115),
    "Kal_Torith":  ( 47, 71, 192, 227),
    "Polnaria":    (-90,-63,   0, 360),
}

land = np.load(f"{DATA}/g9_land_v3fix9.npy")
elev = np.load(f"{DATA}/g9_elev_v3fix9.npy")
m = np.load(f"{DATA}/g9_masks_v3fix9.npz")
lat_v = m["lat"]
lon_v = m["lon"]
H, W = land.shape

ocean_mask = (land == 0)
lake_mask  = (m["lake"] > 0)
coast = land.astype(bool) & ~ndimage.binary_erosion(land.astype(bool))

def crop_bbox_indices(bbox):
    lat_min, lat_max, lon_min, lon_max = bbox
    row_hi = int(np.argmin(np.abs(lat_v - lat_max)))
    row_lo = int(np.argmin(np.abs(lat_v - lat_min)))
    row_hi, row_lo = min(row_hi, row_lo), max(row_hi, row_lo)
    if lon_min <= lon_max:
        col_lo = int(np.argmin(np.abs(lon_v - lon_min)))
        col_hi = int(np.argmin(np.abs(lon_v - lon_max)))
        col_lo, col_hi = min(col_lo, col_hi), max(col_lo, col_hi)
        return (row_hi, row_lo, [(col_lo, col_hi)])
    else:
        col_a = int(np.argmin(np.abs(lon_v - lon_min)))
        col_b = int(np.argmin(np.abs(lon_v - lon_max)))
        return (row_hi, row_lo, [(col_a, W-1), (0, col_b)])

def crop(arr, ridx):
    row_hi, row_lo, cranges = ridx
    parts = [arr[row_hi:row_lo+1, a:b+1] for a, b in cranges]
    if len(parts) == 1: return parts[0]
    return np.concatenate(parts, axis=1)

OCEAN_RGB = np.array([180, 200, 215], dtype=np.uint8)
COAST_RGB = np.array([30, 30, 30], dtype=np.uint8)
LAND_BG   = np.array([245, 245, 240], dtype=np.uint8)

def save_2x(img_arr, path):
    im = Image.fromarray(img_arr).resize((img_arr.shape[1]*2, img_arr.shape[0]*2), Image.NEAREST)
    im.save(path, optimize=True)
    return os.path.getsize(path)

def option_a_base(shape2d, oc, co, lk):
    h, w = shape2d
    img = np.full((h, w, 3), LAND_BG, dtype=np.uint8)
    img[oc] = OCEAN_RGB
    img[lk] = OCEAN_RGB
    img[co] = COAST_RGB
    return img

# ==============================================================
# L3 TOPO (Option B: hypsometric colored)
# ==============================================================
land_cmap = LinearSegmentedColormap.from_list("hypso",
    [(0.0, "#4a7c3a"), (0.05, "#7ba05b"), (0.15, "#c8b98a"),
     (0.35, "#a67c52"), (0.6, "#8b5a3c"), (0.85, "#6b4423"),
     (1.0, "#ffffff")])
ocean_cmap = LinearSegmentedColormap.from_list("bathy",
    [(0.0, "#0a2540"), (0.5, "#1c4b70"), (1.0, "#78a8c8")])

def render_L3(name, ridx=None):
    if ridx is None:
        el = elev; ln = land; oc = ocean_mask; co = coast
    else:
        el = crop(elev, ridx); ln = crop(land, ridx)
        oc = crop(ocean_mask.astype(np.uint8), ridx).astype(bool)
        co = crop(coast.astype(np.uint8), ridx).astype(bool)
    h, w = el.shape
    img = np.full((h, w, 3), 220, dtype=np.uint8)
    land_valid = (ln > 0)
    if land_valid.any():
        v = np.clip(el.astype(np.float32), 0, 28000) / 28000.0
        lc = (land_cmap(v)[:, :, :3] * 255).astype(np.uint8)
        img[land_valid] = lc[land_valid]
    ocean_valid = (ln == 0)
    if ocean_valid.any():
        v = (np.clip(el.astype(np.float32), -20000, 0) + 20000) / 20000.0
        oc_c = (ocean_cmap(v)[:, :, :3] * 255).astype(np.uint8)
        img[ocean_valid] = oc_c[ocean_valid]
    img[co] = np.array([20, 20, 20], dtype=np.uint8)
    return save_2x(img, f"{OUT}/L3_topo_{name}_ANNUAL.png")

# ==============================================================
# L7 KOPPEN
# ==============================================================
k = np.load(f"{DATA}/l7_koppen_v12.npz", allow_pickle=True)
kop = k["KZONE"]
KOP_COLORS = {
    1:  "#006837", 2:  "#31a354", 3:  "#78c679",
    10: "#e6ab02", 11: "#f4a582", 12: "#fdd8a0", 13: "#f5cba7",
    20: "#d94801", 21: "#f16913", 22: "#fd8d3c",
    23: "#8c510a", 24: "#bf812d", 25: "#dfc27d",
    26: "#f7cb4c", 27: "#fdb863", 28: "#e6f598",
    30: "#762a83", 31: "#9970ab", 32: "#c2a5cf", 33: "#e7d4e8",
    34: "#4575b4", 35: "#74add1", 36: "#abd9e9", 37: "#e0f3f8",
    38: "#5aae61", 39: "#a6dba0", 40: "#d9f0d3", 41: "#f7f7f7",
    50: "#dedede", 51: "#ffffff",
}
def hex_rgb(hx):
    hx = hx.lstrip('#')
    return np.array([int(hx[0:2],16), int(hx[2:4],16), int(hx[4:6],16)], dtype=np.uint8)

def render_L7(name, ridx=None):
    if ridx is None:
        kz = kop; ln = land; oc = ocean_mask; co = coast; lk = lake_mask
    else:
        kz = crop(kop, ridx); ln = crop(land, ridx)
        oc = crop(ocean_mask.astype(np.uint8), ridx).astype(bool)
        co = crop(coast.astype(np.uint8), ridx).astype(bool)
        lk = crop(lake_mask.astype(np.uint8), ridx).astype(bool)
    img = option_a_base(kz.shape, oc, co, lk)
    for c, hx in KOP_COLORS.items():
        img[(kz == c) & ~oc] = hex_rgb(hx)
    img[co] = COAST_RGB  # re-stroke coast on top
    return save_2x(img, f"{OUT}/L7_koppen_{name}_ANNUAL.png")

def main():
    t0 = time.time()
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    results = []
    if what in ("all", "L3", "L3_global"):
        sz = render_L3("global"); results.append(("L3_topo_global_ANNUAL", sz))
    if what in ("all", "L3", "L3_cont"):
        for name, bbox in CONTINENTS.items():
            ridx = crop_bbox_indices(bbox)
            sz = render_L3(name, ridx); results.append((f"L3_topo_{name}_ANNUAL", sz))
    if what in ("all", "L7", "L7_global"):
        sz = render_L7("global"); results.append(("L7_koppen_global_ANNUAL", sz))
    if what in ("all", "L7", "L7_cont"):
        for name, bbox in CONTINENTS.items():
            ridx = crop_bbox_indices(bbox)
            sz = render_L7(name, ridx); results.append((f"L7_koppen_{name}_ANNUAL", sz))
    for name, sz in results:
        print(f"  {name}.png: {sz/1024:.1f} KB")
    print(f"total {len(results)} files in {time.time()-t0:.1f}s")

if __name__ == "__main__":
    main()

# ==============================================================
# L6 PRECIPITATION
# ==============================================================
_l6 = None
def l6():
    global _l6
    if _l6 is None:
        _l6 = np.load(f"{DATA}/l6_precip_v12.npz")
    return _l6

# Precip colormap: perceptual, dry=tan, wet=deep blue
PRECIP_CMAP = LinearSegmentedColormap.from_list("precip",
    [(0.0, "#8b6f47"), (0.06, "#c8ad7f"), (0.12, "#e6d3a3"),
     (0.20, "#c8e6c0"), (0.35, "#7dc78e"),
     (0.55, "#3a95c0"), (0.75, "#1f5a99"), (1.0, "#0a2a5a")])

PRECIP_VMIN, PRECIP_VMAX = 0, 3000  # mm/yr

def _render_precip_panel(P, ln, oc, co, lk, vmin=PRECIP_VMIN, vmax=PRECIP_VMAX):
    img = option_a_base(P.shape, oc, co, lk)
    land_valid = (ln > 0)
    if land_valid.any():
        v = np.clip(P, vmin, vmax)
        v = (v - vmin) / (vmax - vmin)
        rgb = (PRECIP_CMAP(v)[:, :, :3] * 255).astype(np.uint8)
        img[land_valid] = rgb[land_valid]
    img[co] = COAST_RGB
    return img

def render_L6_annual(name, ridx=None):
    Pann = l6()["Pann"]
    if ridx is None:
        P = Pann; ln = land; oc = ocean_mask; co = coast; lk = lake_mask
    else:
        P = crop(Pann, ridx); ln = crop(land, ridx)
        oc = crop(ocean_mask.astype(np.uint8), ridx).astype(bool)
        co = crop(coast.astype(np.uint8), ridx).astype(bool)
        lk = crop(lake_mask.astype(np.uint8), ridx).astype(bool)
    img = _render_precip_panel(P, ln, oc, co, lk)
    return save_2x(img, f"{OUT}/L6_precip_{name}_ANNUAL.png")

# Seasonal: 4-panel PNG (DJF, MAM, JJA, SON), each panel is a mean of monthly totals ×3 (to keep mm as seasonal cumulative)
SEASONS = [("DJF", [11,0,1]), ("MAM", [2,3,4]), ("JJA", [5,6,7]), ("SON", [8,9,10])]

def render_L6_seasonal(name, ridx=None):
    Pmon = l6()["Pmon"]
    if ridx is None:
        oc = ocean_mask; co = coast; lk = lake_mask; ln = land
        Pmon_c = Pmon
    else:
        Pmon_c = np.stack([crop(Pmon[i], ridx) for i in range(12)])
        ln = crop(land, ridx)
        oc = crop(ocean_mask.astype(np.uint8), ridx).astype(bool)
        co = crop(coast.astype(np.uint8), ridx).astype(bool)
        lk = crop(lake_mask.astype(np.uint8), ridx).astype(bool)
    h, w = Pmon_c.shape[1:]
    # Compose 2x2 grid; each panel scaled to seasonal accumulation, cap at 1500 mm/season
    grid_img = np.full((h*2 + 30, w*2 + 30, 3), 245, dtype=np.uint8)
    labels = []
    for i, (season, months) in enumerate(SEASONS):
        P = Pmon_c[months].sum(axis=0)  # seasonal total mm (sum of 3 months)
        panel = _render_precip_panel(P, ln, oc, co, lk, vmin=0, vmax=1500)
        r = (i // 2); c = (i % 2)
        y0, x0 = 10 + r*(h+10), 10 + c*(w+10)
        grid_img[y0:y0+h, x0:x0+w] = panel
        labels.append((season, y0, x0, h, w))
    # Save via matplotlib to add season labels
    fig = plt.figure(figsize=(grid_img.shape[1]/300, grid_img.shape[0]/300), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(grid_img)
    ax.set_axis_off()
    for season, y0, x0, hh, ww in labels:
        ax.text(x0 + 20, y0 + 40, season, fontsize=18, color='black',
                fontweight='bold', bbox=dict(facecolor='white', edgecolor='none', pad=3))
    # save at 2x nominal
    tmp_png = f"/tmp/tmp_seas_{name}.png"
    fig.savefig(tmp_png, dpi=300, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    # Upscale to 2x native
    im = Image.open(tmp_png)
    out_path = f"{OUT}/L6_precip_{name}_SEASONAL.png"
    target_w = w*2*2 + 60  # rough 2x
    target_h = h*2*2 + 60
    im.resize((im.size[0], im.size[1]), Image.LANCZOS).save(out_path, optimize=True)
    os.remove(tmp_png)
    return os.path.getsize(out_path)

# ==============================================================
# L8 HYDROLOGY (annual only)
# ==============================================================
_l8 = None
def l8():
    global _l8
    if _l8 is None:
        _l8 = np.load(f"{DATA}/l8_hydro_v12.npz")
    return _l8

RIVER_COLORS = {
    1: (170, 200, 220),
    2: (110, 160, 200),
    3: (60, 120, 180),
    4: (25, 80, 160),
    5: (10, 40, 120),
}

def render_L8(name, ridx=None):
    z = l8()
    rivers = z["rivers"]; endo = z["endorheic"]; playa = z["playa"]; delt = z["deltas"]
    if ridx is None:
        rv = rivers; en = endo; pl = playa; dl = delt
        ln = land; oc = ocean_mask; co = coast; lk = lake_mask
    else:
        rv = crop(rivers, ridx); en = crop(endo, ridx); pl = crop(playa, ridx); dl = crop(delt, ridx)
        ln = crop(land, ridx)
        oc = crop(ocean_mask.astype(np.uint8), ridx).astype(bool)
        co = crop(coast.astype(np.uint8), ridx).astype(bool)
        lk = crop(lake_mask.astype(np.uint8), ridx).astype(bool)
    img = option_a_base(rv.shape, oc, co, lk)
    # endorheic basins: light salmon tint on land
    img[(en & (ln > 0))] = np.array([245, 220, 200], dtype=np.uint8)
    # playa (salt pan): pale yellow
    img[pl] = np.array([245, 240, 190], dtype=np.uint8)
    # rivers by class
    for cls, rgb in RIVER_COLORS.items():
        img[rv == cls] = np.array(rgb, dtype=np.uint8)
    # deltas: darker blue accent
    img[dl] = np.array([15, 60, 130], dtype=np.uint8)
    # coast on top
    img[co] = COAST_RGB
    return save_2x(img, f"{OUT}/L8_hydro_{name}_ANNUAL.png")

# ==============================================================
# L9 STORM (annual + seasonal). L9 arrays are half-res (875×1750, 16 time slots)
# ==============================================================
_l9 = None
def l9():
    global _l9
    if _l9 is None:
        z = np.load(f"{DATA}/l9_storm_v12.npz")
        _l9 = {
            "convective_index": z["convective_index"][:],
            "tc_genesis_potential": z["tc_genesis_potential"][:],
            "monsoon_domain": z["monsoon_domain"][:],
            "storm_track_density": z["storm_track_density"][:],
        }
    return _l9

def _l9_upscale(arr_l9, target_shape):
    """Upscale 875×1750 array to 2625×5250 via PIL nearest."""
    im = Image.fromarray(arr_l9.astype(np.float32))
    return np.array(im.resize((target_shape[1], target_shape[0]), Image.BILINEAR))

STORM_CMAP = LinearSegmentedColormap.from_list("storm",
    [(0.0, "#f4f4f0"), (0.2, "#fddc82"), (0.5, "#f28c38"), (0.8, "#b8322d"), (1.0, "#4a0a17")])

def _render_storm_panel(conv_index, tc_gen, monsoon, ln, oc, co, lk):
    """Render one storm panel: convective intensity as fill, monsoon boundary as edge, TC as hatched red."""
    img = option_a_base(conv_index.shape, oc, co, lk)
    land_valid = (ln > 0)
    # Convective intensity on land
    if land_valid.any():
        v = np.clip(conv_index, 0, 1)
        rgb = (STORM_CMAP(v)[:, :, :3] * 255).astype(np.uint8)
        img[land_valid] = rgb[land_valid]
    # Monsoon-domain outline: dashed-ish overlay — mark cells at monsoon edge
    if monsoon is not None:
        mon = (monsoon > 0)
        mon_edge = mon & ~ndimage.binary_erosion(mon)
        img[mon_edge] = np.array([80, 30, 100], dtype=np.uint8)
    # TC genesis: over ocean where >0.3, blend with pinkish
    if tc_gen is not None:
        tc = np.clip(tc_gen, 0, 1)
        strong = tc > 0.3
        # Only over ocean
        strong &= oc
        img[strong] = np.array([220, 40, 80], dtype=np.uint8)
    img[co] = COAST_RGB
    return img

def render_L9_annual(name, ridx=None):
    z = l9()
    # Aggregate over the 16 time slots (annual mean)
    conv_annual = z["convective_index"].mean(axis=0)
    tc_annual   = z["tc_genesis_potential"].mean(axis=0)
    monsoon     = z["monsoon_domain"]

    # Upscale to full grid
    conv_full = _l9_upscale(conv_annual, (H, W))
    tc_full   = _l9_upscale(tc_annual, (H, W))
    mon_full  = _l9_upscale(monsoon.astype(np.float32), (H, W)) > 0.5

    if ridx is None:
        conv = conv_full; tc = tc_full; mon = mon_full
        ln = land; oc = ocean_mask; co = coast; lk = lake_mask
    else:
        conv = crop(conv_full, ridx); tc = crop(tc_full, ridx); mon = crop(mon_full.astype(np.uint8), ridx).astype(bool)
        ln = crop(land, ridx)
        oc = crop(ocean_mask.astype(np.uint8), ridx).astype(bool)
        co = crop(coast.astype(np.uint8), ridx).astype(bool)
        lk = crop(lake_mask.astype(np.uint8), ridx).astype(bool)
    img = _render_storm_panel(conv, tc, mon, ln, oc, co, lk)
    return save_2x(img, f"{OUT}/L9_storm_{name}_ANNUAL.png")

L9_SEASONS = [("DJF", list(range(13,16))+[0]), ("MAM", [1,2,3,4]),
              ("JJA", [5,6,7,8]), ("SON", [9,10,11,12])]

def render_L9_seasonal(name, ridx=None):
    z = l9()
    ci = z["convective_index"]; tg = z["tc_genesis_potential"]; monsoon = z["monsoon_domain"]
    if ridx is None:
        panels = []
        for season, slots in L9_SEASONS:
            conv = _l9_upscale(ci[slots].mean(axis=0), (H, W))
            tc   = _l9_upscale(tg[slots].mean(axis=0), (H, W))
            mon  = _l9_upscale(monsoon.astype(np.float32), (H, W)) > 0.5
            panels.append(_render_storm_panel(conv, tc, mon, land, ocean_mask, coast, lake_mask))
    else:
        panels = []
        for season, slots in L9_SEASONS:
            conv_f = _l9_upscale(ci[slots].mean(axis=0), (H, W))
            tc_f   = _l9_upscale(tg[slots].mean(axis=0), (H, W))
            mon_f  = _l9_upscale(monsoon.astype(np.float32), (H, W)) > 0.5
            conv = crop(conv_f, ridx); tc = crop(tc_f, ridx); mon = crop(mon_f.astype(np.uint8), ridx).astype(bool)
            ln = crop(land, ridx)
            oc = crop(ocean_mask.astype(np.uint8), ridx).astype(bool)
            co = crop(coast.astype(np.uint8), ridx).astype(bool)
            lk = crop(lake_mask.astype(np.uint8), ridx).astype(bool)
            panels.append(_render_storm_panel(conv, tc, mon, ln, oc, co, lk))
    h, w = panels[0].shape[:2]
    grid = np.full((h*2 + 30, w*2 + 30, 3), 245, dtype=np.uint8)
    for i, (season, _) in enumerate(L9_SEASONS):
        r, c = i//2, i%2
        y0, x0 = 10 + r*(h+10), 10 + c*(w+10)
        grid[y0:y0+h, x0:x0+w] = panels[i]

    # Add season labels via matplotlib
    fig = plt.figure(figsize=(grid.shape[1]/300, grid.shape[0]/300), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(grid); ax.set_axis_off()
    for i, (season, _) in enumerate(L9_SEASONS):
        r, c = i//2, i%2
        y0, x0 = 10 + r*(h+10), 10 + c*(w+10)
        ax.text(x0 + 20, y0 + 40, season, fontsize=18, color='black', fontweight='bold',
                bbox=dict(facecolor='white', edgecolor='none', pad=3))
    tmp_png = f"/tmp/tmp_l9seas_{name}.png"
    fig.savefig(tmp_png, dpi=300, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    out_path = f"{OUT}/L9_storm_{name}_SEASONAL.png"
    Image.open(tmp_png).save(out_path, optimize=True)
    os.remove(tmp_png)
    return os.path.getsize(out_path)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    t0 = time.time()
    results = []
    if what.startswith("L6_ann"):
        if what == "L6_ann_g":
            results.append(("L6_precip_global_ANNUAL", render_L6_annual("global")))
        else:
            for name, bbox in CONTINENTS.items():
                ridx = crop_bbox_indices(bbox)
                results.append((f"L6_precip_{name}_ANNUAL", render_L6_annual(name, ridx)))
    elif what.startswith("L6_seas"):
        if what == "L6_seas_g":
            results.append(("L6_precip_global_SEASONAL", render_L6_seasonal("global")))
        else:
            for name, bbox in CONTINENTS.items():
                ridx = crop_bbox_indices(bbox)
                results.append((f"L6_precip_{name}_SEASONAL", render_L6_seasonal(name, ridx)))
    elif what.startswith("L8"):
        if what == "L8_g":
            results.append(("L8_hydro_global_ANNUAL", render_L8("global")))
        else:
            for name, bbox in CONTINENTS.items():
                ridx = crop_bbox_indices(bbox)
                results.append((f"L8_hydro_{name}_ANNUAL", render_L8(name, ridx)))
    elif what.startswith("L9_ann"):
        if what == "L9_ann_g":
            results.append(("L9_storm_global_ANNUAL", render_L9_annual("global")))
        else:
            for name, bbox in CONTINENTS.items():
                ridx = crop_bbox_indices(bbox)
                results.append((f"L9_storm_{name}_ANNUAL", render_L9_annual(name, ridx)))
    elif what.startswith("L9_seas"):
        if what == "L9_seas_g":
            results.append(("L9_storm_global_SEASONAL", render_L9_seasonal("global")))
        else:
            for name, bbox in CONTINENTS.items():
                ridx = crop_bbox_indices(bbox)
                results.append((f"L9_storm_{name}_SEASONAL", render_L9_seasonal(name, ridx)))
    else:
        pass
    for name, sz in results:
        print(f"  {name}.png: {sz/1024:.1f} KB")
    print(f"total {len(results)} files in {time.time()-t0:.1f}s")
