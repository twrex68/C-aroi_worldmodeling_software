"""build_plates_r128.py -- re-renders ONLY the 4 plates R128 touched (arisca_ulthwain, kal_ushar,
karas_guran, lp), reading basin_routing_final.json instead of the R127 draft. Reuses every
hillshade/furniture/drawing helper from build_plates.py unchanged; the only new rendering concerns
are: (1) the two basins that were ambiguous in R127 (Kal Ushar C17, Karas Guran C1) are now a
single authored edge each -- they fall straight through the normal 'chain' drawing path as a plain
black arrow, no code change needed; (2) 'OPEN_no_directive' (Karas Guran C17, Ulthwain U8) renders
exactly like 'unaddressed' did (grey dot, red '?'); (3) Lishan L4's new 'split_two_outlets' status
needs its own two-armed drawing. Title gets an "(R128 applied)" suffix. Overwrites the same 4
filenames build_plates.py wrote for R127 -- these ARE the corrected plates now, per the author's
reply; the R127 versions are superseded in place, same as any other reviewed-and-corrected plate.
"""
import gc
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import Ellipse, Patch
import numpy as np

import build_plates as BP
import rt_lib as RT

SPLIT_COLOR = "#7a1aa0"  # distinct purple for the one authored split-outlet basin (Lishan L4)
AFFECTED = ["arisca_ulthwain", "kal_ushar", "karas_guran", "lp"]


def render_sheet(slug, draft, log):
    disp = BP.DISPLAY_NAME[slug]
    print(f"=== {slug} ({disp}) [R128] ===")
    lands = [(k, v) for k, v in draft["continents"].items() if v["sheet"] == slug]
    is_split = len(lands) > 1

    with RT.Timer(f"{slug} load", log):
        elev = np.load(RT.elev_path(slug)).astype(np.float32)
        cid = np.load(RT.continent_ids_path(slug))
        H, W = elev.shape

    S = max(1, -(-max(H, W) // 1600))
    with RT.Timer(f"{slug} downsample+hillshade", log):
        elev_ds = BP.block_mean(elev, S)
        hs = BP.hillshade(elev_ds)
        land_ds = elev_ds > 0.0
    Hd, Wd = elev_ds.shape
    del elev

    bg = np.empty(elev_ds.shape + (3,), np.float32)
    grey = 0.32 + 0.55 * hs
    bg[..., 0] = grey; bg[..., 1] = grey; bg[..., 2] = grey
    bg[~land_ds] = BP.OCEAN_RGB
    overlay_rgb = bg.copy()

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
    is_polar = False  # none of the 4 affected sheets is polnaria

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
    n_chain = n_term = n_endo = n_open = n_split = n_exempt_moot = n_obf = 0

    with RT.Timer(f"{slug} basins+arrows ({sum(len(v['basins']) for _, v in lands)} basins)", log):
        for key, land in lands:
            for disp_lbl, b in land["basins"].items():
                sy, sx = b.get("sink_y"), b.get("sink_x")
                if sy is None:
                    continue
                py, px = sy / S, sx / S
                status = b["status"]
                is_obf_resolved = bool(b.get("authored_r128")) and b.get("plain_index") in (
                    "C45", "C44", "C24") if slug == "alturasia" else (
                    disp_lbl == "A11" if slug == "arisca_ulthwain" else False)

                if status in ("unaddressed", "OPEN_no_directive"):
                    ax.scatter([px], [py], s=26, facecolor=BP.UNADDR_RGB, edgecolor="#222222", lw=0.6, zorder=4)
                    ax.text(px, py - 10, disp_lbl, fontsize=5.6, color="#222222", ha="center",
                            va="bottom", path_effects=halo, zorder=5)
                    ax.text(px, py + 11, "?", fontsize=8, color="#cc0000", ha="center", va="top",
                            fontweight="bold", zorder=5)
                    n_open += 1
                    continue
                if status in ("exempt_riftlands", "moot_polar"):
                    ax.scatter([px], [py], s=22, facecolor=BP.EXEMPT_RGB, edgecolor="#222222", lw=0.5,
                               marker="s", zorder=4, alpha=0.85)
                    ax.text(px, py, disp_lbl, fontsize=5.0, color="white", ha="center", va="center",
                            fontweight="bold", zorder=5)
                    n_exempt_moot += 1
                    continue

                label_col = "#101010"
                if is_obf_resolved:
                    ax.add_patch(Ellipse((px, py), width=22, height=22, fill=False, edgecolor=BP.GOLD,
                                          lw=1.6, zorder=4))
                    label_col = BP.GOLD
                    n_obf += 1

                if status == "endorheic":
                    quality = b.get("quality")
                    ls = "--" if quality == "salt" else "-"
                    ax.add_patch(Ellipse((px, py), width=16, height=16, fill=False, edgecolor="#2255aa",
                                          lw=1.4, linestyle=ls, zorder=4))
                    chain = b.get("chain", [disp_lbl])
                    BP.draw_chain_arrows(ax, slug, land, lands, chain, S, color=BP.ARROW_COLOR)
                    n_endo += 1
                    n_chain += 1

                elif status == "chain":
                    chain = b.get("chain", [disp_lbl])
                    BP.draw_chain_arrows(ax, slug, land, lands, chain, S, color=BP.ARROW_COLOR)
                    term = b.get("terminal")
                    BP.draw_terminal_arrow(ax, land, lands, chain[-1], term, S, color=BP.ARROW_COLOR)
                    n_chain += 1
                    n_term += 1

                elif status == "continues_to_ambiguous":
                    chain = b.get("chain", [disp_lbl])
                    BP.draw_chain_arrows(ax, slug, land, lands, chain, S, color=BP.ARROW_COLOR)

                elif status == "ambiguous":
                    # should not occur among the 4 R128 sheets any more (both known cases were
                    # resolved to a single authored edge) -- draw defensively if it ever does
                    branches = b.get("branches", [])
                    for br in branches:
                        if br.get("terminal"):
                            BP.draw_terminal_arrow(ax, land, lands, disp_lbl, br["terminal"], S,
                                                    color=BP.AMBIG_UNRESOLVED_COLOR, dashed=True)
                    n_chain += 1

                elif status == "split_two_outlets":
                    ax.scatter([px], [py], s=36, facecolor="none", edgecolor=SPLIT_COLOR, lw=1.8,
                               marker="D", zorder=4)
                    for t in b.get("terminals", []):
                        BP.draw_terminal_arrow(ax, land, lands, disp_lbl, t["terminal"], S,
                                                color=SPLIT_COLOR, dashed=False)
                    label_col = SPLIT_COLOR
                    n_split += 1

                ax.text(px, py, disp_lbl, fontsize=5.4, color=label_col, ha="center", va="center",
                        fontweight="bold", path_effects=(halo_gold if is_obf_resolved else halo), zorder=6)

    log.append({"sheet": slug, "n_chain": n_chain, "n_term": n_term, "n_endo": n_endo,
                "n_open": n_open, "n_split": n_split, "n_exempt_moot": n_exempt_moot,
                "n_obf_resolved": n_obf})

    BP.draw_furniture(ax, g, is_polar, H, W, S, Hd, Wd, halo)

    lax = fig.add_axes([0.80, 0.68, 0.17, 0.22])
    lax.imshow(BP.block_mean_u8(cid), interpolation="nearest")
    lax.set_xticks([]); lax.set_yticks([])
    lax.set_title("locator (continent-ID raster)", fontsize=6.5)
    for sp in lax.spines.values():
        sp.set_color("#333333")

    handles = [
        plt.Line2D([0], [0], color=BP.ARROW_COLOR, lw=1.3, marker=">", markersize=4,
                    label="directive route (chain/terminal; authored picks now plain black)"),
        plt.Line2D([0], [0], color=SPLIT_COLOR, lw=1.3, marker=">", markersize=4, ls="-",
                    label="split outlet, both ways (authored R128: Lishan L4)"),
        plt.Line2D([0], [0], marker="o", color="none", markeredgecolor="#2255aa", markersize=8,
                    linestyle="-", label="endorheic, balanced"),
        plt.Line2D([0], [0], marker="o", color="none", markeredgecolor="#2255aa", markersize=8,
                    linestyle="--", label="endorheic, salt/unspecified"),
        plt.Line2D([0], [0], marker="o", color="none", markeredgecolor=BP.GOLD, markersize=8,
                    linestyle="-", label="obfuscation resolution (AUTHORED R128)"),
        Patch(facecolor=BP.UNADDR_RGB, edgecolor="#222222", label="OPEN -- no directive yet (grey, '?')"),
        Patch(facecolor=BP.EXEMPT_RGB, edgecolor="#222222", label="exempt (Riftlands) / moot (Polnaria)"),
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
        counts = {}
        for b in land["basins"].values():
            counts[b["status"]] = counts.get(b["status"], 0) + 1
        lines.append(f"{land['name']}: n={n}")
        for st, c in sorted(counts.items()):
            lines.append(f"  {st}: {c}")
        lines.append("")
    recax.text(0.0, 1.0, "\n".join(lines), fontsize=5.4, va="top", ha="left", family="monospace",
               transform=recax.transAxes)

    cont_names = " / ".join(v["name"] for _, v in lands)
    fig.text(0.5, 0.965, f"{disp} — R127 basin-routing ledger (verification) (R128 applied)",
              fontsize=14, ha="center", fontweight="bold")
    fig.text(0.5, 0.94,
              f"AUTHOR_RULINGS_2026-10-04_R127.md + R128.md corrections ({cont_names})",
              fontsize=8.5, ha="center", color="#333333")
    fig.text(0.5, 0.02,
              "R128 applied — corrections shown in black/purple; OPEN basins (no directive yet) "
              "still grey with '?'.", fontsize=9.5, ha="center", va="bottom",
              bbox=dict(boxstyle="round,pad=0.4", facecolor="#eaffea", edgecolor="#2a6b2a"))

    out_path = RT.WORKDIR / f"{slug}_r127_routing_plate.png"
    fig.savefig(out_path, facecolor="white")
    plt.close(fig)
    print(f"wrote {out_path}  ({Wd}x{Hd} downsample S={S})")
    del elev_ds, hs, bg, overlay_rgb, cid
    gc.collect()


def main():
    log = []
    draft = json.load(open(RT.WORKDIR / "basin_routing_final.json", encoding="utf-8"))
    slugs = sys.argv[1:] or AFFECTED
    for slug in slugs:
        with RT.Timer(f"TOTAL {slug}", log):
            render_sheet(slug, draft, log)
    with open(RT.WORKDIR / "plates_r128_timing.json", "w", encoding="utf-8") as f:
        json.dump(dict(log=log, peak_rss_mb=round(RT.peak_mb(), 1)), f, indent=2)


if __name__ == "__main__":
    main()
