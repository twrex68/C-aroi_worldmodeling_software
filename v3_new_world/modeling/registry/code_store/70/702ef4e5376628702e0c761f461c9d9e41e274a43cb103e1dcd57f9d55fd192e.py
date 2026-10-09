"""LP realized-channel preview (R25-4 meanders) â€” development render, S7-02 stage.

Draws, over the LP land/lake backdrop: the DRAWN channel ink (red), the realized
meandered courses (dark blue), and the drainage-mark downhill extensions (teal).
Terrain response uses the v12.4 pre-channel base field. This is a preview of the
R25-2 diff-plate content, not a plate; nothing canonical is produced or changed.
Output: a NEW dir `.../rf1/channels_lp_preview_20260919_v1/` (S7-06 guard).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cearoi_channels_v1 as CH

SEED = 20260919
RF = HERE.parents[1] / "modeling/intermediates/rf1"
OUT = RF / "channels_lp_preview_20260919_v6"


def draw_polyline(rgb, pts, color, thick=2, scale=0.25):
    q = (np.asarray(pts, np.float64) * scale).astype(np.int64)
    H, W = rgb.shape[:2]
    for (y0, x0), (y1, x1) in zip(q[:-1], q[1:]):
        n = int(max(abs(y1 - y0), abs(x1 - x0), 1))
        ys = np.linspace(y0, y1, n + 1).astype(np.int64)
        xs = np.linspace(x0, x1, n + 1).astype(np.int64)
        for dy in range(-thick, thick + 1):
            for dx in range(-thick, thick + 1):
                yy = np.clip(ys + dy, 0, H - 1)
                xx = np.clip(xs + dx, 0, W - 1)
                rgb[yy, xx] = color


def main():
    if (OUT / "lp_channels_preview.png").exists():
        raise SystemExit("REFUSED (S7-06 guard): preview exists â€” new dir for a rerun")
    OUT.mkdir(parents=True, exist_ok=True)
    part = np.load(RF / "partition_20260919_v2/lp_partition.npz", allow_pickle=False)
    cls, lake_id, land = part["cls"], part["lake_id"], part["land_final"]
    aux = np.load(RF / "heights_v12_20260919_v4/lp_elev_v12_aux.npz",
                  allow_pickle=False)
    base = aux["base"]
    chan = cls == 3
    marine = (cls == 0) | (cls == 1)
    # extensions stop at STANDING water only â€” a drainage mark's own ink (and any
    # other channel ink) is not a destination
    water_stop = marine | (lake_id > 0)
    valid = land & ~(lake_id > 0) & ~marine

    net = CH.extract_network(chan, lake_id, marine)

    scale = 0.25
    Hs, Ws = int(cls.shape[0] * scale), int(cls.shape[1] * scale)
    rgb = np.full((Hs, Ws, 3), 235, np.uint8)
    sub = (slice(None, int(Hs / scale), 4), slice(None, int(Ws / scale), 4))
    land_s = land[::4, ::4][:Hs, :Ws]
    rgb[~land_s] = (205, 218, 228)
    rgb[(lake_id[::4, ::4][:Hs, :Ws] > 0)] = (150, 180, 215)
    hill = (cls[::4, ::4][:Hs, :Ws] == 4) | (cls[::4, ::4][:Hs, :Ws] == 5)
    rgb[hill] = (200, 190, 175)
    ry, rx = np.nonzero(chan[::4, ::4][:Hs, :Ws])
    rgb[ry, rx] = (220, 90, 70)                      # drawn ink

    rows = []
    for r in net:
        if r["kind"] == "channel":
            corr = max(5.0 * r["width_px"], 70.0)      # R25-4 addendum: raised
            course = CH.meander_course(
                r["path"], SEED, ("lp", "chan", r["comp_id"]), corridor_px=corr,
                width_px=r["width_px"], terrain=base, valid=valid)
            draw_polyline(rgb, course, (25, 60, 160), thick=1, scale=scale)
            seg = np.hypot(*np.diff(course, axis=0).T).sum()
            sin_ = seg / max(1e-9, np.hypot(*(course[-1] - course[0])))
            rows.append(f"channel comp {r['comp_id']} lakes={r['lakes']} "
                        f"sea={r['sea']} sinuosity={sin_:.3f} corridor={corr:.0f}")

    # multi-stroke drawn marks -> chained watercourses, then extended downhill
    frags = [r for r in net if r["kind"] == "fragment"]
    for ch_ in CH.chain_fragments(frags, link_px=80.0):
        p = ch_["path"]
        cid = min(ch_["comp_ids"])
        e0 = base[int(p[0, 0]), int(p[0, 1])]
        e1 = base[int(p[-1, 0]), int(p[-1, 1])]
        head = p[-1] if e1 < e0 else p[0]
        ext = CH.extend_downhill(head, base, water_stop, SEED,
                                 ("lp", "frag", cid))
        full = np.vstack([p if e1 < e0 else p[::-1], ext])
        course = CH.meander_course(
            full, SEED, ("lp", "fragm", cid), corridor_px=45.0,
            width_px=max(2.0, ch_["width_px"]), terrain=base, valid=valid)
        draw_polyline(rgb, course, (20, 140, 140), thick=1, scale=scale)
        ty, tx = int(round(ext[-1, 0])), int(round(ext[-1, 1]))
        rows.append(f"watercourse comps={ch_['comp_ids']} n={ch_['n_px']} "
                    f"ext_steps={len(ext)} reached_water="
                    f"{bool(water_stop[ty, tx])}")

    Image.fromarray(rgb).save(OUT / "lp_channels_preview.png")
    (OUT / "preview_log.txt").write_text("\n".join(rows), encoding="utf-8")
    print("\n".join(rows))
    print("PREVIEW_OK", OUT)


if __name__ == "__main__":
    main()
