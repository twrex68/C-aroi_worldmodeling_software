#!/usr/bin/env python3
"""
plates_shore_feather_decision_v2.py -- v1 with --tag in the output name (v1 wrote a fixed name: a second
candidate set would have overwritten the first plate).

plates_shore_feather_decision_v1.py -- the Stage G amplitude decision plate (R85-3): the approved shoreline and
every candidate generation side by side on the SAME crops, same render, same scale.

    python plates_shore_feather_decision_v1.py --slug lp --gens <gen dir> [<gen dir> ...]

Rows: the producer's sites (Carrand busiest shore, north fjordland coast, busiest coast, Minith throat, lake 2),
plus a Carrand island cluster crop, each 240 px native shown at 3x (1:1 pixels visible), plus a whole-Carrand
row at 1/3 scale (the lobe scale the author named). Columns: approved | each candidate (mult, compactness).
Read-only on the generations; writes PNGs to Review/overlays and ai output/S12_shore_feather/.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_render_v1 as RD
import cearoi_sheet_geom_v2 as SG
import cearoi_shore_feather_v1 as SF

PROJECT = Path(__file__).resolve().parents[3]
PUB = PROJECT / "Review/overlays and ai output/S12_shore_feather"
WIN, ZOOM = 240, 3


def island_site(lake_id):
    lk = lake_id == 1
    ys, xs = np.nonzero(lk)
    sl = (slice(ys.min() - 2, ys.max() + 3), slice(xs.min() - 2, xs.max() + 3))
    isl = ndimage.binary_fill_holes(lk[sl]) & ~lk[sl]
    S = np.pad(isl.astype(np.int64), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    h, w = isl.shape
    Y, X = np.meshgrid(np.arange(0, h - WIN, 20), np.arange(0, w - WIN, 20), indexing="ij")
    s = S[Y + WIN, X + WIN] - S[Y, X + WIN] - S[Y + WIN, X] + S[Y, X]
    i = np.unravel_index(s.argmax(), s.shape)
    return int(Y[i] + sl[0].start), int(X[i] + sl[1].start)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--gens", nargs="+", required=True)
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    slug = a.slug
    P0 = np.load(SG.partition_path(slug))
    cls0, lid0 = P0["cls"], P0["lake_id"]
    z0 = np.load(SG.elev_path(slug))
    dy, dx = SG.sheet_geom(slug).mean_step_km()
    px = 0.5 * (dy + dx)
    cands = []
    for g in a.gens:
        g = Path(g)
        r = json.loads((g / "report.json").read_text(encoding="utf-8"))
        P = np.load(g / f"{slug}_partition.npz")
        cands.append(dict(name=g.name, rep=r, cls=P["cls"], lid=P["lake_id"], z=np.load(g / f"{slug}_elev_feathered.npy")))
    rep0 = cands[0]["rep"]
    sites = [(n, y + (360 - WIN) // 2, x + (360 - WIN) // 2) for n, y, x in rep0["sites"]]
    if (lid0 == 1).any():
        iy, ix = island_site(lid0)
        sites.insert(1, ("carrand_island_cluster", iy, ix))
    cols = [("approved (v16 / v14)", cls0, lid0, z0, None)] + \
           [(f"{c['rep']['amplitude']['mult']}x  (A_rms {c['rep']['amplitude']['a_rms_km']:.1f} km = "
             f"{c['rep']['amplitude']['a_rms_px']:.1f} px)" + ("  BEYOND PLAN" if c['rep']['amplitude']['mult'] > 2 else ""),
             c["cls"], c["lid"], c["z"], c) for c in cands]
    tile = WIN * ZOOM
    gap = 8
    PUB.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, y0, x0 in sites:
        sl = (slice(y0, y0 + WIN), slice(x0, x0 + WIN))
        ims = []
        for lab, c_, l_, z_, _ in cols:
            im = RD.render(z_[sl], px, c_[sl], l_[sl])
            ims.append(np.kron(im, np.ones((ZOOM, ZOOM, 1), np.uint8)))
        row = np.full((tile + 24, len(cols) * (tile + gap), 3), 250, np.uint8)
        for k, im in enumerate(ims):
            row[24:, k * (tile + gap):k * (tile + gap) + tile] = im
        pim = Image.fromarray(row); d = ImageDraw.Draw(pim)
        d.text((6, 5), f"{name}: y {y0}, x {x0}; {WIN} px = {WIN * px:.0f} km across, shown {ZOOM}x (each native pixel visible)",
               fill=(20, 20, 20))
        rows.append(np.asarray(pim))
    # whole Carrand at 1/3
    if (lid0 == 1).any():
        ys, xs = np.nonzero(lid0 == 1)
        sl = (slice(ys.min() - 20, ys.max() + 21), slice(xs.min() - 20, xs.max() + 21))
        ims = []
        for lab, c_, l_, z_, c in cols:
            im = RD.render(z_[sl][::3, ::3], px * 3, c_[sl][::3, ::3], l_[sl][::3, ::3])
            ims.append(im)
        h_, w_ = ims[0].shape[:2]
        sc = tile / w_
        ims = [np.asarray(Image.fromarray(i).resize((tile, int(h_ * sc)), Image.NEAREST)) for i in ims]
        row = np.full((ims[0].shape[0] + 40, len(cols) * (tile + gap), 3), 250, np.uint8)
        pim = Image.fromarray(row); d = ImageDraw.Draw(pim)
        for k, (im, col) in enumerate(zip(ims, cols)):
            row[40:, k * (tile + gap):k * (tile + gap) + tile] = im
        pim = Image.fromarray(row); d = ImageDraw.Draw(pim)
        d.text((6, 5), "whole Carrand system at 1/3 scale (the lobe scale): compactness (lower = less lobe-like; Earth great lakes 0.1-0.5 "
                       "by the plan's measure)", fill=(20, 20, 20))
        for k, col in enumerate(cols):
            if col[4] is None:
                l1 = next(l for l in cands[0]["rep"]["lakes"] if l["lake_id"] == 1)
                txt = f"compactness {l1['compactness0']}, islands {l1['islands0']}"
            else:
                l1 = next(l for l in col[4]["rep"]["lakes"] if l["lake_id"] == 1)
                txt = f"compactness {l1['compactness1']}, islands {l1['islands1']}"
            d.text((k * (tile + gap) + 6, 22), txt, fill=(20, 20, 20))
        rows.append(np.asarray(pim))
    W = rows[0].shape[1]
    head = Image.new("RGB", (W, 64 + 16 * len(cols)), (250, 250, 250)); d = ImageDraw.Draw(head)
    d.text((6, 6), f"STAGE G DECISION PLATE, {slug}: shoreline feathering amplitude (R84-3 'no massive changes, organic shape, remove "
                   f"the lobeness'; R84-4 drawn lake islands kept, none invented). North up; tint x hillshade.", fill=(10, 10, 10))
    d.text((6, 24), "Columns left to right:", fill=(10, 10, 10))
    for k, col in enumerate(cols):
        extra = ""
        if col[4] is not None:
            s = col[4]["rep"]["summary"]; g = col[4]["rep"]["gates"]
            extra = (f" | changed {s['changed_px']:,} px, sea perimeter {s['sea_perimeter_px0']:,} -> {s['sea_perimeter_px1']:,}, "
                     f"gates {'ALL GREEN' if all(g.values()) else 'RED'}")
        d.text((18, 42 + 16 * k), f"{k + 1}. {col[0]}{extra}", fill=(10, 10, 10))
    plate = np.concatenate([np.asarray(head)] + rows, 0)
    out = PUB / f"DECISION_{slug}_shore_feather_amplitude_{a.tag}.png"
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    Image.fromarray(plate).save(out)
    print(out, plate.shape)


if __name__ == "__main__":
    main()
