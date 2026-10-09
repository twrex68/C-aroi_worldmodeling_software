import sys
from pathlib import Path
import numpy as np
from scipy import ndimage
sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
import cearoi_native_geom_v1 as G
import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
OUT = Path(__file__).parent

def row_steps(nt, y0, H, xc):
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
    lat = c0 + cy * (np.arange(H) + y0) + cx * xc
    g = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat[:, None])
    sy = np.hypot(np.asarray(g["gyy"], np.float64), np.asarray(g["gxy"], np.float64))[:, 0]
    sx = np.hypot(np.asarray(g["gyx"], np.float64), np.asarray(g["gxx"], np.float64))[:, 0]
    return sy, sx

for slug, fld, frd, part in (("kethara", "uplift_field_20260927_v1_kethara", "fjord_regions_20260927_v1_kethara", "partition_20260924_v17d_kethara"),
                             ("lp", "uplift_field_20260927_v2_lp", "fjord_regions_20260926_v2_lp", "partition_20260924_v17d_lp")):
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    upl = F["upl_type"]
    FR = np.load(RF / frd / f"{slug}_fjord_regions.npz")
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls = P["cls"]; lid = P["lake_id"]
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    H, W = cls.shape
    sy, sx = row_steps(nt, 0, H, W / 2.0)
    ys, xs = np.nonzero(upl == 1)
    y0, y1 = ys.min(), ys.max()
    print(slug, "rows", y0, y1, "sy", sy[y0].round(3), sy[(y0 + y1) // 2].round(3), sy[y1].round(3), "sx", sx[y0].round(3), sx[(y0 + y1) // 2].round(3), sx[y1].round(3))
    water = np.isin(cls, (0, 1, 2)) | (lid > 0)
    _, (wy, wx) = ndimage.distance_transform_edt(~water, return_indices=True)
    Yg = np.arange(H)[:, None]
    dw = np.hypot((Yg - wy) * sy[:, None], (np.arange(W)[None, :] - wx) * sx[:, None]).astype(np.float32)
    del wy, wx
    interior = (upl == 1) & (FR["w"] >= 0.8) & (dw > 30.0) & ~water
    print(" interior px", int(interior.sum()), "type1 px", int((upl == 1).sum()), "dw type1 p50/p90/max", np.percentile(dw[upl == 1], [50, 90, 100]).round(1))
    np.savez_compressed(OUT / f"{slug}_masks.npz", interior=interior, dw=dw, water=water)
    # 400x400 window with most interior cells (coarse search on a 25-px grid), and the coast window: most type1 cells within 30 km of water
    ii = ndimage.uniform_filter(interior.astype(np.float32), 400, mode="constant")
    t1c = ndimage.uniform_filter(((upl == 1) & (dw <= 30.0) & ~water).astype(np.float32), 400, mode="constant")
    t1 = ndimage.uniform_filter((upl == 1).astype(np.float32), 400, mode="constant")
    best = np.unravel_index(np.argmax(ii), ii.shape)
    print(" best interior window centre", best, "interior share", ii[best].round(3), "type1 share", t1[best].round(3))
    sc = np.where(ii > 0.15, t1c, 0)
    bc = np.unravel_index(np.argmax(sc), sc.shape)
    print(" best coast window centre", bc, "coastal-type1 share", t1c[bc].round(3), "interior share", ii[bc].round(3), "type1 share", t1[bc].round(3))
