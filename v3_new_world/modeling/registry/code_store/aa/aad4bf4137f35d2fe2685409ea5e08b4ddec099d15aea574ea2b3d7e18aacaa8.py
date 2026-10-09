"""agent_A scratch (2026-09-26): locate the FOOT BYPASS of a shaped pass -- the lowest crossing between the two sides'
low ground through any land within PASS_FOOT_KM of the complex -- on a surface: its saddle cell (class, distance to the
crest and to the complex), the path, and a zoom plate.

    python locate_bypass.py <driver.py> <slug> <field> <heights.npy> <y0> <x0> <h> <w> <complex id> <out.png>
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
sys.path.insert(0, str(SCR / "_s12_patchers" / "scratch_2026-09-25"))
sys.path.insert(0, str(SCR))
from render_phys import phys, tint_shade  # noqa: E402
import cearoi_native_geom_v1 as G  # noqa: E402

RF = SCR.parents[0] / "intermediates" / "rf1"


def main():
    drv, slug, fld, hp = sys.argv[1:5]
    y0, x0, h, w, cid = (int(v) for v in sys.argv[5:10])
    outp = sys.argv[10]
    spec = importlib.util.spec_from_file_location("d19", drv)
    D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    part = json.loads((RF / fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls = P["cls"][sw]; lid = P["lake_id"][sw]
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float32)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    rows = D.pass_geometry(cls, F["protect"][sw], F["pass_col"][sw], z_rec, F["z_start"][sw].astype(np.float32), nt, y0, x0)
    r = [r_ for r_ in rows if r_["id"] == cid][0]
    z = np.load(hp)
    z = np.asarray(z[sw] if z.shape != cls.shape else z, np.float64)
    bs = r["bs"]; zb = z[bs]
    z1, z2 = r["zones"]
    src_m = z1 & (zb <= np.percentile(zb[z1], 25)); dst_m = z2 & (zb <= np.percentile(zb[z2], 25))
    reg = r["cx"] | z1 | z2 | r["foot"]
    pr, _ = D.pass_route_proof(z, r)
    Lf = pr["bottleneck_foot_m"]
    sub = reg & (zb <= Lf + 0.5)
    G_, idx, ys, xs = D._grid_graph(sub, r["dyk"], r["dxk"], zb, D.PASS_CLIMB_W)
    d_, pred, _ = dijkstra(G_, directed=True, indices=idx[src_m & sub], min_only=True, return_predecessors=True)
    dst = idx[dst_m & sub]
    j = int(dst[np.argmin(d_[dst])]); path = [j]
    while pred[path[-1]] >= 0:
        path.append(int(pred[path[-1]]))
    path = path[::-1]
    py, px = ys[path], xs[path]; pz = zb[py, px]
    k = int(np.argmax(pz))
    dcr = ndimage.distance_transform_edt(~r["crest"], sampling=(r["dyk"], r["dxk"]))
    dcx = ndimage.distance_transform_edt(~r["cx"], sampling=(r["dyk"], r["dxk"]))
    on_cx = r["cx"][py, px]
    res = dict(complex=cid, control=pr["control_m"], bottleneck_foot=Lf, saddle=dict(y=int(py[k] + bs[0].start + y0), x=int(px[k] + bs[1].start + x0), z=round(float(pz[k]), 1),
               cls=int(cls[bs][py[k], px[k]]), km_to_crest=round(float(dcr[py[k], px[k]]), 1), km_to_complex=round(float(dcx[py[k], px[k]]), 1)),
               path_cells=len(path), path_cells_in_complex=int(on_cx.sum()), path_classes={int(a_): int(b_) for a_, b_ in zip(*np.unique(cls[bs][py, px], return_counts=True))})
    print(json.dumps(res))
    wat = np.isin(cls, (0, 1, 2)) | (lid > 0)
    zp, wp, ins = phys(zb, wat[bs], slug, y0 + bs[0].start, x0 + bs[1].start, 1.0)
    im = tint_shade(zp, wp, 1.0); im[~ins] = (230, 230, 230)
    for msk, col in ((r["cx"], (255, 0, 255)), (r["crest"], (255, 230, 0))):
        mp, _, _ = phys(msk.astype(np.float64), wat[bs], slug, y0 + bs[0].start, x0 + bs[1].start, 1.0)
        im[(mp > 0.5) & ~ndimage.binary_erosion(mp > 0.5)] = col
    pm = np.zeros(zb.shape); pm[py, px] = 1
    pp, _, _ = phys(ndimage.binary_dilation(pm > 0).astype(np.float64), wat[bs], slug, y0 + bs[0].start, x0 + bs[1].start, 1.0)
    im[pp > 0.5] = (0, 200, 255)
    sm = np.zeros(zb.shape); sm[max(0, py[k] - 2):py[k] + 3, max(0, px[k] - 2):px[k] + 3] = 1
    sp_, _, _ = phys(sm, wat[bs], slug, y0 + bs[0].start, x0 + bs[1].start, 1.0)
    im[sp_ > 0.5] = (255, 0, 0)
    pim = Image.fromarray(im)
    ImageDraw.Draw(pim).text((4, 4), f"foot bypass of complex {cid}: saddle {res['saddle']['z']} m (control {res['control']}), cyan = bypass path, red = its saddle", fill=(0, 0, 0))
    pim.save(outp)
    print("wrote", outp)


main()
