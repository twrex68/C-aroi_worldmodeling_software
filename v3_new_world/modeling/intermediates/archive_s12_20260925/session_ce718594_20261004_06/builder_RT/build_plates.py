"""build_plates.py -- the 11 R127 basin-routing verification plates (one per sheet; R117-2
furniture). Hillshade background (reused from builder_ENDO's step2_build_plates.py method:
analytic hillshade on a <=1600px-max-dim downsample, same formula) + each basin's index at its
sink + an arrow (or chain of arrows) along its R127 directive: chain drawn sink->sink->...->
terminal; shore/bay/inlet/sea/fjords/carrand directives drawn as an arrow from the sink toward the
stated direction ending at the bound coast/fjord/carrand point; lake directives ending at the
bound lake point; endorheic basins ringed (solid=balanced, dashed=salt/unspecified); UNADDRESSED
basins shown grey with '?'; Palantine's exempt Riftlands and Polnaria's moot basins shown in a
third neutral tint; the 4 obfuscation resolutions and the (now 3) geometry-resolved ambiguities
highlighted with a gold halo and an attached [PROPOSED] tag. Reads basin_routing_draft.json
(finalize.py's output); writes <slug>_r127_routing_plate.png per sheet into this workspace.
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
from matplotlib import colors as mcolors
from matplotlib.patches import Ellipse, Patch
import numpy as np
from scipy.ndimage import binary_dilation, generate_binary_structure, iterate_structure

import rt_lib as RT

_DILATE_STRUCT = iterate_structure(generate_binary_structure(2, 1), 2)

DISPLAY_NAME = {
    "ela_tarem": "Ela Tarëm", "alturasia": "Alturëasia", "kal_torith": "Kal Torith",
    "kal_ushar": "Kal Ushar", "karas_guran": "Karas Guran", "kethara": "Kethara",
    "maris": "Maris", "polnaria": "Polnaria", "sironia": "Sironia",
    "lp": "Lishan / Palantine", "arisca_ulthwain": "Ulthwain / Arisca",
}
OCEAN_RGB = np.array([168, 198, 224]) / 255.0
UNADDR_RGB = np.array([150, 150, 150]) / 255.0
EXEMPT_RGB = np.array([106, 90, 205]) / 255.0
GOLD = "#b8860b"
ARROW_COLOR = "#1a1a1a"
AMBIG_COLOR_A = "#1a7a3a"   # proposed pick (geometry favoured one direction clearly)
AMBIG_COLOR_B = "#a01a1a"   # alternate reading (geometry did not favour this one)
AMBIG_UNRESOLVED_COLOR = "#b8860b"  # both readings equally plausible by geometry -- no pick


def block_mean(a, s):
    H, W = a.shape
    H2, W2 = (H // s) * s, (W // s) * s
    a = a[:H2, :W2]
    return a.reshape(H2 // s, s, W2 // s, s).mean(axis=(1, 3))


def hillshade(elev, azdeg=315, altdeg=45, z=3.0):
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


def block_mean_u8(cid_full, s_loc=24):
    ds = block_mean(cid_full.astype(np.float32), s_loc)
    rgb = np.zeros(ds.shape + (3,))
    rgb[ds < 0.5] = OCEAN_RGB
    palette = [np.array([0.55, 0.47, 0.33]), np.array([0.35, 0.55, 0.35])]
    for k, col in enumerate(palette, start=1):
        m = (ds >= k - 0.5) & (ds < k + 0.5)
        rgb[m] = col
    return rgb


def land_of_basin(sheet, cid, idx_disp, draft):
    key = [k for k in draft["continents"] if draft["continents"][k]["sheet"] == sheet
           and draft["continents"][k]["continent_id"] == cid][0]
    return draft["continents"][key]["basins"][idx_disp]


def main():
    log = []
    draft = json.load(open(RT.WORKDIR / "basin_routing_draft.json", encoding="utf-8"))
    slugs = sys.argv[1:] or RT.SHEET_ORDER
    for slug in slugs:
        with RT.Timer(f"TOTAL {slug}", log):
            render_sheet(slug, draft, log)
    with open(RT.WORKDIR / "plates_timing.json", "w", encoding="utf-8") as f:
        json.dump(dict(log=log, peak_rss_mb=round(RT.peak_mb(), 1)), f, indent=2)


def render_sheet(slug, draft, log):
    disp = DISPLAY_NAME[slug]
    print(f"=== {slug} ({disp}) ===")
    lands = [(k, v) for k, v in draft["continents"].items() if v["sheet"] == slug]
    is_split = len(lands) > 1

    with RT.Timer(f"{slug} load", log):
        elev = np.load(RT.elev_path(slug)).astype(np.float32)
        cid = np.load(RT.continent_ids_path(slug))
        H, W = elev.shape

    S = max(1, -(-max(H, W) // 1600))
    with RT.Timer(f"{slug} downsample+hillshade", log):
        elev_ds = block_mean(elev, S)
        hs = hillshade(elev_ds)
        land_ds = elev_ds > 0.0
    Hd, Wd = elev_ds.shape
    del elev

    bg = np.empty(elev_ds.shape + (3,), np.float32)
    grey = 0.32 + 0.55 * hs
    bg[..., 0] = grey; bg[..., 1] = grey; bg[..., 2] = grey
    bg[~land_ds] = OCEAN_RGB
    overlay_rgb = bg.copy()

    # continent boundary (split sheets)
    boundary_ds = None
    if is_split:
        with RT.Timer(f"{slug} continent boundary", log):
            landmask = cid > 0
            diffx = (cid[:, 1:] != cid[:, :-1]) & landmask[:, 1:] & landmask[:, :-1]
            diffy = (cid[1:, :] != cid[:-1, :]) & landmask[1:, :] & landmask[:-1, :]
            b_full = np.zeros(cid.shape, bool)
            b_full[:, 1:] |= diffx; b_full[:, :-1] |= diffx
            b_full[1:, :] |= diffy; b_full[:-1, :] |= diffy
            H2, W2 = (H // S) * S, (W // S) * S
            boundary_ds = b_full[:H2, :W2].reshape(H2 // S, S, W2 // S, S).any(axis=(1, 3)).astype(float)

    g = RT.sheet_geom(slug)
    is_polar = slug == "polnaria"

    # ================= figure =================
    fig = plt.figure(figsize=(16, 13), dpi=130)
    ax = fig.add_axes([0.055, 0.09, 0.73, 0.82])
    ax.imshow(overlay_rgb, interpolation="nearest")
    ax.set_xlim(0, Wd); ax.set_ylim(Hd, 0)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(True); sp.set_color("#333333")

    if boundary_ds is not None and boundary_ds.any():
        ax.contour(np.arange(Wd), np.arange(Hd), boundary_ds, levels=[0.5],
                    colors="#7a1020", linewidths=1.6, linestyles="--")

    halo = [pe.withStroke(linewidth=2.0, foreground="white")]
    halo_gold = [pe.withStroke(linewidth=2.6, foreground="#fff2cc")]
    n_chain = n_term = n_endo = n_unaddr = n_ambig = n_exempt_moot = n_obf = 0

    with RT.Timer(f"{slug} basins+arrows ({sum(len(v['basins']) for _, v in lands)} basins)", log):
        for key, land in lands:
            obf_resolved = {v for v in draft["obf_map"].values()}  # plain ids, cross-land safe enough
            for disp_lbl, b in land["basins"].items():
                sy, sx = b.get("sink_y"), b.get("sink_x")
                if sy is None:
                    continue
                py, px = sy / S, sx / S
                status = b["status"]
                is_obf_resolved = disp_lbl in (
                    "C45", "C44", "C24") if slug == "alturasia" else (disp_lbl == "A11" if slug == "arisca_ulthwain" else False)

                if status == "unaddressed":
                    ax.scatter([px], [py], s=26, facecolor=UNADDR_RGB, edgecolor="#222222", lw=0.6, zorder=4)
                    ax.text(px, py - 10 / S * S, disp_lbl, fontsize=5.6, color="#222222", ha="center",
                            va="bottom", path_effects=halo, zorder=5)
                    ax.text(px, py + 11, "?", fontsize=8, color="#cc0000", ha="center", va="top",
                            fontweight="bold", zorder=5)
                    n_unaddr += 1
                    continue
                if status in ("exempt_riftlands", "moot_polar"):
                    ax.scatter([px], [py], s=22, facecolor=EXEMPT_RGB, edgecolor="#222222", lw=0.5,
                               marker="s", zorder=4, alpha=0.85)
                    ax.text(px, py, disp_lbl, fontsize=5.0, color="white", ha="center", va="center",
                            fontweight="bold", zorder=5)
                    n_exempt_moot += 1
                    continue

                label_col = "#101010"
                if is_obf_resolved:
                    ax.add_patch(Ellipse((px, py), width=22, height=22, fill=False, edgecolor=GOLD,
                                          lw=1.6, zorder=4))
                    label_col = GOLD
                    n_obf += 1

                if status == "endorheic":
                    quality = b.get("quality")
                    ls = "--" if quality == "salt" else "-"
                    ax.add_patch(Ellipse((px, py), width=16, height=16, fill=False, edgecolor="#2255aa",
                                          lw=1.4, linestyle=ls, zorder=4))
                    # draw the chain's internal hops as arrows leading INTO this endorheic basin
                    chain = b.get("chain", [disp_lbl])
                    draw_chain_arrows(ax, slug, land, lands, chain, S, color=ARROW_COLOR)
                    n_endo += 1
                    n_chain += 1

                elif status == "chain":
                    chain = b.get("chain", [disp_lbl])
                    draw_chain_arrows(ax, slug, land, lands, chain, S, color=ARROW_COLOR)
                    term = b.get("terminal")
                    draw_terminal_arrow(ax, land, lands, chain[-1], term, S, color=ARROW_COLOR)
                    n_chain += 1
                    n_term += 1

                elif status == "continues_to_ambiguous":
                    chain = b.get("chain", [disp_lbl])
                    draw_chain_arrows(ax, slug, land, lands, chain, S, color=ARROW_COLOR)

                elif status == "ambiguous":
                    branches = b.get("branches", [])
                    resolved = b.get("ambiguity_resolved", False)
                    picks = [br for br in branches if br.get("terminal")]
                    for br in picks:
                        if resolved:
                            col = AMBIG_COLOR_A if br.get("is_proposed_pick") else AMBIG_COLOR_B
                        else:
                            col = AMBIG_UNRESOLVED_COLOR
                        term = br.get("terminal")
                        draw_terminal_arrow(ax, land, lands, disp_lbl, term, S, color=col, dashed=True)
                    n_ambig += 1

                ax.text(px, py, disp_lbl, fontsize=5.4, color=label_col, ha="center", va="center",
                        fontweight="bold", path_effects=(halo_gold if is_obf_resolved else halo), zorder=6)

    log.append({"sheet": slug, "n_chain": n_chain, "n_term": n_term, "n_endo": n_endo,
                "n_unaddressed": n_unaddr, "n_ambiguous": n_ambig, "n_exempt_moot": n_exempt_moot,
                "n_obf_resolved": n_obf})

    # ---- graticule + scale bar (reused from step2_build_plates.py method) -------------------
    draw_furniture(ax, g, is_polar, H, W, S, Hd, Wd, halo)

    # ---- right column: locator / legend / per-continent summary -----------------------------
    lax = fig.add_axes([0.80, 0.68, 0.17, 0.22])
    lax.imshow(block_mean_u8(cid), interpolation="nearest")
    lax.set_xticks([]); lax.set_yticks([])
    lax.set_title("locator (continent-ID raster)", fontsize=6.5)
    for sp in lax.spines.values():
        sp.set_color("#333333")

    handles = [
        plt.Line2D([0], [0], color=ARROW_COLOR, lw=1.3, marker=">", markersize=4, label="directive route (chain/terminal)"),
        plt.Line2D([0], [0], color=AMBIG_COLOR_A, lw=1.3, ls="--", marker=">", markersize=4, label="ambiguous: [PROPOSED] pick"),
        plt.Line2D([0], [0], color=AMBIG_COLOR_B, lw=1.3, ls="--", marker=">", markersize=4, label="ambiguous: alternate reading"),
        plt.Line2D([0], [0], color=AMBIG_UNRESOLVED_COLOR, lw=1.3, ls="--", marker=">", markersize=4, label="ambiguous: inconclusive (both shown)"),
        plt.Line2D([0], [0], marker="o", color="none", markeredgecolor="#2255aa", markersize=8,
                    linestyle="-", label="endorheic, balanced"),
        plt.Line2D([0], [0], marker="o", color="none", markeredgecolor="#2255aa", markersize=8,
                    linestyle="--", label="endorheic, salt/unspecified"),
        plt.Line2D([0], [0], marker="o", color="none", markeredgecolor=GOLD, markersize=8,
                    linestyle="-", label="[PROPOSED] obfuscation resolution"),
        Patch(facecolor=UNADDR_RGB, edgecolor="#222222", label="UNADDRESSED (grey, '?')"),
        Patch(facecolor=EXEMPT_RGB, edgecolor="#222222", label="exempt (Riftlands) / moot (Polnaria)"),
    ]
    if is_split:
        handles.append(plt.Line2D([0], [0], color="#7a1020", lw=1.6, ls="--", label="continent boundary"))
    lgax = fig.add_axes([0.80, 0.37, 0.19, 0.28])
    lgax.axis("off")
    lgax.legend(handles=handles, loc="upper left", fontsize=5.6, frameon=False, bbox_to_anchor=(0.0, 1.0))

    recax = fig.add_axes([0.80, 0.09, 0.19, 0.25])
    recax.axis("off")
    lines = []
    for key, land in lands:
        n = land["basins_total"]
        st_counts = {}
        for b in land["basins"].values():
            st_counts[b["status"]] = st_counts.get(b["status"], 0) + 1
        lines.append(f"{land['name']}: n={n}")
        for st, c in sorted(st_counts.items()):
            lines.append(f"  {st}: {c}")
        lines.append("")
    recax.text(0.0, 1.0, "\n".join(lines), fontsize=5.4, va="top", ha="left", family="monospace",
               transform=recax.transAxes)

    cont_names = " / ".join(v["name"] for _, v in lands)
    fig.text(0.5, 0.965, f"{disp} — R127 basin-routing ledger (verification)", fontsize=14,
              ha="center", fontweight="bold")
    fig.text(0.5, 0.94, f"AUTHOR_RULINGS_2026-10-04_R127.md, §R127-1 directives ({cont_names})",
              fontsize=8.5, ha="center", color="#333333")
    fig.text(0.5, 0.02,
              "R127 as read — are the arrows, the obfuscation readings and the grey unaddressed "
              "basins right?", fontsize=9.5, ha="center", va="bottom",
              bbox=dict(boxstyle="round,pad=0.4", facecolor="#fff6cc", edgecolor="#8a6d00"))

    out_path = RT.WORKDIR / f"{slug}_r127_routing_plate.png"
    fig.savefig(out_path, facecolor="white")
    plt.close(fig)
    print(f"wrote {out_path}  ({Wd}x{Hd} downsample S={S})")
    del elev_ds, hs, bg, overlay_rgb, cid
    gc.collect()


def _sink_of(land, lands, hop_label):
    """Find a hop's (py,px) downsampled position, searching the given land first then its
    sibling land on a split sheet (chain hops never cross lands in this data, but be safe)."""
    b = land["basins"].get(hop_label)
    if b is None:
        for _, other in lands:
            if hop_label in other["basins"]:
                b = other["basins"][hop_label]
                break
    return b


def draw_chain_arrows(ax, slug, land, lands, chain, S, color):
    pts = []
    for hop in chain:
        b = _sink_of(land, lands, hop)
        if b is None or b.get("sink_y") is None:
            continue
        pts.append((b["sink_x"] / S, b["sink_y"] / S))
    for i in range(len(pts) - 1):
        ax.annotate("", xy=pts[i + 1], xytext=pts[i],
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1, shrinkA=6, shrinkB=6,
                                     mutation_scale=9), zorder=3)


def draw_terminal_arrow(ax, land, lands, last_hop_label, term, S, color, dashed=False):
    if not term:
        return
    b = _sink_of(land, lands, last_hop_label)
    if b is None:
        return
    start = (b["sink_x"] / S, b["sink_y"] / S)
    point = term.get("point")
    if point and point.get("native_x") is not None:
        end = (point["native_x"] / S, point["native_y"] / S)
    else:
        return
    style = dict(arrowstyle="-|>", color=color, lw=1.1, shrinkA=6, shrinkB=2, mutation_scale=9)
    if dashed:
        style["linestyle"] = "--"
    ax.annotate("", xy=end, xytext=start, arrowprops=style, zorder=3)


def draw_furniture(ax, g, is_polar, H, W, S, Hd, Wd, halo):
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
            ax.text(cx0, cy0 - r, f"{lat:.0f}°", fontsize=5.5, color="#333333", ha="center",
                    va="bottom", path_effects=halo)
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

    dy_km, dx_km = g.mean_step_km() if not is_polar else (g.pa.radial_km, g.pa.radial_km)
    km_per_ds_px = dx_km * S
    target_km = 10 ** math.floor(math.log10(Wd * km_per_ds_px / 4))
    bar_km = target_km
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


if __name__ == "__main__":
    main()
