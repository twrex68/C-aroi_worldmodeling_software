"""agent_A v20 scratch (2026-09-26): a NATIVE-grid diagnostic of one pass complex's frame on a surface -- mountains, the
complex, pockets, the crest, the spur, the two zones, the foot region, the foot-bypass path and its saddle -- drawn x4
over the surface's hillshade, plus a printed census along the bypass path.

    python diag_frame.py <driver.py> <slug> <field> <heights.npy> <y0> <x0> <h> <w> <complex id> <out.png>
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.sparse.csgraph import dijkstra

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCR))
import cearoi_native_geom_v1 as G  # noqa: E402

RF = SCR.parents[0] / "intermediates" / "rf1"


def main():
    drv, slug, fld, hp = sys.argv[1:5]
    y0, x0, h, w, cid = (int(v) for v in sys.argv[5:10])
    outp = sys.argv[10]
    spec = importlib.util.spec_from_file_location("drv", drv)
    D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    part = json.loads((RF / fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
    cls = np.load(RF / part / f"{slug}_partition.npz")["cls"][sw]
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float32)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    rows = D.pass_geometry(cls, F["protect"][sw], F["pass_col"][sw], z_rec, F["z_start"][sw].astype(np.float32), nt, y0, x0)
    r = [r_ for r_ in rows if r_["id"] == cid][0]
    z = np.load(hp); z = np.asarray(z[sw] if z.shape != cls.shape else z, np.float64)
    bs = r["bs"]; zb = z[bs]
    z1, z2 = r["zones"]
    src_m = z1 & (zb <= np.percentile(zb[z1], 25)); dst_m = z2 & (zb <= np.percentile(zb[z2], 25))
    reg = r["cx"] | z1 | z2 | r["foot"]
    pr, _ = D.pass_route_proof(z, r)
    Lf = pr["bottleneck_foot_m"]
    sub = reg & (zb <= Lf + 0.5)
    G_, idx, ys, xs = D._grid_graph(sub, r["dyk"], r["dxk"], zb, D.PASS_CLIMB_W)
    d_, pred, _ = dijkstra(G_, directed=True, indices=idx[src_m & sub], min_only=True, return_predecessors=True)
    dst = idx[dst_m & sub]; j = int(dst[np.argmin(d_[dst])]); path = [j]
    while pred[path[-1]] >= 0:
        path.append(int(pred[path[-1]]))
    path = path[::-1]; py, px = ys[path], xs[path]
    gy, gx = np.gradient(zb, r["dyk"] * 1000.0, r["dxk"] * 1000.0)
    shade = np.clip(0.55 + 0.45 * (-(gx - gy) / np.sqrt(1 + gx ** 2 + gy ** 2)) * 4.0, 0.15, 1.0)
    rgb = np.stack([shade * 200, shade * 200, shade * 200], -1)
    cl = cls[bs]
    rgb[np.isin(cl, (4, 5))] *= np.array([1.0, 0.85, 0.7])
    rgb[z1] = rgb[z1] * 0.6 + np.array([0, 120, 255]) * 0.4
    rgb[z2] = rgb[z2] * 0.6 + np.array([0, 200, 80]) * 0.4
    rgb[r["cx0"]] = rgb[r["cx0"]] * 0.5 + np.array([255, 0, 255]) * 0.5
    rgb[r["cx"] & ~r["cx0"]] = rgb[r["cx"] & ~r["cx0"]] * 0.5 + np.array([255, 150, 255]) * 0.5
    rgb[r["spur"]] = (255, 120, 0)
    rgb[r["crest"]] = (255, 230, 0)
    fb = r["foot"] & ~ndimage.binary_erosion(r["foot"]); rgb[fb] = (0, 0, 0)
    rgb[py, px] = (0, 230, 255)
    k = int(np.argmax(zb[py, px])); rgb[py[k], px[k]] = (255, 0, 0)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((4 * zb.shape[1], 4 * zb.shape[0]), Image.NEAREST)
    ImageDraw.Draw(im).text((4, 4), f"complex {cid}: magenta polygon, pink pocket, yellow crest, orange spur, blue zone1, green zone2, black foot edge, cyan bypass, red saddle {zb[py[k], px[k]]:.0f} m", fill=(0, 0, 0))
    im.save(outp)
    dcr = ndimage.distance_transform_edt(~r["crest"], sampling=(r["dyk"], r["dxk"]))
    print(json.dumps(dict(control=pr["control_m"], foot=Lf, path_len=len(path), saddle=dict(yx=[int(py[k] + bs[0].start + y0), int(px[k] + bs[1].start + x0)],
          z=round(float(zb[py[k], px[k]]), 1), cls=int(cl[py[k], px[k]]), km_to_crest=round(float(dcr[py[k], px[k]]), 1)),
          path=[dict(c=int(cl[a, b]), z=round(float(zb[a, b]), 0), in_cx=bool(r["cx"][a, b]), z1=bool(z1[a, b]), z2=bool(z2[a, b]), d_cr=round(float(dcr[a, b]), 1))
                for a, b in zip(py, px)])))
    print("wrote", outp)


main()
