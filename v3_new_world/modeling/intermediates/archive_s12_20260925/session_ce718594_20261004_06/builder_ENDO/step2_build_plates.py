"""step2_build_plates.py -- one R117-9 decision plate per sheet (11 sheets; farhold_group skipped,
zero basins). Hillshade background + basins filled by volume (warm ramp) + index labels (C1, C2,
... per continent, by volume) + continent boundary where the sheet is split (LP, AU) + exempt
basins (ALTB / Riftlands sub-basins) hatched in a distinct colour + locator (the continent-ID
raster itself) + scale bar + lat/lon graticule + legend + the R117-9 question.

Run after step1_build_candidates.py (reads candidates_by_continent.json it wrote).
One sheet at a time; each sheet's big rasters are dropped before the next is loaded.
"""
import gc
import json
import math
import sys
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib import cm, colors as mcolors
from matplotlib.patches import Patch
import numpy as np
from scipy.ndimage import binary_dilation, generate_binary_structure, iterate_structure

import endo_lib as L

_DILATE_STRUCT = iterate_structure(generate_binary_structure(2, 1), 2)  # ~radius-2 disk, cosmetic only

DISPLAY_NAME = {
    "ela_tarem": "Ela Tarëm", "alturasia": "Alturëasia", "kal_torith": "Kal Torith",
    "kal_ushar": "Kal Ushar", "karas_guran": "Karas Guran", "kethara": "Kethara",
    "maris": "Maris", "polnaria": "Polnaria", "sironia": "Sironia",
    "lp": "Lishan / Palantine", "arisca_ulthwain": "Ulthwain / Arisca",
}

EXEMPT_RGB = np.array([106, 90, 205]) / 255.0   # slateblue
OCEAN_RGB = np.array([168, 198, 224]) / 255.0   # light blue
CMAP = matplotlib.colormaps["YlOrRd"]


def block_mean(a, s):
    H, W = a.shape
    H2, W2 = (H // s) * s, (W // s) * s
    a = a[:H2, :W2]
    return a.reshape(H2 // s, s, W2 // s, s).mean(axis=(1, 3))


def block_any(a, s):
    H, W = a.shape
    H2, W2 = (H // s) * s, (W // s) * s
    a = a[:H2, :W2]
    return a.reshape(H2 // s, s, W2 // s, s).any(axis=(1, 3))


def hillshade(elev, azdeg=315, altdeg=45, z=3.0):
    """Simple analytic hillshade (no scipy needed); elev in native units, any cellsize (cosmetic)."""
    gy, gx = np.gradient(elev.astype(np.float32) * z)
    slope = np.pi / 2.0 - np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    az = np.radians(azdeg); alt = np.radians(altdeg)
    shaded = np.sin(alt) * np.sin(slope) + np.cos(alt) * np.cos(slope) * np.cos(az - aspect)
    return np.clip(shaded, 0, 1)


def nice_interval(span, target_n=6):
    for step in [0.5, 1, 2, 5, 10, 15, 20, 30, 45, 60]:
        if span / step <= target_n:
            return step
    return 60


def build_locator(cid_full, s_loc=24):
    """Mini overview: the continent-ID raster itself, heavily downsampled."""
    ds = block_mean(cid_full.astype(np.float32), s_loc)
    rgb = np.zeros(ds.shape + (3,))
    rgb[ds < 0.5] = OCEAN_RGB            # id 0 = non-land
    palette = [np.array([0.55, 0.47, 0.33]), np.array([0.35, 0.55, 0.35])]
    for k, col in enumerate(palette, start=1):
        m = (ds >= k - 0.5) & (ds < k + 0.5)
        rgb[m] = col
    return rgb


def render_sheet(slug):
    disp = DISPLAY_NAME[slug]
    print(f"=== {slug} ({disp}) ===")
    with L.Timer(f"{slug} load"):
        elev = np.load(L.elev_path(slug)).astype(np.float32)
        cid = np.load(L.continent_ids_path(slug))
        dep = np.load(L.depression_labels_path(slug))["labels"]
        H, W = elev.shape

    cbc = json.load(open(L.WORKDIR / "candidates_by_continent.json", encoding="utf-8"))
    conts = [c for c in cbc["continents"] if c["sheet"] == slug]
    is_split = slug in L.SPLIT_SHEETS

    S = max(1, -(-max(H, W) // 1600))  # ceil
    with L.Timer(f"{slug} downsample+hillshade"):
        elev_ds = block_mean(elev, S)
        hs = hillshade(elev_ds)
        land_ds = elev_ds > 0.0
    Hd, Wd = elev_ds.shape

    # ---- background RGB: grey hillshade on land, flat ocean ------------------------------
    bg = np.empty(elev_ds.shape + (3,), np.float32)
    grey = 0.32 + 0.55 * hs  # keep in a legible mid range
    bg[..., 0] = grey; bg[..., 1] = grey; bg[..., 2] = grey
    bg[~land_ds] = OCEAN_RGB

    # ---- basin fills -----------------------------------------------------------------------
    # for a split sheet, two continents each count their own C1, C2, ... -- tag the PLATE label
    # with the continent's initial so "C1" appearing twice isn't read as the same basin twice;
    # the CSV keeps the plain per-continent index as the brief specifies.
    all_basins = []
    for c in conts:
        tag = c["name"][0].upper() if is_split else ""
        for b in c["basins"]:
            b = dict(b)
            b["plate_label"] = f"{tag}{b['index'][1:]}" if is_split else b["index"]
            all_basins.append(b)
    vols = np.array([b["volume_km3"] for b in all_basins if not b["exempt"]])
    if len(vols):
        lo, hi = np.log10(vols.min()), np.log10(max(vols.max(), vols.min() * 1.0001))
    else:
        lo, hi = 0.0, 1.0
    norm = mcolors.Normalize(vmin=lo, vmax=hi)

    overlay_rgb = bg.copy()
    exempt_mask_ds = np.zeros((Hd, Wd), bool)
    label_pts = []  # (row, col, text, is_exempt)

    with L.Timer(f"{slug} basin masks ({len(all_basins)} basins)"):
        for b in all_basins:
            full_mask = dep == int(b["basin_id"])
            m_ds = block_any(full_mask, S)
            if not m_ds.any():
                continue
            ys, xs = np.nonzero(m_ds)
            cy, cx = ys.mean(), xs.mean()
            # cosmetic dilation only (rendering visibility at whole-sheet scale); centroid above
            # is from the true footprint, not the dilated one
            m_vis = binary_dilation(m_ds, structure=_DILATE_STRUCT)
            if b["exempt"]:
                col = EXEMPT_RGB
                exempt_mask_ds |= m_vis
            else:
                col = np.array(CMAP(norm(np.log10(max(b["volume_km3"], 1e-6))))[:3])
            a = 0.88
            overlay_rgb[m_vis] = (1 - a) * bg[m_vis] + a * col
            label_pts.append((cy, cx, b["plate_label"], b["exempt"]))

    # ---- continent boundary (split sheets) --------------------------------------------------
    boundary_ds = None
    if is_split:
        with L.Timer(f"{slug} continent boundary"):
            land = cid > 0
            diffx = (cid[:, 1:] != cid[:, :-1]) & land[:, 1:] & land[:, :-1]
            diffy = (cid[1:, :] != cid[:-1, :]) & land[1:, :] & land[:-1, :]
            b_full = np.zeros(cid.shape, bool)
            b_full[:, 1:] |= diffx; b_full[:, :-1] |= diffx
            b_full[1:, :] |= diffy; b_full[:-1, :] |= diffy
            boundary_ds = block_any(b_full, S).astype(float)

    # ---- geometry: graticule + scale bar -----------------------------------------------------
    g = L.sheet_geom(slug)
    is_polar = slug == "polnaria"

    del elev, dep
    if all_basins:
        del full_mask
    gc.collect()

    # ================= figure =================
    fig = plt.figure(figsize=(15, 12.5), dpi=120)
    ax = fig.add_axes([0.06, 0.10, 0.74, 0.80])
    ax.imshow(overlay_rgb, interpolation="nearest")
    ax.set_xlim(0, Wd); ax.set_ylim(Hd, 0)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(True); sp.set_color("#333333")

    # exempt hatch overlay
    if exempt_mask_ds.any():
        matplotlib.rcParams["hatch.color"] = "#1a1a1a"
        matplotlib.rcParams["hatch.linewidth"] = 0.6
        ax.contourf(np.arange(Wd), np.arange(Hd), exempt_mask_ds.astype(float),
                    levels=[0.5, 1.5], colors="none", hatches=["////"])

    # continent boundary
    if boundary_ds is not None and boundary_ds.any():
        ax.contour(np.arange(Wd), np.arange(Hd), boundary_ds, levels=[0.5],
                    colors="#7a1020", linewidths=1.6, linestyles="--")

    # basin index labels
    halo = [pe.withStroke(linewidth=2.2, foreground="white")]
    for cy, cx, txt, is_ex in label_pts:
        ax.text(cx, cy, txt, fontsize=6.6, color="#101010", ha="center", va="center",
                fontweight="bold", path_effects=halo, zorder=5)

    # ---- graticule ----------------------------------------------------------------------
    if is_polar:
        cx0, cy0, ppd, rot, flip = g.cx / S, g.cy / S, g.ppd / S, g.rot, g.flip
        lat_corner = g.latlon(0, 0)[0]
        lat_step = nice_interval(abs(lat_corner - (-90)), 5)
        lat0 = -90 + lat_step * (1 + int(min(lat_corner, -lat_corner) // lat_step))
        th = np.linspace(0, 2 * np.pi, 361)
        for lat in np.arange(lat0, 0, lat_step):
            r = (lat + 90) * ppd
            if r <= 0 or r > max(Hd, Wd):
                continue
            xs = cx0 + r * np.cos(th); ys = cy0 + r * np.sin(th)
            ax.plot(xs, ys, color="#555555", lw=0.5, alpha=0.6)
            ax.text(cx0, cy0 - r, f"{lat:.0f}°", fontsize=5.5, color="#333333",
                    ha="center", va="bottom", path_effects=halo)
        for lon in np.arange(0, 360, 30):
            th1 = np.radians((lon if not flip else -lon) + rot)
            r_max = min(Hd, Wd) * 0.72
            ax.plot([cx0, cx0 + r_max * np.cos(th1)], [cy0, cy0 + r_max * np.sin(th1)],
                    color="#555555", lw=0.4, alpha=0.5)
            ax.text(cx0 + r_max * 1.02 * np.cos(th1), cy0 + r_max * 1.02 * np.sin(th1),
                    f"{lon:.0f}°", fontsize=5.0, color="#333333", ha="center", va="center",
                    path_effects=halo)
        scale_lat = max(lat_corner, -89)
    else:
        lat0y, _ = g.latlon(0, 0); latHy, _ = g.latlon(H - 1, 0)
        _, lon0x = g.latlon(0, 0); _, lonWx = g.latlon(0, W - 1)
        lat_step = nice_interval(abs(latHy - lat0y))
        lon_step = nice_interval(abs(((lonWx - lon0x + 180) % 360) - 180))
        lo_lat, hi_lat = sorted([lat0y, latHy])
        start = math.ceil(lo_lat / lat_step) * lat_step
        for lat in np.arange(start, hi_lat, lat_step):
            y_native = (lat - lat0y) / (latHy - lat0y) * (H - 1)
            y_ds = y_native / S
            if 0 <= y_ds <= Hd:
                ax.axhline(y_ds, color="#555555", lw=0.5, alpha=0.5)
                ax.text(-Wd * 0.012, y_ds, f"{lat:.0f}°", fontsize=6, color="#333333",
                        ha="right", va="center")
        lon_span = lonWx - lon0x
        startlon = math.ceil(min(lon0x, lon0x + lon_span) / lon_step) * lon_step
        for lon in np.arange(startlon, startlon + abs(lon_span) + lon_step, lon_step):
            frac = (lon - lon0x) / lon_span if lon_span != 0 else 0
            x_native = frac * (W - 1)
            x_ds = x_native / S
            if 0 <= x_ds <= Wd:
                lon_disp = lon % 360
                ax.axvline(x_ds, color="#555555", lw=0.5, alpha=0.5)
                ax.text(x_ds, Hd * 1.01, f"{lon_disp:.0f}°", fontsize=6, color="#333333",
                        ha="center", va="top")
        scale_lat = (lat0y + latHy) / 2.0

    # ---- scale bar -------------------------------------------------------------------------
    dy_km, dx_km = g.mean_step_km() if not is_polar else (g.pa.radial_km, g.pa.radial_km)
    km_per_ds_px = dx_km * S
    target_km = 10 ** math.floor(math.log10(Wd * km_per_ds_px / 4))
    for cand in [1, 2, 5]:
        if cand * target_km <= Wd * km_per_ds_px / 3:
            bar_km = cand * target_km
    bar_px = bar_km / km_per_ds_px
    bx0, by0 = Wd * 0.03, Hd * 0.965
    ax.plot([bx0, bx0 + bar_px], [by0, by0], color="black", lw=3, solid_capstyle="butt")
    ax.text(bx0 + bar_px / 2, by0 - Hd * 0.012, f"{bar_km:,.0f} km", fontsize=7,
            ha="center", va="bottom", color="black")
    ax.text(bx0 + bar_px / 2, by0 + Hd * 0.018,
            f"(scale ≈ at lat {scale_lat:.0f}°; [PROPOSED] furniture)",
            fontsize=5.2, ha="center", va="top", color="#444444")

    # ---- right column: locator / colorbar / legend / recommendation text, each its own axes
    # (stacked top to bottom, non-overlapping) ------------------------------------------------
    lax = fig.add_axes([0.805, 0.66, 0.17, 0.24])
    loc_rgb = build_locator(cid)
    lax.imshow(loc_rgb, interpolation="nearest")
    lax.set_xticks([]); lax.set_yticks([])
    lax.set_title("locator (continent-ID raster)", fontsize=6.5)
    for sp in lax.spines.values():
        sp.set_color("#333333")

    sm = cm.ScalarMappable(norm=norm, cmap=CMAP)
    cax = fig.add_axes([0.825, 0.575, 0.012, 0.07])
    cb = fig.colorbar(sm, cax=cax)
    cb.set_label("basin volume, km³ (log₁₀)", fontsize=6.5)
    cb.ax.tick_params(labelsize=5.5)

    handles = [Patch(facecolor=EXEMPT_RGB, edgecolor="#1a1a1a", hatch="////",
                      label="exempt (ALTB / Riftlands sub-basin) -- not a candidate")]
    if is_split:
        handles.append(plt.Line2D([0], [0], color="#7a1020", lw=1.6, ls="--",
                                   label="continent boundary"))
    if is_split:
        prefix_key = ", ".join(f"{c['name'][0].upper()}={c['name']}" for c in conts)
        cn_meaning = textwrap.fill(f"Cn = volume rank within its continent; map label "
                                    f"prefix {prefix_key}", width=28)
    else:
        cn_meaning = "Cn label = volume rank within its continent"
    handles.append(Patch(facecolor="none", edgecolor="none", label=cn_meaning))
    lgax = fig.add_axes([0.805, 0.36, 0.17, 0.20])
    lgax.axis("off")
    lgax.legend(handles=handles, loc="upper left", fontsize=6.0, frameon=False,
                bbox_to_anchor=(0.0, 1.0))

    # per-continent recommendation text block (CSV's plain Cn index; plate shows the tagged form)
    recax = fig.add_axes([0.805, 0.10, 0.17, 0.24])
    recax.axis("off")
    lines = []
    for c in conts:
        lines.append(f"{c['name']}: n={len(c['basins'])}")
        rec = c["recommendation"]
        lines.extend(textwrap.wrap("  " + rec, width=34))
        lines.append("")
    recax.text(0.0, 1.0, "\n".join(lines), fontsize=5.6, va="top", ha="left",
               family="monospace", transform=recax.transAxes)

    # ---- title + question -------------------------------------------------------------------
    cont_names = " / ".join(c["name"] for c in conts)
    fig.text(0.5, 0.965, f"{disp} — R117-9 endorheic-slot candidates", fontsize=14,
              ha="center", fontweight="bold")
    fig.text(0.5, 0.94,
              f"mountain-enclosed basins ≥ 1,000 km² ({cont_names}); S13 plan r2 §2.1 H3",
              fontsize=8.5, ha="center", color="#333333")
    if is_split:
        qtext = (f"R117-9 allows ONE kept endorheic basin PER CONTINENT shown here ({cont_names}). "
                 f"Keep which (C#) on each, or none? All others get designed outlet valleys.")
    else:
        qtext = ("R117-9 allows ONE kept endorheic basin on this continent. Keep which (C#), "
                 "or none? All others get designed outlet valleys.")
    fig.text(0.5, 0.025, qtext, fontsize=9.5, ha="center", va="bottom",
              bbox=dict(boxstyle="round,pad=0.4", facecolor="#fff6cc", edgecolor="#8a6d00"))

    out_path = L.WORKDIR / f"{slug}_endorheic_decision_plate.png"
    fig.savefig(out_path, facecolor="white")
    plt.close(fig)
    print(f"wrote {out_path}  ({Wd}x{Hd} downsample S={S})")
    del elev_ds, hs, bg, overlay_rgb, cid
    gc.collect()


def main():
    slugs = sys.argv[1:] or L.SHEET_ORDER
    for slug in slugs:
        with L.Timer(f"TOTAL {slug}"):
            render_sheet(slug)


if __name__ == "__main__":
    main()
