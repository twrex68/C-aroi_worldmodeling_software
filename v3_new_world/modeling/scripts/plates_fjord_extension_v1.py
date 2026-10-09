#!/usr/bin/env python3
r"""plates_fjord_extension_v1.py -- the R117-2 author plates for l3_fjord_extension_v1 (Agent F2 draft, 2026-10-02;
FIXED by Agent F3, 2026-10-02: R117-2 rejected the F2 draft plates as unreadable -- see "F3 FIXES" below).
PROPOSED for installation in v3_new_world/modeling/scripts/. Every plate carries a locator inset, a scale bar, a
lat/lon graticule, a legend and a caption that states what is shown and what is being decided (R117-2; the plate
memory note).

    python plates_fjord_extension_v1.py --slug lp \
        --out ../intermediates/rf1/fjord_extension_<tag>_lp \            # the producer's --out dir (ledger + arrays)
        --base-heights ../intermediates/rf1/drainage_integrity_20261001_b1_cc_lp/lp_elev_integrity.npy \
        --partition partition_20261001_b1_cc_lp \                        # the BASE partition (land / lake context)
        --fjord-regions fjord_regions_20260926_v2_lp \
        --plates-dir ../../../Review/overlays\ and\ ai\ output/S12_fjord_extension/ \
        [--n-zooms 4] [--zoom-ids LP-FX-00962-06432,...] [--zoom-km 220] [--overview-only] [--no-r13]
        [--world-stitch <path to world_stitch_v2.npz>] [--dpi 150] [--panel-target-km 900] [--panel-max-km 1300]
        [--grade-radius-km 80]

PLATES (R117-2: overviews first, zooms second):
 * <slug>_fjordext_overview.png (or _p1/_p2/_p3 if split) -- the fjord coast, cropped to the fjord-country bounding
   box + margin; every candidate marked selected / eligible-not-selected / scanned-ineligible; the fjord regions
   outlined; the two R13 bodies ringed (LP). World locator inset, scale bar, lat/lon graticule, legend, caption with
   the counts (N eligible, K selected, actual fraction, by region, PANEL-LOCAL counts too) and the [PROPOSED]
   thresholds.
 * <slug>_fjordext_zoom_<id>.png -- one selected system at ~150-300 km: BEFORE | AFTER (new water) | the cross-section
   (the authored U at the mouth and a mid station; the native flat-floor storage shown) | the long profile (bed depth
   vs thalweg distance, every branch, forks and terminations). Each map panel has a scale bar, lat/lon ticks and a
   world locator; BEFORE and AFTER share IDENTICAL extents.
 * <slug>_fjordext_r13_<mid>.png -- each opened R13 enclosed fjord: BEFORE | AFTER, the crossing, the natural width,
   the actual carved mouth-bed depth and the R117-6 sill contract (the marine stage realizes it). World locator.
   Caption states the decision.

F3 FIXES (R117-2 rejected the F2 draft; the defects and what changed here):
 (a) OVERVIEW markers were unreadable at full-sheet scale. Fix: markers enlarged (selected = filled star >= 9 px,
     sized by drainage area; eligible-not-selected = ring >= 7 px; ineligible = small grey) and, when the fjord
     coast's physical span exceeds --panel-max-km, the overview is SPLIT into 2-3 panels (panel_split()), each with
     its own per-region eligible/selected counts in the caption alongside the sheet-wide totals.
 (b) The LOCATOR was only the sheet's own silhouette. Fix: world_locator() draws the WORLD land mask (from the base
     stitch's 65 km grid, world_stitch_v2.npz) with the plate's extent as a red box, on every plate.
 (c) ZOOM's AFTER panel was clipped (autoscale expanded the view when the thalweg overlay was added, after the
     image's extent had already been set, shrinking the image inside its axes box). Fix: autoscale is turned off
     (ax.set_autoscale_on(False)) immediately after the extent is fixed, BEFORE any overlay is drawn, for both BEFORE
     and AFTER -- they now share identical extents by construction. The "Grade reach D = ?" caption placeholder is
     filled with a MEASURED value (measure_grade_reach(): max distance from this system's own new water to a land
     cell lowered by the grade, AFTER vs BEFORE, within --grade-radius-km) -- labelled as measured, not the
     producer's internal (unexposed) D_grade_km parameter, which the producer's ledger does not serialize per system.
 (d) Missing plates for Kethara and Kal Torith: this script is unchanged in its per-sheet contract; a driver runs it
     once per sheet (see RUNBOOK). No code change here beyond being correct for every sheet.

This script only READS the producer's outputs; it changes no terrain. It needs the producer's <slug>_elev_fjordext.npy
for BEFORE/AFTER (a real run, not --dry-count); with only a dry ledger it draws the overview alone.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                     # noqa: E402
from matplotlib.patches import Rectangle            # noqa: E402
from matplotlib.lines import Line2D                 # noqa: E402
import matplotlib.colors as mcolors                 # noqa: E402

_P = Path(__file__).resolve().parents
PROJECT = next((p for p in _P if (p / "v3_new_world").exists()),
               Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"))
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
if str(SCRIPTS) not in sys.path:
    sys.path.append(str(SCRIPTS))
import cearoi_s12_sheet_geom_v3 as G3               # noqa: E402

SEA = "#1b3b63"
NEWW = "#17c1d6"
TERR = plt.get_cmap("terrain")
WORLD_STITCH_DEFAULT = RF / "world_stitch_20261001_b1_v2" / "world_stitch_v2.npz"
DPI_DEFAULT = 150.0


def resolve(name):
    p = Path(name)
    return p if p.exists() else RF / name


def land_rgb(z, cls, land, newwater=None, vmax=2200.0):
    """An elevation tint: land on terrain, old water deep blue, new fjord water bright cyan."""
    rgb = np.zeros(z.shape + (3,), np.float32)
    zl = np.clip(z, 0, vmax) / vmax
    t = TERR(0.25 + 0.72 * zl)[..., :3]
    rgb[:] = t
    water = np.isin(cls, (0, 1)) & ~land
    rgb[water] = mcolors.to_rgb(SEA)
    lake = (cls == 2)
    rgb[lake] = mcolors.to_rgb("#2f6f8f")
    if newwater is not None:
        rgb[newwater] = mcolors.to_rgb(NEWW)
    return rgb


def hillshade(z, dy, dx, az=315.0, alt=45.0):
    gy, gx = np.gradient(z.astype(np.float64), dy * 1000.0, dx * 1000.0)
    slope = np.pi / 2 - np.arctan(np.hypot(gy, gx))
    aspect = np.arctan2(-gx, gy)
    az_r, alt_r = np.radians(az), np.radians(alt)
    sh = np.sin(alt_r) * np.sin(slope) + np.cos(alt_r) * np.cos(slope) * np.cos(az_r - aspect)
    return np.clip(sh, 0, 1)


def shade_rgb(rgb, z, dy, dx, water):
    hs = hillshade(z, dy, dx)[..., None]
    out = rgb * (0.55 + 0.55 * hs)
    out[water] = rgb[water]
    return np.clip(out, 0, 1)


def graticule(ax, geo, y0, x0, h, w, n=6, color="0.25"):
    """Draw a lat/lon graticule on a native-index crop by contouring the lat and lon fields; label the ticks."""
    ys = np.linspace(0, h - 1, min(h, 60))
    xs = np.linspace(0, w - 1, min(w, 60))
    YY, XX = np.meshgrid(ys, xs, indexing="ij")
    la, lo, _ = geo.forward_cells((YY + y0).ravel(), (XX + x0).ravel())
    la = la.reshape(YY.shape); lo = lo.reshape(YY.shape)

    def nice(lo_, hi_, k):
        rng = hi_ - lo_
        step = max(round(rng / k, 2), 0.01)
        for s in (0.25, 0.5, 1, 2, 2.5, 5, 10, 15, 20):
            if s >= rng / k:
                step = s
                break
        return np.arange(math.ceil(lo_ / step) * step, hi_ + step, step)
    latl = nice(la.min(), la.max(), n)
    lonl = nice(lo.min(), lo.max(), n)
    cla = ax.contour(XX, YY, la, levels=latl, colors=color, linewidths=0.5, alpha=0.6, linestyles=":")
    clo = ax.contour(XX, YY, lo, levels=lonl, colors=color, linewidths=0.5, alpha=0.6, linestyles=":")
    ax.clabel(cla, fmt=lambda v: f"{v:g}\u00b0N" if v >= 0 else f"{abs(v):g}\u00b0S", fontsize=6, inline=True)
    ax.clabel(clo, fmt=lambda v: f"{v:g}\u00b0E", fontsize=6, inline=True)


def scalebar(ax, dx_km, frac=0.25, loc=(0.06, 0.06), txtcol="white", water=None):
    """F4 FIX (B3, 'keep the scale bar label off the land where possible'): when a `water` mask (2D bool, image
    pixel coords matching the displayed array) is given, try the bottom-left and bottom-right corners and use
    whichever sits more over water; the bar is drawn pointing inward from whichever corner is chosen so it stays
    on-panel. Falls back to the original fixed bottom-left placement when no mask is given."""
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    wpx = abs(x1 - x0)
    target_km = wpx * dx_km * frac
    nice = np.array([1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000])
    km = nice[np.argmin(np.abs(nice - target_km))]
    lpx = km / dx_km
    cands = [loc, (1.0 - loc[0], loc[1])]
    if water is not None and getattr(water, "size", 0):
        H, W = water.shape
        best, best_frac = cands[0], -1.0
        for cx, cy in cands:
            xa_ = x0 + (x1 - x0) * cx
            ya_ = y0 + (y1 - y0) * cy if y1 > y0 else y0 - (y0 - y1) * cy
            ry, rx = int(np.clip(ya_, 0, H - 1)), int(np.clip(xa_, 0, W - 1))
            r0, r1_ = max(0, ry - max(1, int(0.05 * H))), min(H, ry + max(1, int(0.05 * H)) + 1)
            c0, c1_ = max(0, rx - max(1, int(0.08 * W))), min(W, rx + max(1, int(0.08 * W)) + 1)
            wf = float(water[r0:r1_, c0:c1_].mean()) if r1_ > r0 and c1_ > c0 else 0.0
            if wf > best_frac:
                best_frac, best = wf, (cx, cy)
        loc = best
    xa = x0 + (x1 - x0) * loc[0]
    ya = y0 + (y1 - y0) * loc[1] if y1 > y0 else y0 - (y0 - y1) * loc[1]
    sign = 1.0 if loc[0] <= 0.5 else -1.0
    ax.plot([xa, xa + sign * lpx], [ya, ya], color=txtcol, lw=3, solid_capstyle="butt")
    ax.text(xa + sign * lpx / 2, ya, f"{km:g} km", color=txtcol, fontsize=8, ha="center", va="bottom", weight="bold")


# ============================================================================================================================
# F3 FIX (b): the WORLD locator (defect b) -- replaces the old sheet-silhouette-only locator() on every plate type.
# ============================================================================================================================
def load_world(path):
    """The base stitch's 65 km world grid: a land mask + its lat/lon axes. Tries land_major, then land_any, then
    f_land > 0.5 (whichever field the npz carries)."""
    with np.load(path) as W:
        land = None
        for k in ("land_major", "land_any", "f_land"):
            if k in W.files:
                land = W[k]
                if k == "f_land":
                    land = land > 0.5
                break
        if land is None:
            raise SystemExit(f"REFUSED: no land field (land_major/land_any/f_land) in {path}")
        lat = np.asarray(W["lat"], np.float64)
        lon = np.asarray(W["lon"], np.float64)
    return land.astype(np.float32), lat, lon


def world_locator(fig, rect, world, geo, y0, y1, x0, x1, slug=None):
    """A world-map inset with the plate's native-grid extent (y0:y1, x0:x1) marked. The extent is projected to
    lat/lon via the sheet's own geometry (8 boundary samples: corners + edge midpoints) and then to the world
    grid's row/col via linear interpolation on its (uniform) lat/lon axes.

    F4 FIX (R117-2 rejected the F3 plates -- the red extent box was too small to see): rect is now (left, bottom,
    width) -- the height is computed from width so the inset is never stretched off the world grid's true aspect
    ratio regardless of the host figure's own aspect. width defaults to ~0.30 of the figure width (was 0.08-0.17)
    at every call site. The extent is drawn as a FILLED translucent red box with a 2.5 px outline, its drawn size
    floored at 5% of the locator's width/height (centred on the true extent, so a small sheet is still visible at
    world scale), with a small red sheet-name label beside it."""
    left, bottom, width = rect[0], rect[1], rect[2]
    land, wlat, wlon = world
    fig_w, fig_h = fig.get_size_inches()
    height = width * (fig_w / fig_h) * (land.shape[0] / land.shape[1])
    axl = fig.add_axes([left, bottom, width, height])
    axl.imshow(land, cmap="Greys", origin="lower", interpolation="nearest", vmin=0, vmax=1)
    ys = np.array([y0, y0, y1 - 1, y1 - 1, (y0 + y1 - 1) / 2.0, (y0 + y1 - 1) / 2.0, y0, y1 - 1], np.float64)
    xs = np.array([x0, x1 - 1, x0, x1 - 1, x0, x1 - 1, (x0 + x1 - 1) / 2.0, (x0 + x1 - 1) / 2.0], np.float64)
    la, lo, _ = geo.forward_cells(ys, xs)
    lon_m = np.mod(lo, 360.0)
    rr = np.interp(la, wlat, np.arange(wlat.size, dtype=np.float64))
    cc = np.interp(lon_m, wlon, np.arange(wlon.size, dtype=np.float64))
    r0, r1 = float(np.min(rr)), float(np.max(rr))
    c0, c1 = float(np.min(cc)), float(np.max(cc))
    # F4 FIX: floor the drawn box at 5% of the locator's own width/height, centred on the true extent (a one- or
    # few-cell sheet extent would otherwise draw as an invisible sliver at world scale).
    min_h = 0.05 * land.shape[0]
    min_w = 0.05 * land.shape[1]
    if r1 - r0 < min_h:
        rc = (r0 + r1) / 2.0
        r0, r1 = rc - min_h / 2.0, rc + min_h / 2.0
    if c1 - c0 < min_w:
        cc_ = (c0 + c1) / 2.0
        c0, c1 = cc_ - min_w / 2.0, cc_ + min_w / 2.0
    axl.add_patch(Rectangle((c0, r0), c1 - c0, r1 - r0, facecolor="red", alpha=0.40, edgecolor="red", lw=2.5,
                            zorder=5))
    if slug:
        lx = min(c1 + 0.02 * land.shape[1], land.shape[1] - 1.0)
        ha = "left"
        if lx + 0.22 * land.shape[1] > land.shape[1] - 0.5:
            lx = max(c0 - 0.02 * land.shape[1], 0.5)
            ha = "right"
        axl.text(lx, (r0 + r1) / 2.0, slug.upper(), color="red", fontsize=7.5, weight="bold", va="center", ha=ha,
                 zorder=6, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.65))
    axl.set_xlim(-0.5, land.shape[1] - 0.5)
    axl.set_ylim(-0.5, land.shape[0] - 0.5)
    axl.set_xticks([]); axl.set_yticks([])
    axl.set_title("locator (world, 65 km grid)", fontsize=6.6)
    for sp in axl.spines.values():
        sp.set_edgecolor("0.5")


def load(outdir, base_heights, partition, regions):
    outdir = Path(outdir)
    led = json.loads((outdir / "fjord_extension.json").read_text(encoding="utf-8"))
    slug = led["slug"]
    geo = G3.sheet_geom(slug)
    z0 = np.load(base_heights).astype(np.float32)
    with np.load(resolve(partition) / f"{slug}_partition.npz") as P:
        cls = P["cls"]; land = P["land_final"].astype(bool)
    reg = None
    rp = resolve(regions) / f"{slug}_fjord_regions.npz"
    if rp.exists():
        with np.load(rp) as R:
            reg = R["region"]
    za = None
    zap = outdir / f"{slug}_elev_fjordext.npy"
    if zap.exists():
        za = np.load(zap).astype(np.float32)
    nz = None
    zp = outdir / f"{slug}_fjordext_zones.npy"
    if zp.exists():
        nz = np.load(zp) == 255
    cnd = dict(np.load(outdir / "candidates.npz", allow_pickle=True)) if (outdir / "candidates.npz").exists() else None
    return dict(led=led, slug=slug, geo=geo, z0=z0, cls=cls, land=land, reg=reg, za=za, newwater=nz, cnd=cnd)


# ============================================================================================================================
# F3 FIX (a): marker visibility + per-panel splitting
# ============================================================================================================================
def px_s(diam_px, dpi):
    """matplotlib scatter 's' (marker area in points^2) that renders at >= diam_px pixels at the given dpi."""
    pt = diam_px * 72.0 / dpi
    return pt * pt


def plot_candidates(ax, cands_all, y0, y1, x0, x1, dpi):
    """Draw every candidate inside the panel's native-index box; return (by_region tally, n_eligible, n_selected) for
    the candidates actually inside this panel (for the panel-local caption counts, F3 fix a)."""
    cy = np.array([c["y"] for c in cands_all], np.float64)
    cx = np.array([c["x"] for c in cands_all], np.float64)
    el = np.array([bool(c.get("eligible")) for c in cands_all])
    se = np.array([bool(c.get("selected")) for c in cands_all])
    area = np.array([float(c.get("area_km2", 0.0)) for c in cands_all], np.float64)
    inb = (cy >= y0) & (cy < y1) & (cx >= x0) & (cx < x1)
    cyp, cxp = cy - y0, cx - x0
    ax.scatter(cxp[inb & ~el], cyp[inb & ~el], s=px_s(5, dpi), c="#8a8a8a", marker="x", lw=0.6, alpha=0.85,
               label="scanned, ineligible")
    ax.scatter(cxp[inb & el & ~se], cyp[inb & el & ~se], s=px_s(9, dpi), facecolors="none", edgecolors="#ff8a3d",
               lw=1.4, zorder=4, label="eligible, not selected (ring, \u2265 7 px)")
    sel_mask = inb & se
    amax = float(area[sel_mask].max()) if sel_mask.any() else 1.0
    ssz = px_s(11, dpi) + px_s(11, dpi) * (area[sel_mask] / max(amax, 1.0))
    ax.scatter(cxp[sel_mask], cyp[sel_mask], s=ssz, c="#e8333a", marker="*", edgecolors="white", lw=0.7, zorder=5,
               label="selected (40%, size \u221d drainage area, \u2265 9 px)")
    by_region = {}
    for c, keep in zip(cands_all, inb):
        if not keep or not c.get("eligible"):
            continue
        r_ = str(c.get("region"))
        e = by_region.setdefault(r_, dict(eligible=0, selected=0))
        e["eligible"] += 1
        e["selected"] += int(bool(c.get("selected")))
    return by_region, int((inb & el).sum()), int(sel_mask.sum())


def panel_split(y0, y1, x0, x1, dy, dx, target_km=900.0, max_km=1300.0, max_panels=3, overlap_frac=0.08):
    """If the crop's physical span exceeds max_km, split along the LONGER physical axis into 2-3 overlapping panels
    of roughly target_km each (F3 fix a: "too long for one readable panel")."""
    h_km = (y1 - y0) * dy
    w_km = (x1 - x0) * dx
    span = max(h_km, w_km)
    if span <= max_km:
        return [(y0, y1, x0, x1, None)]
    n = min(max_panels, max(2, int(math.ceil(span / target_km))))
    panels = []
    if h_km >= w_km:
        edges = np.linspace(y0, y1, n + 1)
        step = (y1 - y0) / n
        ov = int(step * overlap_frac)
        for i in range(n):
            a = int(round(edges[i])) - (ov if i > 0 else 0)
            b = int(round(edges[i + 1])) + (ov if i < n - 1 else 0)
            panels.append((max(y0, a), min(y1, b), x0, x1, f"{i + 1} of {n}"))
    else:
        edges = np.linspace(x0, x1, n + 1)
        step = (x1 - x0) / n
        ov = int(step * overlap_frac)
        for i in range(n):
            a = int(round(edges[i])) - (ov if i > 0 else 0)
            b = int(round(edges[i + 1])) + (ov if i < n - 1 else 0)
            panels.append((y0, y1, max(x0, a), min(x1, b), f"{i + 1} of {n}"))
    return panels


# ============================================================================================================================
def overview_panels(D, plates_dir, world, dpi=DPI_DEFAULT, target_km=900.0, max_km=1300.0):
    led, slug, geo, z0, cls, land = D["led"], D["slug"], D["geo"], D["z0"], D["cls"], D["land"]
    reg = D["reg"]
    cands_all = led["candidates"]
    H, W = z0.shape
    s = led["summary"]
    pr = led["params"]["proposed"]
    if reg is not None and (reg > 0).any():
        ys, xs = np.nonzero(reg > 0)
    else:
        ys = np.array([c["y"] for c in cands_all]); xs = np.array([c["x"] for c in cands_all])
    pad = int(0.06 * max(np.ptp(ys), np.ptp(xs)) + 20)
    y0, y1 = max(0, int(ys.min()) - pad), min(H, int(ys.max()) + pad)
    x0, x1 = max(0, int(xs.min()) - pad), min(W, int(xs.max()) + pad)
    dy0, dx0 = geo.step_at((y0 + y1) / 2, (x0 + x1) / 2)
    panels = panel_split(y0, y1, x0, x1, dy0, dx0, target_km, max_km)
    br_sheet = "; ".join(f"R{k}: {v['selected']}/{v['eligible']}" for k, v in sorted(s.get("by_region", {}).items()))
    made = []
    for i, (py0, py1, px0, px1, label) in enumerate(panels):
        sl = (slice(py0, py1), slice(px0, px1))
        dy, dx = geo.step_at((py0 + py1) / 2, (px0 + px1) / 2)
        zc = z0[sl]
        water = np.isin(cls[sl], (0, 1)) & ~land[sl]
        rgb = shade_rgb(land_rgb(zc, cls[sl], land[sl]), zc, dy, dx, water)
        # pick a figure height so the map axes box's own aspect roughly matches the data's physical aspect (height_km
        # / width_km): a fixed landscape figsize wastes most of the box as blank margin on a tall/narrow panel crop.
        # F4 FIX (B1/B3): the map panel is narrower (0.62 vs 0.72) so a 30%-of-figure-width locator (below) has
        # room beside it without overlapping; this also tightens the figure's overall margins.
        map_w, map_h_max = 0.62, 0.90
        data_aspect = ((py1 - py0) * dy) / ((px1 - px0) * dx)
        fig_w = 15.0
        fig_h = float(np.clip(fig_w * (map_w / map_h_max) * data_aspect, 9.0, 26.0))
        fig = plt.figure(figsize=(fig_w, fig_h))
        # F4 FIX (B3, follow-up): when fig_h was clamped to [9, 26], map_h_max would letterbox (set_aspect shrinks
        # the RENDERED image inside an oversized box, leaving blank bands above/below -- bbox_inches='tight' cannot
        # trim this, it is inside the axes). Shrink the box itself to the data's true aspect instead, centred in
        # the original 0.05-0.95 allocation, so the image fills its box exactly.
        map_h = min(map_h_max, map_w * fig_w * data_aspect / fig_h)
        map_bottom = 0.05 + (map_h_max - map_h) / 2.0
        ax = fig.add_axes([0.035, map_bottom, map_w, map_h])
        ax.imshow(rgb, origin="upper", interpolation="nearest")
        ax.set_aspect(dy / dx)
        if reg is not None:
            rb = (reg[sl] > 0).astype(float)
            ax.contour(rb, levels=[0.5], colors="#ffd24d", linewidths=1.1, alpha=0.9)
        by_region, n_elig, n_sel = plot_candidates(ax, cands_all, py0, py1, px0, px1, dpi)
        for rr in led.get("r13_mouths", []):
            fc = rr.get("crossing", {}).get("fjord_cell")
            if fc and py0 <= fc[0] < py1 and px0 <= fc[1] < px1:
                ax.plot(fc[1] - px0, fc[0] - py0, "o", mfc="none", mec="#00e0ff", ms=18, mew=2.4, zorder=6)
                ax.annotate("R13 fjord\n(opened)", (fc[1] - px0, fc[0] - py0), color="#00e0ff", fontsize=9,
                            xytext=(10, 10), textcoords="offset points", weight="bold")
        graticule(ax, geo, py0, px0, py1 - py0, px1 - px0)
        scalebar(ax, dx, water=water)
        ax.set_xlim(0, px1 - px0); ax.set_ylim(py1 - py0, 0)
        ax.set_xticks([]); ax.set_yticks([])
        ttl = f"{slug.upper()} \u2014 fjord-extension candidates on the fjord coast (R117-1)"
        if label:
            ttl += f"  \u2014  panel {label}"
        ax.set_title(ttl, fontsize=13, weight="bold")
        world_locator(fig, [0.665, 0.66, 0.30], world, geo, py0, py1, px0, px1, slug=slug)
        br_panel = "; ".join(f"R{k}: {v['selected']}/{v['eligible']}" for k, v in sorted(by_region.items())) or "(none in panel)"
        panel_note = f"PANEL {label} of the split coast ({px1-px0 if py1-py0<px1-px0 else py1-py0} native cells across)." if label else ""
        cap = (f"WHAT: every computed valley/canyon whose drainage reaches the {slug.upper()} fjord-country shore. "
               f"Markers: selected (red filled star, size \u221d system drainage area, \u2265 9 px), "
               f"eligible-not-selected (orange ring, \u2265 7 px), scanned-but-ineligible (small grey x). "
               f"Yellow outline = fjord regions. {panel_note}\n"
               f"IN THIS PANEL: {n_sel} selected / {n_elig} eligible. By region (sel/elig): {br_panel}.\n"
               f"SHEET TOTAL (AUTHORED selection: 40% by count, size-biased): N eligible = {s['eligible']}, "
               f"K selected = floor(0.4N+0.5) = {s['selected']}, actual fraction "
               f"{(s['selected']/s['eligible']) if s['eligible'] else 0:.3f}, rounding diff {s.get('rounding_difference',0):+.2f}. "
               f"By region (sel/elig): {br_sheet}. Scanned mouths (area\u2265A_min): {s['scanned']}. "
               f"\n[PROPOSED] (decide): min drainage area A_min = {pr['a_min_km2']:g} km\u00b2; min incision = {pr['incision_min_m']:g} m "
               f"over the lower {pr['l_eval_km']:g} km; shore spacing = {pr['shore_sep_km']:g} km; size weight w=(A/median)^{pr['size_beta']:g}. "
               f"\nDECISION: are these the right thresholds and is the selected set the intended 'dozens to low hundreds'? "
               f"(The 40% / -100 m / U-shape / 5 m per 8-15 km are AUTHORED, not shown for decision.)")
        # F4 FIX (B2/B3): caption sits BELOW the locator (not beside, at the same x) so growing the locator to
        # 30% figure width cannot ever cover it; never overlaps the map (which ends at x=0.655).
        fig.text(0.665, 0.63, cap, fontsize=7.6, va="top", ha="left", wrap=True,
                 bbox=dict(boxstyle="round", fc="#f6f6f2", ec="0.6"))
        handles, labels = ax.get_legend_handles_labels()
        handles += [Line2D([0], [0], color="#ffd24d", lw=2), Line2D([0], [0], marker="o", mfc="none", mec="#00e0ff", ms=10, lw=0)]
        labels += ["fjord regions", "R13 fjord opened"]
        ax.legend(handles, labels, loc="upper left", fontsize=8, framealpha=0.9)
        suffix = "" if len(panels) == 1 else f"_p{i + 1}"
        out = Path(plates_dir) / f"{slug}_fjordext_overview{suffix}.png"
        fig.savefig(out, dpi=dpi, bbox_inches="tight", pad_inches=0.15)
        plt.close(fig)
        made.append(out)
    return made


def _crop(D, cyx, km, geo):
    H, W = D["z0"].shape
    cy, cx = cyx
    dy, dx = geo.step_at(cy, cx)
    ry, rx = int(km / 2 / dy), int(km / 2 / dx)
    y0, y1 = max(0, cy - ry), min(H, cy + ry)
    x0, x1 = max(0, cx - rx), min(W, cx + rx)
    return (y0, y1, x0, x1), dy, dx


def _sys_by_id(led, cid):
    for c in led["candidates"]:
        if c["id"] == cid:
            return c
    return None


# ============================================================================================================================
# F3 FIX (c): the grade-reach measurement (the ledger does not serialize D_grade_km per candidate; this MEASURES the
# real graded footprint from the AFTER vs BEFORE heights instead of leaving "Grade reach D = ?").
# ============================================================================================================================
def measure_grade_reach(D, cd, geo, radius_km=80.0):
    """MEASURED grade reach for one carved system: among land cells the grade pass actually lowered (AFTER != BEFORE,
    excluding new water) within radius_km, take only those cells NEAREST to this system's own new water (nearest-
    system attribution, by Euclidean distance in km) rather than to any other carved system's new water in the same
    run -- otherwise a dense cluster of nearby carved systems would over-count each other's grading. Returns the max
    such distance, or 0.0 if nothing was lowered, or None if there is no AFTER/owner data to measure from."""
    z0, za, land, nw, cnd = D["z0"], D["za"], D["land"], D["newwater"], D["cnd"]
    if za is None or nw is None or cnd is None:
        return None
    H, W = z0.shape
    y, x = int(cd["y"]), int(cd["x"])
    oid = int(cnd["owner"][y, x])
    if oid <= 0:
        return None
    dy, dx = geo.step_at(y, x)
    ry, rx = int(radius_km / dy) + 2, int(radius_km / dx) + 2
    y0, y1 = max(0, y - ry), min(H, y + ry + 1)
    x0, x1 = max(0, x - rx), min(W, x + rx + 1)
    sl = (slice(y0, y1), slice(x0, x1))
    owner_sl = cnd["owner"][sl]
    sys_water = owner_sl == oid
    if not sys_water.any():
        return None
    changed = (za[sl] != z0[sl]) & land[sl] & ~nw[sl]
    if not changed.any():
        return 0.0
    d_self = ndimage.distance_transform_edt(~sys_water, sampling=(dy, dx))
    other_water = (owner_sl > 0) & ~sys_water
    if other_water.any():
        d_other = ndimage.distance_transform_edt(~other_water, sampling=(dy, dx))
        mine = changed & (d_self <= d_other)
    else:
        mine = changed
    if not mine.any():
        return 0.0
    return float(d_self[mine].max())


def zoom(D, cid, plates_dir, world, km=220.0, dpi=DPI_DEFAULT, grade_radius_km=80.0):
    led, slug, geo, z0, cls, land = D["led"], D["slug"], D["geo"], D["z0"], D["cls"], D["land"]
    za, nw = D["za"], D["newwater"]
    cd = _sys_by_id(led, cid)
    if cd is None or za is None:
        return None
    (y0, y1, x0, x1), dy, dx = _crop(D, (cd["y"], cd["x"]), km, geo)
    sl = (slice(y0, y1), slice(x0, x1))
    water0 = np.isin(cls[sl], (0, 1)) & ~land[sl]
    rgb0 = shade_rgb(land_rgb(z0[sl], cls[sl], land[sl]), z0[sl], dy, dx, water0)
    nwc = nw[sl] if nw is not None else np.zeros(z0[sl].shape, bool)
    rgb1 = shade_rgb(land_rgb(za[sl], cls[sl], land[sl], newwater=nwc), za[sl], dy, dx, water0 | nwc)
    # F4 FIX (B1/B3): the figure is taller (16x13 vs 16x10) and the right column is a dedicated 30%-of-figure-width
    # strip (cross-section / locator / long-profile, stacked) so the enlarged world locator has room without
    # overlapping anything; the caption moves under BEFORE/AFTER (was already clear of the right column).
    fig = plt.figure(figsize=(16, 13))
    axb = fig.add_axes([0.03, 0.44, 0.30, 0.52])
    axa = fig.add_axes([0.35, 0.44, 0.30, 0.52])
    # F4 FIX (B3, follow-up): the first pass left the cross-section's xlabel and the locator's own title crowded
    # together in too small a gap -- widened here (axx bottom 0.74, locator top ~0.643, axl top 0.40).
    axx = fig.add_axes([0.68, 0.74, 0.30, 0.22])
    axl = fig.add_axes([0.68, 0.06, 0.30, 0.34])
    axp = fig.add_axes([0.03, 0.03, 0.62, 0.37])
    for ax, rgb, ttl, wmask in ((axb, rgb0, "BEFORE", water0), (axa, rgb1, "AFTER (new fjord water, cyan)", water0 | nwc)):
        ax.imshow(rgb, origin="upper", interpolation="nearest")
        ax.set_aspect(dy / dx)
        # F3 FIX (c): fix BOTH the extent AND autoscale-off BEFORE any overlay is drawn, for BOTH panels, so BEFORE
        # and AFTER are guaranteed identical and the thalweg overlay below cannot expand (and so clip) the AFTER view.
        ax.set_xlim(0, x1 - x0)
        ax.set_ylim(y1 - y0, 0)
        ax.set_autoscale_on(False)
        graticule(ax, geo, y0, x0, y1 - y0, x1 - x0, n=5)
        scalebar(ax, dx, water=wmask)
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(ttl, fontsize=11, weight="bold")
    # thalweg overlay on AFTER -- autoscale is already off, so this cannot expand (or shrink) either panel's extent
    for b in cd.get("tree", []):
        st = np.array(b["stations"], float)
        if st.size:
            axa.plot(st[:, 1] - x0, st[:, 0] - y0, "-", color="#ffe14d", lw=0.8, alpha=0.8, clip_on=True)
    # cross-section (authored U at mouth + a mid station)
    tr0 = cd["tree"][0]["stations"]
    sm = tr0[0]
    midst = tr0[len(tr0) // 2] if len(tr0) > 2 else tr0[-1]
    for st, lab, col in ((sm, f"mouth (width {cd['mouth_width_km']:.1f} km, d_max 100 m)", "#1b6fc1"),
                         (midst, f"mid station (s={midst[2]:.0f} km, d_max {abs(midst[3]):.0f} m)", "#c14a1b")):
        wkm = max(st[4], dx)
        dmx = abs(st[3]) if st is not midst else abs(midst[3])
        if st is sm:
            dmx = 100.0
        half = wkm / 2 * 1000.0
        xs = np.linspace(-half - 120, half + 120, 400)
        prof = np.where(np.abs(xs) >= half, 0.0, -dmx * np.clip((half - np.abs(xs)) / 100.0, 0, 1))
        axx.plot(xs / 1000.0, prof, color=col, lw=1.8, label=lab)
        axx.fill_between(xs / 1000.0, prof, 0, color=col, alpha=0.12)
    axx.axhline(0, color="0.4", lw=0.6)
    axx.set_xlabel("distance across the valley (km)", fontsize=8)
    axx.set_ylabel("bed below sea level (m)", fontsize=8)
    axx.set_title("cross-section: the AUTHORED U (10%/10 m \u2192 d_max at 100 m from each shore)", fontsize=9)
    axx.legend(fontsize=7, loc="lower right")
    axx.text(0.02, 0.97, "native grid: flat floor at d_max over the width\n(the 100 m wall < one cell); the U is in the ledger",
             transform=axx.transAxes, fontsize=6.5, va="top", color="0.3")
    axx.grid(alpha=0.25)
    # long profile: bed elevation (= -depth), so sea level (0) and the -100 m mouth reference bracket the data
    cmap = plt.get_cmap("tab10")
    for bi, b in enumerate(cd.get("tree", [])):
        st = np.array(b["stations"], float)
        if not st.size:
            continue
        axl.plot(st[:, 2], -st[:, 3], "-", color=cmap(bi % 10), lw=1.3,
                 label=f"{b['branch']} ({b['termination']})" if bi < 6 else None)
        axl.plot(st[0, 2], -st[0, 3], "o", color=cmap(bi % 10), ms=4)
    axl.axhline(-100, ls="--", color="0.5", lw=0.7)
    axl.axhline(0, color="0.4", lw=0.6)
    axl.set_ylim(-108, 6)
    axl.set_xlabel("thalweg distance from the complex mouth s (km)", fontsize=8)
    axl.set_ylabel("bed elevation (m)", fontsize=8)
    axl.set_title(f"long profile: \u22125 m per {cd['lambda_km']:.1f} km, forks inherit (no reset)", fontsize=9)
    axl.legend(fontsize=6.5, loc="lower right", ncol=1)
    axl.grid(alpha=0.25)
    axp.axis("off")
    tsum = cd.get("termination_summary", {})
    D_grade = measure_grade_reach(D, cd, geo, radius_km=grade_radius_km)
    if D_grade is None:
        gtxt = "not measurable (owner/AFTER data unavailable for this candidate)"
    else:
        gtxt = (f"\u2248 {D_grade:.1f} km (MEASURED: max AFTER-vs-BEFORE lowered-land distance from this system's own "
                f"new water, nearest-system attribution, within {grade_radius_km:g} km)")
    cap = (f"{slug.upper()} fjord extension \u2014 system {cd['id']}  (AUTHORED rule R117-1).\n"
           f"Drainage area {cd['area_km2']:,.0f} km\u00b2 (rank {cd.get('rank','?')} of the eligible); region {cd['region']}; "
           f"mouth at {cd['lat']:.3f}\u00b0, {cd['lon']:.3f}\u00b0; mouth width {cd['mouth_width_km']:.2f} km; "
           f"\u03bb = {cd['lambda_km']:.2f} km per 5 m; branches {cd.get('branches','?')}, stations {cd.get('stations','?')}, "
           f"thalweg {cd.get('length_km',0):,.0f} km; new water {cd.get('water_km2','?')} km\u00b2.\n"
           f"Branch terminations: {tsum}.  Grade reach D {gtxt} (land lowered toward the natural fjord-coast "
           f"profile; only lowering). New shores obey the 1,100 m rule.\n"
           f"DECISION: does the carved fjord read like the Norway/Scandinavia reference at this like-for-like extent "
           f"({km:g} km window)? The thresholds that made it eligible are [PROPOSED] (see the overview).")
    axp.text(0.0, 1.0, cap, fontsize=9.0, va="top", ha="left", wrap=True,
             bbox=dict(boxstyle="round", fc="#f6f6f2", ec="0.6"))
    # F4 FIX (B1): the locator stacks between the cross-section and the long profile, in the dedicated 30%-wide
    # right column (see the axes layout above) -- large enough to see the extent box at world scale.
    world_locator(fig, [0.68, 0.47, 0.30], world, geo, y0, y1, x0, x1, slug=slug)
    out = Path(plates_dir) / f"{slug}_fjordext_zoom_{cid}.png"
    fig.savefig(out, dpi=dpi, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    return out


def r13_plate(D, rr, plates_dir, world, dpi=DPI_DEFAULT, km=180.0):
    led, slug, geo, z0, cls, land = D["led"], D["slug"], D["geo"], D["z0"], D["cls"], D["land"]
    za, nw = D["za"], D["newwater"]
    cr = rr.get("crossing", {})
    fc = cr.get("fjord_cell")
    if fc is None or za is None:
        return None
    (y0, y1, x0, x1), dy, dx = _crop(D, (fc[0], fc[1]), km, geo)
    sl = (slice(y0, y1), slice(x0, x1))
    water0 = np.isin(cls[sl], (0, 1)) & ~land[sl]
    rgb0 = shade_rgb(land_rgb(z0[sl], cls[sl], land[sl]), z0[sl], dy, dx, water0)
    nwc = nw[sl] if nw is not None else np.zeros(z0[sl].shape, bool)
    rgb1 = shade_rgb(land_rgb(za[sl], cls[sl], land[sl], newwater=nwc), za[sl], dy, dx, water0 | nwc)
    # F4 FIX (B1/B3): the figure is taller (15x11 vs 15x9) so the caption row has room beside it for the enlarged
    # (30%-of-figure-width) world locator -- previously the locator sat as a small inset ON TOP of the BEFORE map;
    # now it is a dedicated panel that overlaps nothing.
    fig = plt.figure(figsize=(15, 11))
    axb = fig.add_axes([0.03, 0.40, 0.46, 0.57])
    axa = fig.add_axes([0.51, 0.40, 0.46, 0.57])
    oc = cr.get("ocean_cell")
    for ax, rgb, ttl, wmask in ((axb, rgb0, "BEFORE: the enclosed fjord, sealed", water0),
                                 (axa, rgb1, "AFTER: opened at the crossing", water0 | nwc)):
        ax.imshow(rgb, origin="upper", interpolation="nearest")
        ax.set_aspect(dy / dx)
        ax.set_xlim(0, x1 - x0)
        ax.set_ylim(y1 - y0, 0)
        ax.set_autoscale_on(False)
        if oc:
            ax.plot([fc[1] - x0, oc[1] - x0], [fc[0] - y0, oc[0] - y0], "-", color="#ff3b3b", lw=1.6, clip_on=True)
        graticule(ax, geo, y0, x0, y1 - y0, x1 - x0, n=5)
        scalebar(ax, dx, water=wmask)
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(ttl, fontsize=11, weight="bold")
    axc = fig.add_axes([0.03, 0.03, 0.62, 0.33])
    axc.axis("off")
    sill = rr.get("sill_contract", {})
    wkm = rr.get("width_km", rr.get("natural_width_km"))
    bed_m = rr.get("channel_bed_m")
    bed_txt = f"{bed_m:+.0f} m" if bed_m is not None else "? m"
    cap = (f"{slug.upper()} \u2014 R13 enclosed fjord {rr['id']} (R116-4 + R117-1 + R119-3): opened under the same fjord rule.\n"
           f"Body {rr.get('fjord_body_km2','?'):,} km\u00b2; crossing {cr.get('d_km','?')} km across a "
           f"{cr.get('max_land_m','?')} m sill of land; mouth = the fjord's NATURAL WIDTH at the crossing = "
           f"{wkm:.2f} km (samples {rr.get('width_samples_km','?')}); channel bed {bed_txt} "
           f"(--r13-mouth-depth-m, R119-3 integrator decision; NOT the R117-1 -100 m mouth rule the rest of the "
           f"fjord extensions keep).\n"
           f"SILL CONTRACT for the marine stage: {sill.get('depth_m','?')} m ({sill.get('authority','R117-6')}). "
           f"{sill.get('note','')}\n"
           f"DECISION: confirm opening this enclosed fjord, the natural-width mouth, and the {bed_txt} mouth-floor "
           f"depth (R119-3); the sill depth is the marine stage's (shown for context).")
    axc.text(0.0, 1.0, cap, fontsize=9.2, va="top", ha="left", wrap=True,
             bbox=dict(boxstyle="round", fc="#eef5ff", ec="0.5"))
    # F4 FIX (B1): the locator is now a dedicated panel beside the caption (was a small inset drawn on top of the
    # BEFORE map), 30% of the figure width.
    world_locator(fig, [0.68, 0.08, 0.30], world, geo, y0, y1, x0, x1, slug=slug)
    out = Path(plates_dir) / f"{slug}_fjordext_r13_{rr['id']}.png"
    fig.savefig(out, dpi=dpi, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--slug", required=True)
    ap.add_argument("--out", required=True, help="the producer's --out dir")
    ap.add_argument("--base-heights", required=True)
    ap.add_argument("--partition", required=True)
    ap.add_argument("--fjord-regions", required=True)
    ap.add_argument("--plates-dir", required=True)
    ap.add_argument("--n-zooms", type=int, default=4)
    ap.add_argument("--zoom-ids", default=None)
    ap.add_argument("--zoom-km", type=float, default=220.0)
    ap.add_argument("--overview-only", action="store_true")
    ap.add_argument("--no-r13", action="store_true")
    ap.add_argument("--world-stitch", default=str(WORLD_STITCH_DEFAULT), help="the base stitch's world npz (F3 fix b)")
    ap.add_argument("--dpi", type=float, default=DPI_DEFAULT)
    ap.add_argument("--panel-target-km", type=float, default=900.0)
    ap.add_argument("--panel-max-km", type=float, default=1300.0)
    ap.add_argument("--grade-radius-km", type=float, default=80.0)
    a = ap.parse_args()
    pd = Path(a.plates_dir)
    pd.mkdir(parents=True, exist_ok=True)
    D = load(a.out, a.base_heights, a.partition, a.fjord_regions)
    world = load_world(a.world_stitch)
    made = list(overview_panels(D, pd, world, dpi=a.dpi, target_km=a.panel_target_km, max_km=a.panel_max_km))
    if not a.overview_only:
        if a.zoom_ids:
            ids = a.zoom_ids.split(",")
        else:
            carved = [c for c in D["led"]["candidates"] if c.get("carved") and c.get("selected")]
            carved.sort(key=lambda c: -c["area_km2"])
            ids = [c["id"] for c in carved[:a.n_zooms]]
        for cid in ids:
            p = zoom(D, cid, pd, world, km=a.zoom_km, dpi=a.dpi, grade_radius_km=a.grade_radius_km)
            if p:
                made.append(p)
        if not a.no_r13:
            for rr in D["led"].get("r13_mouths", []):
                if (D["cnd"] is not None) and (D["newwater"] is not None):
                    p = r13_plate(D, rr, pd, world, dpi=a.dpi)
                    if p:
                        made.append(p)
    print("PLATES:")
    for p in made:
        print(" ", p)


if __name__ == "__main__":
    main()
