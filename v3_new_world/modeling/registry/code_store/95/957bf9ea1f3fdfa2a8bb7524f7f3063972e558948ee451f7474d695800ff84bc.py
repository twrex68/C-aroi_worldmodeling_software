#!/usr/bin/env python3
"""
c1_fjord_regions_v2.py -- v1 + --extend <regions file> <region id> [--extend-taper-km 150] (R103-1): a bound rough-country
region's province cores join the nearest fjord region as its tail at the R94 ends level (|t| = 1), w = 1 on the cores and
a geodesic smoothstep taper over land beyond them; v1's region cells unchanged. No --extend = v1 bit-for-bit.

c1_fjord_regions_v1.py -- R94: the FJORD REGIONS of a sheet, the ground the fjord upland is raised on ("a higher uplifted
center, sloping away to the east and west (or north and south as the coast indicates)", the author 2026-09-25).

    python c1_fjord_regions_v1.py --slug lp --out <new dir> [--zone <fjord_zone npz>] [--centre geometric|terrain]

Region ground: the fjord-coast district blocks (district loader, purpose terrain, class 8 = D15 fjord coast) on land,
or a confirmed fjord zone (--zone, e.g. Kethara's R90-3 band). Blocks within MERGE_KM of each other form one region;
regions under MIN_KM2 are dropped. Per region:
  axis    the principal axis of the region's land (PCA in km, local cell metric) -- the along-coast direction; its
          bearing is reported (0 = N, 90 = E);
  t       position along the axis, -1 .. +1 between the 1st and 99th percentiles of the projections; the centre t = 0
          is the geometric midpoint (--centre geometric) or the terrain-indication-weighted centre (--centre terrain:
          the 80-km density of drawn stamps, R89-2's rule for Kethara);
  w       the inland taper: smoothstep(distance to non-region LAND / TAPER_KM) -- the upland fades into neighbouring
          non-fjord ground (coasts and sheet edges do not taper).
Outputs <slug>_fjord_regions.npz (region uint8, t float32, w float32), fjord_regions.json, a plate.
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_districts_loader_v1 as DL
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_erosion_v6 as E5
import cearoi_sheet_geom_v2 as SG
import cearoi_noise_v1 as NZ

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
BLOCK = 96
MERGE_KM, MIN_KM2, TAPER_KM = 100.0, 20000.0, 100.0
PARTS = {"lp": "partition_20260924_v17d_lp", "ela_tarem": "partition_20260925_v17e_ela_tarem",
         "polnaria": "partition_20260925_v17e_polnaria", "kal_ushar": "partition_20260925_v17e_kal_ushar",
         "sironia": "partition_20260924_v17b_sironia"}


def smoothstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--zone", default=None)
    ap.add_argument("--centre", choices=("geometric", "terrain"), default="geometric")
    ap.add_argument("--merge-km", type=float, default=MERGE_KM)
    ap.add_argument("--close-km", type=float, default=0.0, help="gap-fill the district marks (closing radius, km)")
    ap.add_argument("--taper-km", type=float, default=TAPER_KM)
    ap.add_argument("--wobble-km", type=float, default=0.0, help="seeded noise on the gap-filled outline (organic edge)")
    ap.add_argument("--axis", choices=("snap", "pca", "ew", "ns"), default="snap")
    ap.add_argument("--extend", nargs=2, default=None, metavar=("REGIONS_FILE", "REGION_ID"), help="v2 (R103-1): a bound region (c1_rough_regions --regions file) joining the nearest fjord region as its ends-level tail")
    ap.add_argument("--extend-taper-km", type=float, default=150.0, help="v2: the extension's taper beyond its cores (km)")
    a = ap.parse_args()
    slug, out = a.slug, Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    part = PARTS.get(slug, f"partition_20260924_v17d_{slug}")
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    H, W = cls.shape
    land = ~np.isin(cls, (0, 1, 2)) & (lake_id == 0)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
    rows = np.arange(H, dtype=np.float64)
    lat_r = c0 + cy * rows + cx * (W / 2.0)                       # row latitude at the sheet's centre column
    g_r = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat_r[:, None])
    gyy_r = np.hypot(np.asarray(g_r["gyy"], np.float64), np.asarray(g_r["gxy"], np.float64))[:, 0]
    gxx_r = np.hypot(np.asarray(g_r["gyx"], np.float64), np.asarray(g_r["gxx"], np.float64))[:, 0]
    dy, dx = nt.mean_step_km()
    if a.zone:
        fz = np.load(a.zone); q_ = int(fz["q"])
        ground = np.kron(fz["zone"].astype(np.uint8), np.ones((q_, q_), np.uint8))[:H, :W].astype(bool)
        ground = np.pad(ground, ((0, H - ground.shape[0]), (0, W - ground.shape[1])))
        src = f"zone {Path(a.zone).parent.name}"
    else:
        dblk = DL.load_districts(slug, purpose="terrain")["district"]
        g_ = np.kron((dblk == 8).astype(np.uint8), np.ones((BLOCK, BLOCK), np.uint8))
        ground = np.pad(g_, ((0, max(0, H - g_.shape[0])), (0, max(0, W - g_.shape[1]))), mode="edge")[:H, :W].astype(bool)
        src = "district D15 fjord coast (class 8)"
    if a.close_km > 0:                                     # gap-fill the patchy 96-px district marks into one organic region
        q_ = 8
        gq = ground[::q_, ::q_]
        rq = max(1, int(round(a.close_km / (q_ * 0.5 * (dy + dx)))))
        yy_, xx_ = np.mgrid[-rq:rq + 1, -rq:rq + 1]
        disk = (yy_ ** 2 + xx_ ** 2) <= rq * rq
        gq = ndimage.binary_closing(np.pad(gq, rq), structure=disk)[rq:-rq, rq:-rq]
        gq = ndimage.binary_fill_holes(gq)
        gq = ndimage.gaussian_filter(gq.astype(np.float32), rq / 3.0) > 0.5
        if a.wobble_km > 0:                                # organic outline: signed distance + seeded noise (no disk scallops)
            pxq = q_ * 0.5 * (dy + dx)
            sd_ = (ndimage.distance_transform_edt(gq) - ndimage.distance_transform_edt(~gq)) * pxq
            nz_ = NZ.value_noise(gq.shape, max(2.0, 160.0 / pxq), slug, "fjord_regions_v1", "wobble", octaves=3)
            nz_ = (nz_ - nz_.mean()) / max(float(nz_.std()), 1e-9)
            gq = (sd_ + a.wobble_km * np.clip(nz_, -2.5, 2.5)) > 0
        ground = np.kron(gq.astype(np.uint8), np.ones((q_, q_), np.uint8))[:H, :W].astype(bool) | ground
        ground = np.pad(ground, ((0, H - ground.shape[0]), (0, W - ground.shape[1])))
    ground &= land
    # merge blocks within MERGE_KM into regions
    near = ndimage.distance_transform_edt(~ground, sampling=(dy, dx)) <= a.merge_km / 2.0
    lab, n = ndimage.label(near, np.ones((3, 3), bool))
    lab = np.where(ground, lab, 0)
    area = np.bincount(lab.ravel(), minlength=n + 1).astype(np.float64) * dy * dx
    keep = [i for i in range(1, n + 1) if area[i] >= MIN_KM2]
    region = np.zeros((H, W), np.uint8); t_f = np.zeros((H, W), np.float32)
    stamps = np.isin(cls, (4, 5, 6)).astype(np.float32)
    regs = []
    axes_ = {}                                                    # v2: each region's axis (for --extend)
    for rid, i in enumerate(keep, 1):
        m = lab == i
        region[m] = rid
        ys, xs = np.nonzero(m)
        Y = ys * gyy_r[ys]; X = xs * gxx_r[ys]                    # km, local metric per row
        mu = np.array([Y.mean(), X.mean()])
        C = np.cov(np.vstack([Y - mu[0], X - mu[1]]))
        evals, evecs = np.linalg.eigh(C)
        e1 = evecs[:, np.argmax(evals)]                            # (dy, dx) unit, the long axis
        if a.axis == "ew" or (a.axis == "snap" and abs(e1[1]) >= abs(e1[0])):
            e1 = np.array([0.0, 1.0])
        elif a.axis == "ns" or a.axis == "snap":
            e1 = np.array([-1.0, 0.0])
        if e1[1] < 0 or (abs(e1[1]) < 1e-9 and e1[0] > 0):
            e1 = -e1                                               # point roughly east (or north)
        proj = (Y - mu[0]) * e1[0] + (X - mu[1]) * e1[1]
        lo, hi = np.percentile(proj, [1, 99])
        if a.centre == "terrain":
            dens = ndimage.gaussian_filter(stamps, 80.0 / (0.5 * (dy + dx)))[ys, xs] + 1e-6
            cen = float(np.average(proj, weights=dens))
        else:
            cen = 0.5 * (lo + hi)
        half = max(hi - cen, cen - lo, 1.0)
        axes_[rid] = (mu, e1, cen, half)
        t_f[ys, xs] = np.clip((proj - cen) / half, -1, 1).astype(np.float32)
        bearing = float((np.degrees(np.arctan2(e1[1], -e1[0])) + 360.0) % 360.0)
        regs.append(dict(region=rid, px=int(m.sum()), area_km2=round(float(m.sum() * dy * dx)), axis_bearing_deg=round(bearing, 1),
                         length_km=round(float(hi - lo)), centre_mode=a.centre, centre_offset_km=round(float(cen - 0.5 * (lo + hi)), 1),
                         bbox=[int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())]))
    # inland taper: distance to non-region LAND (water and the sheet edge do not taper)
    nonreg_land = land & (region == 0)
    dl_ = ndimage.distance_transform_edt(~nonreg_land, sampling=(dy, dx))
    w = np.where(region > 0, smoothstep(dl_ / a.taper_km), 0.0).astype(np.float32)
    # ---- v2 (R103-1): a bound rough-country region as the ENDS-LEVEL TAIL of the nearest fjord region ----------------
    ext_rep = None; ext_mask = None
    if a.extend:
        import c1_rough_provinces_v1 as RPX
        import c1_rough_regions_v2 as RRX
        ext_file, ext_id = a.extend
        RBX = RRX.load_bindings(ext_file, slug)
        regx = next((r_ for r_ in RBX["regions"] if r_["id"] == ext_id), None)
        if regx is None:
            raise SystemExit(f"REFUSED: region {ext_id} is not bound on {slug} in {ext_file}")
        PVX = RPX.recompute(slug)
        if PVX["partition"] != part:
            raise SystemExit(f"REFUSED: the locator partition {PVX['partition']} is not {part}")
        if PVX["max_rel_err"] > 0.005 or not PVX["same_method"]:
            raise SystemExit(f"REFUSED: the recomputed provinces do not match the ledger (max rel err {PVX['max_rel_err']})")
        labx = [int(PVX["patches"][p_]["label"]) for p_ in regx["provinces"]]
        core_x = PVX["core"] & np.isin(PVX["lab"], labx) & land
        if not core_x.any():
            raise SystemExit(f"REFUSED: {ext_id} has no core on land")
        if not (region > 0).any():
            raise SystemExit("REFUSED: no fjord region to extend")
        del PVX
        ysx, xsx = np.nonzero(core_x)
        # the fjord region the tail joins: the region cell nearest to the core's centroid (km, the mean cell metric)
        cyx, cxx = float(ysx.mean()), float(xsx.mean())
        yr_, xr_ = np.nonzero(region > 0)
        j_ = int(np.argmin(((yr_ - cyx) * dy) ** 2 + ((xr_ - cxx) * dx) ** 2))
        rid_x = int(region[yr_[j_], xr_[j_]]); dist_x = float(np.hypot((yr_[j_] - cyx) * dy, (xr_[j_] - cxx) * dx))
        del yr_, xr_
        # t: the sign of the nearer end, from the core cells' mean along-axis coordinate on that region's own axis
        mu_x, e1_x, cen_x, half_x = axes_[rid_x]
        Yx = ysx * gyy_r[ysx]; Xx = xsx * gxx_r[ysx]
        tx_raw = ((Yx - mu_x[0]) * e1_x[0] + (Xx - mu_x[1]) * e1_x[1] - cen_x) / half_x
        sgn_x = 1.0 if float(tx_raw.mean()) >= 0.0 else -1.0
        # w: 1 on the core, a smoothstep over the geodesic distance over land beyond it
        my_, mx_ = int(np.ceil(a.extend_taper_km / dy)) + 3, int(np.ceil(a.extend_taper_km / dx)) + 3
        ya_, yb_ = max(0, int(ysx.min()) - my_), min(H, int(ysx.max()) + 1 + my_)
        xa_, xb_ = max(0, int(xsx.min()) - mx_), min(W, int(xsx.max()) + 1 + mx_)
        sbx = (slice(ya_, yb_), slice(xa_, xb_))
        dgx, itx = RRX.geodesic_km(core_x[sbx], land[sbx], dy, dx, a.extend_taper_km)
        wx_ = np.where(np.isfinite(dgx), 1.0 - smoothstep(dgx / a.extend_taper_km), 0.0)
        before_ = region[sbx].copy()
        E_ = (wx_ > 0.0) & land[sbx] & (before_ == 0)
        contact = E_ & ndimage.binary_dilation(before_ > 0, np.ones((3, 3), bool))
        sub_r = region[sbx]; sub_t = t_f[sbx]; sub_w = w[sbx]
        sub_r[E_] = rid_x; sub_t[E_] = np.float32(sgn_x); sub_w[E_] = wx_[E_].astype(np.float32)
        ext_mask = np.zeros((H, W), bool); ext_mask[sbx] = E_
        ext_rep = dict(regions_file=str(ext_file), region=ext_id, provinces=regx["provinces"], labels=labx, joins_fjord_region=rid_x,
                       nearest_region_cell_km=round(dist_x, 1), core_px=int(core_x.sum()), core_km2=round(float(core_x.sum() * dy * dx)),
                       footprint_px=int(E_.sum()), footprint_km2=round(float(E_.sum() * dy * dx)), w1_px=int((E_ & (wx_ >= 0.999)).sum()),
                       taper_km=a.extend_taper_km, geodesic_iterations=int(itx), bbox_yyxx=[ya_, yb_, xa_, xb_],
                       t_core_raw=dict(mean=round(float(tx_raw.mean()), 3), min=round(float(tx_raw.min()), 3), max=round(float(tx_raw.max()), 3)),
                       t_set=sgn_x, contact_px_with_existing_region=int(contact.sum()),
                       note="t = the sign of the nearer end (|t| = 1: the R94 ends level); v1's region cells untouched")
        print("v2 extension:", ext_rep, flush=True)
        if contact.any():
            print(f"WARNING v2: the extension touches fjord region {rid_x} on {int(contact.sum())} px (t and w are not blended into v1's cells)", flush=True)
        del core_x, dgx, wx_, before_, E_, contact
    out.mkdir(parents=True)
    if ext_mask is None:
        np.savez_compressed(out / f"{slug}_fjord_regions.npz", region=region, t=t_f, w=w)
    else:                                                         # v2: the footprint mask only with --extend
        np.savez_compressed(out / f"{slug}_fjord_regions.npz", region=region, t=t_f, w=w, extension=ext_mask)
    rep = dict(producer=Path(__file__).name, slug=slug, date=str(date.today()), authority="R94 (fjord coasts: raised centre, sloping along the coast)",
               source=src, partition=part, params=dict(merge_km=a.merge_km, close_km=a.close_km, wobble_km=a.wobble_km, min_km2=MIN_KM2, taper_km=a.taper_km, centre=a.centre, axis=a.axis),
               regions=regs, region_px=int((region > 0).sum()))
    if ext_rep is not None:
        rep["extension_v2"] = ext_rep; rep["producer_v2"] = "c1_fjord_regions_v2.py (R103-1)"
    (out / "fjord_regions.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    f = max(1, int(np.ceil(max(H, W) / 1100)))
    rgb = np.full((H // f + 1, W // f + 1, 3), 235, np.uint8)[: (H + f - 1) // f, : (W + f - 1) // f]
    cl = cls[::f, ::f]; rg = region[::f, ::f]; tt = t_f[::f, ::f]; ww = w[::f, ::f]
    rgb[np.isin(cl, (0, 1))] = (170, 195, 220); rgb[cl == 2] = (140, 180, 215)
    lm = ~np.isin(cl, (0, 1, 2))
    rgb[lm] = (205, 205, 190)
    rgb[np.isin(cl, (4, 5, 6)) & lm] = (150, 130, 110)
    sel = rg > 0
    tc = 1.0 - np.abs(tt[sel])                                    # centre bright
    rgb[sel] = np.stack([60 + 195 * tc * ww[sel], 90 + 60 * ww[sel], 200 - 120 * tc], -1).astype(np.uint8)
    im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    d.text((6, 6), f"R94 fjord regions {slug}: colour = uplift centre (bright) -> ends (dark) x inland taper; brown = drawn stamps", fill=(10, 10, 10))
    for r in regs:
        y0, y1, x0, x1 = r["bbox"]
        d.rectangle([x0 // f, y0 // f, x1 // f, y1 // f], outline=(200, 0, 0))
        d.text((x0 // f + 3, y0 // f + 3), f"R{r['region']} axis {r['axis_bearing_deg']} deg, {r['length_km']} km", fill=(200, 0, 0))
    if ext_rep is not None:                                        # v2: the extension outlined
        ya_, yb_, xa_, xb_ = ext_rep["bbox_yyxx"]
        d.rectangle([xa_ // f, ya_ // f, xb_ // f, yb_ // f], outline=(220, 0, 220))
        d.text((xa_ // f + 3, yb_ // f - 14), f"ext {ext_rep['region']} -> R{ext_rep['joins_fjord_region']}, t = {ext_rep['t_set']:+.0f}", fill=(220, 0, 220))
    im.save(out / f"{slug}_fjord_regions_plate.png")
    print(json.dumps(regs))


if __name__ == "__main__":
    main()
