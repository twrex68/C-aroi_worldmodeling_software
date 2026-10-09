#!/usr/bin/env python3
"""
plates_lake_lobe_decision_v1.py -- the lake lobe pass decision plate (R86-2): per lake, the whole lake at a common
reduced scale, columns = approved (v16) | v17 feathered | each lobe candidate; plus a 1:1 crop (shown 3x) of the
busiest stretch of lake shore so the feathered detail can be seen surviving the lobe pass.

    python plates_lake_lobe_decision_v1.py --slug lp --base <v17 dir> --gens <cand dirs...> --tag <tag>
Read-only; writes Review/overlays and ai output/S12_lake_lobe/DECISION_<slug>_lake_lobe_<tag>.png (refuses to overwrite).
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_render_v1 as RD
import cearoi_sheet_geom_v2 as SG

PROJECT = Path(__file__).resolve().parents[3]
PUB = PROJECT / "Review/overlays and ai output/S12_lake_lobe"
TILE, WIN, ZOOM = 520, 170, 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--base", required=True)
    ap.add_argument("--gens", nargs="+", required=True)
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    slug = a.slug
    out = PUB / f"DECISION_{slug}_lake_lobe_{a.tag}.png"
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    dy, dx = SG.sheet_geom(slug).mean_step_km()
    px = 0.5 * (dy + dx)
    P0 = np.load(SG.partition_path(slug))
    cols = [("approved v16", P0["cls"], P0["lake_id"], np.load(SG.elev_path(slug)), None)]
    Pb = np.load(Path(a.base) / f"{slug}_partition.npz")
    cols.append(("v17 feathered 2x", Pb["cls"], Pb["lake_id"], np.load(Path(a.base) / f"{slug}_elev_feathered.npy"), None))
    for g in a.gens:
        g = Path(g)
        r = json.loads((g / "report.json").read_text(encoding="utf-8"))
        P = np.load(g / f"{slug}_partition.npz")
        cols.append((f"lobe frac {r['frac']}", P["cls"], P["lake_id"], np.load(g / f"{slug}_elev_feathered.npy"), r))
    lake_ids = [int(k) for k in np.unique(cols[1][2]) if k > 0]
    rows = []
    gap = 8
    for k in lake_ids:
        m = cols[1][2] == k
        ys, xs = np.nonzero(m)
        pad = 40
        y0, y1 = max(0, ys.min() - pad), ys.max() + pad
        x0, x1 = max(0, xs.min() - pad), xs.max() + pad
        f = max(1, int(np.ceil(max(y1 - y0, x1 - x0) / TILE)))
        sl = (slice(y0, y1, f), slice(x0, x1, f))
        ims = [RD.render(z[sl], px * f, c[sl], l[sl]) for _, c, l, z, _ in cols]
        h = max(i.shape[0] for i in ims)
        row = np.full((h + 44, len(cols) * (TILE + gap), 3), 250, np.uint8)
        for j, im in enumerate(ims):
            row[44:44 + im.shape[0], j * (TILE + gap):j * (TILE + gap) + im.shape[1]] = im
        pim = Image.fromarray(row); d = ImageDraw.Draw(pim)
        d.text((4, 3), f"lake {k}: whole lake at 1/{f} scale ({f * px:.1f} km/px)", fill=(10, 10, 10))
        for j, (lab, c, l, z, r) in enumerate(cols):
            txt = lab
            if r is not None:
                L = next(q for q in r["lakes"] if q["lake_id"] == k)
                txt += f": A_rms {L['a_rms_km']} km, compact {L['compactness0']}->{L['compactness1']}, isl {L['islands1']}"
            d.text((j * (TILE + gap) + 4, 22), txt[:88], fill=(10, 10, 10))
        rows.append(np.asarray(pim))
        # 1:1 crop of the busiest shore stretch of this lake
        shore = m & ~ndimage.binary_erosion(m)
        Sm = np.pad(shore.astype(np.int64), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        Y, X = np.meshgrid(np.arange(max(0, y0), max(y0 + 1, y1 - WIN), 10), np.arange(max(0, x0), max(x0 + 1, x1 - WIN), 10), indexing="ij")
        Y = np.clip(Y, 0, shore.shape[0] - WIN); X = np.clip(X, 0, shore.shape[1] - WIN)
        s = Sm[Y + WIN, X + WIN] - Sm[Y, X + WIN] - Sm[Y + WIN, X] + Sm[Y, X]
        i = np.unravel_index(s.argmax(), s.shape)
        cy, cx = int(Y[i]), int(X[i])
        cs = (slice(cy, cy + WIN), slice(cx, cx + WIN))
        ims = [np.kron(RD.render(z[cs], px, c[cs], l[cs]), np.ones((ZOOM, ZOOM, 1), np.uint8)) for _, c, l, z, _ in cols]
        T = WIN * ZOOM
        row = np.full((T + 22, len(cols) * (T + gap), 3), 250, np.uint8)
        for j, im in enumerate(ims):
            row[22:, j * (T + gap):j * (T + gap) + T] = im
        pim = Image.fromarray(row); d = ImageDraw.Draw(pim)
        d.text((4, 4), f"lake {k}: 1:1 crop at (y {cy}, x {cx}), {WIN * px:.0f} km across, shown {ZOOM}x", fill=(10, 10, 10))
        rows.append(np.asarray(pim))
    Wd = max(r.shape[1] for r in rows)
    rows = [np.pad(r, ((0, 10), (0, Wd - r.shape[1]), (0, 0)), constant_values=250) for r in rows]
    head = Image.new("RGB", (Wd, 40), (250, 250, 250)); d = ImageDraw.Draw(head)
    d.text((6, 6), f"LAKE LOBE PASS DECISION PLATE, {slug} (R86-2, ADQ-85): lakes only; sea coasts untouched; each lake's area and "
                   f"drawn islands exact; north up.", fill=(10, 10, 10))
    d.text((6, 22), "Columns: " + " | ".join(c[0] for c in cols), fill=(10, 10, 10))
    PUB.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.concatenate([np.asarray(head)] + rows, 0)).save(out)
    print(out)


if __name__ == "__main__":
    main()
