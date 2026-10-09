#!/usr/bin/env python3
r"""cearoi_diag_render_v2.py -- Worker B's copy of A1's shared diagnostic renderer, with the ONE known layout flaw
fixed: A1's world_locator() placed the inset at the caller's rect bottom and grew it upward by a computed height, so
with a tall figure the inset extended above y=1.0 and overlapped the plate's suptitle. v2 re-exports everything from
cearoi_diag_render_v1 unchanged and redefines ONLY world_locator(), adding a `top_limit` (default 0.93) below which
the inset's top edge is clamped (shifting its bottom down) so it can never collide with the title. Nothing else in
the renderer changes; the palette, footprint/km-px machinery, scalebar, graticule and proofs are A1's."""
from __future__ import annotations
import sys
from pathlib import Path
_A1 = Path(__file__).resolve().parent.parent / "worker_A1"
if str(_A1) not in sys.path:
    sys.path.insert(0, str(_A1))
import numpy as np
from matplotlib.patches import Rectangle
from cearoi_diag_render_v1 import *            # noqa: F401,F403  (palette, grids, samplers, scalebar, graticule, proofs)
import cearoi_diag_render_v1 as _v1


def world_locator(fig, rect, world, geo, y0, y1, x0, x1, slug=None, top_limit=0.93):
    """A1's world_locator with a title-clearance clamp. `rect` = (left, bottom, width); the inset height is computed
    from the world aspect exactly as A1 does, then if (bottom + height) would exceed `top_limit` the inset is moved
    DOWN so its top sits at top_limit -- leaving the band above it free for the suptitle (the fixed flaw)."""
    left, bottom, width = rect[0], rect[1], rect[2]
    land, wlat, wlon = world
    fig_w, fig_h = fig.get_size_inches()
    height = width * (fig_w / fig_h) * (land.shape[0] / land.shape[1])
    if bottom + height > top_limit:
        bottom = max(0.0, top_limit - height)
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
    min_h = 0.05 * land.shape[0]; min_w = 0.05 * land.shape[1]
    if r1 - r0 < min_h:
        rc = (r0 + r1) / 2.0; r0, r1 = rc - min_h / 2.0, rc + min_h / 2.0
    if c1 - c0 < min_w:
        cc_ = (c0 + c1) / 2.0; c0, c1 = cc_ - min_w / 2.0, cc_ + min_w / 2.0
    axl.add_patch(Rectangle((c0, r0), c1 - c0, r1 - r0, facecolor="red", alpha=0.40, edgecolor="red", lw=2.5, zorder=5))
    if slug:
        lx = min(c1 + 0.02 * land.shape[1], land.shape[1] - 1.0); ha = "left"
        if lx + 0.22 * land.shape[1] > land.shape[1] - 0.5:
            lx = max(c0 - 0.02 * land.shape[1], 0.5); ha = "right"
        axl.text(lx, (r0 + r1) / 2.0, slug.upper(), color="red", fontsize=7.5, weight="bold", va="center", ha=ha,
                 zorder=6, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.65))
    axl.set_xlim(-0.5, land.shape[1] - 0.5); axl.set_ylim(-0.5, land.shape[0] - 0.5)
    axl.set_xticks([]); axl.set_yticks([])
    axl.set_title("locator (world)", fontsize=6.6)
    for sp in axl.spines.values():
        sp.set_edgecolor("0.5")
    return axl
