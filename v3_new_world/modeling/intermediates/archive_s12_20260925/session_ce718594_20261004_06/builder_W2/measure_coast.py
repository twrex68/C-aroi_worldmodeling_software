"""S13 W2 STEP 1 (plan r2 Sec4.3) -- measure, don't assume.
Generalized ET coastline length at 25 km / 100 km smoothing [PROPOSED smoothing scale choice: the brief's own
wording]; embayment heads as candidate mouths; land depth from coast to inland taper; the SAME method applied to
the Norway reference window for its trunk-mouth spacing distribution.

METHOD, v2 (revised after a dry run showed the first chord/arc indentation-score draft never clears any
sane threshold on Norway's own coast -- a fjord's look-ahead window of 20-40 km is far short of a 100-250 km real
fjord, so chord/arc over that short a span never shows the doubling-back; discarded, not reported further):

  * "generalized coastline at smoothing sigma S" = the 0.5-level contour (contourpy; a binary-mask field, no
    resample/upsample of the native grid) of a Gaussian-blurred land-fraction field, sigma S in physical km
    converted to pixels via the window's own mean native step.
  * "embayment" (a candidate fjord/bay) = a connected component of (coarse_land_at_S & ~fine_land), i.e. water
    that the SMOOTHING closes over because it is narrower than ~S but that is still real open water at native
    resolution -- the standard "what a bay-filling generalization erases" test. Kept only if its area clears a
    [PROPOSED] 20 km^2 floor (drops single-pixel smoothing noise).
  * "embayment head" = within each embayment component, the water cell with the greatest Euclidean distance (in
    physical km, window-mean metric) to the nearest OPEN-SEA cell (fine water NOT inside any embayment component)
    -- i.e. the point furthest up the inlet. Euclidean, not geodesic: adequate for ranking/clustering a roughly
    straight inlet, not claimed exact for a hooked one. "depth_km" = that distance; "mouth_width_km" = the
    embayment's own area / its length-along-its-own-medial-axis, reported coarsely as area_km2 / depth_km.
  * Norway spacing = consecutive candidate-mouth arc-length separations along ITS OWN generalized coastline, same
    method, Earth spherical approx (R=6371.0088 km, EARTH_KM_PER_DEG) -- NOT the Cëaroi planet radius (R53-3's
    10512.07 km is for Cëaroi sheets only).
Writes measure_report.json + 2 diagnostic plates (no R117-2 furniture -- that is W2 STEP 3's author-plate job).
"""
import json
import time

import numpy as np
import contourpy
from scipy import ndimage
from PIL import Image, ImageDraw

import ws_common as C

HERE = C.WS
SMOOTH_KM = [25.0, 100.0]           # [PROPOSED], per the brief's own wording
MIN_EMBAYMENT_KM2 = 20.0            # [PROPOSED] drop smoothing-noise specks
MIN_HEAD_DEPTH_KM = 8.0             # [PROPOSED] a "candidate mouth" must open an inlet at least this deep


def smoothed_field(mask, sigma_px):
    return ndimage.gaussian_filter(mask.astype(np.float32), sigma=sigma_px, mode="nearest")


def contour_of(field, level=0.5):
    cg = contourpy.contour_generator(z=field, x=np.arange(field.shape[1]), y=np.arange(field.shape[0]))
    return cg.lines(level)


def pick_main_ring(lines, dy_mean, dx_mean, z_for_lat=None, lat_arr=None):
    """Longest line BY PHYSICAL LENGTH (not vertex count -- a jagged short island can out-vertex the mainland)."""
    best, best_len = None, -1.0
    for l in lines:
        xs, ys = l[:, 0], l[:, 1]
        if lat_arr is not None:
            row_mid = 0.5 * (ys[:-1] + ys[1:])
            lat_mid = np.interp(row_mid, np.arange(z_for_lat), lat_arr)
            ew_mid = C.EARTH_KM_PER_DEG * np.cos(np.radians(lat_mid))
            seglen = np.hypot(np.diff(ys) * dy_mean, np.diff(xs) * ew_mid * (dx_mean / C.EARTH_KM_PER_DEG))
        else:
            seglen = np.hypot(np.diff(ys) * dy_mean, np.diff(xs) * dx_mean)
        tot = float(seglen.sum())
        if tot > best_len:
            best_len, best = tot, l
    return best, best_len


def embayment_heads(fine_land, coarse_land, dy_mean, dx_mean, area_km2_per_px):
    """Returns list of dict(y,x,depth_km,area_km2) for each qualifying embayment, plus the embayment label array
    (for plotting) and the open-sea mask used."""
    fine_water = ~fine_land
    embay = coarse_land & fine_water
    lab, n = ndimage.label(embay, structure=np.ones((3, 3), bool))
    open_sea = fine_water & ~embay
    # Euclidean distance (km, window-mean metric) from every water cell to the nearest open-sea cell
    dist_km = ndimage.distance_transform_edt(~open_sea, sampling=(dy_mean, dx_mean))
    heads = []
    if n:
        sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
        for i in range(1, n + 1):
            area_px = sizes[i - 1]
            area_km2 = float(area_px * area_km2_per_px)
            if area_km2 < MIN_EMBAYMENT_KM2:
                continue
            m = lab == i
            d = dist_km[m]
            j = int(np.argmax(d))
            ys_m, xs_m = np.nonzero(m)
            y0, x0 = int(ys_m[j]), int(xs_m[j])
            depth = float(d[j])
            if depth < MIN_HEAD_DEPTH_KM:
                continue
            heads.append(dict(y=y0, x=x0, depth_km=round(depth, 2), area_km2=round(area_km2, 1)))
    return heads, lab, open_sea


def nearest_arc_position(y0, x0, xs_ring, ys_ring, cum_km):
    d2 = (xs_ring - x0) ** 2 + (ys_ring - y0) ** 2
    j = int(np.argmin(d2))
    return float(cum_km[j]), j


def et_measure():
    ctx = C.load_context()
    geom = ctx["geom"]
    land = ctx["land_win"]
    district = ctx["district"]
    dy_mean, dx_mean = geom.mean_steps()
    area_km2_per_px = dy_mean * dx_mean
    h, w = land.shape
    report = dict(window=C.WIN, dy_mean_km=dy_mean, dx_mean_km=dx_mean,
                  land_window_px=int(land.sum()), land_district_px=int((land & district).sum()),
                  district_px=int(district.sum()))
    scales = {}
    buf_district = ndimage.binary_dilation(district, iterations=int(round(30.0 / min(dy_mean, dx_mean))))
    for S in SMOOTH_KM:
        sigma = (S / dy_mean, S / dx_mean)
        f = smoothed_field(land, sigma)
        coarse_land = f > 0.5
        lines = contour_of(f, 0.5)
        ring, ring_len = pick_main_ring(lines, dy_mean, dx_mean)
        heads, lab, open_sea = embayment_heads(land, coarse_land, dy_mean, dx_mean, area_km2_per_px)
        # keep only heads within/near the district
        heads = [hd for hd in heads if buf_district[hd["y"], hd["x"]]]
        xs_r, ys_r = ring[:, 0], ring[:, 1]
        row_mid = 0.5 * (ys_r[:-1] + ys_r[1:])
        gyy_v = geom.gyy(row_mid); gxx_v = geom.gxx(row_mid)
        seglen_exact = np.hypot(np.diff(ys_r) * gyy_v, np.diff(xs_r) * gxx_v)
        cum = np.concatenate([[0.0], np.cumsum(seglen_exact)])
        # clip ring to the part near the district (same contiguous-run logic as before)
        iy = np.clip(np.round(ys_r).astype(int), 0, h - 1); ix = np.clip(np.round(xs_r).astype(int), 0, w - 1)
        keep = buf_district[iy, ix]
        if not keep.all():
            idxs = np.nonzero(keep)[0]
            runs, cur = [], [idxs[0]] if idxs.size else []
            for k in idxs[1:]:
                if k == cur[-1] + 1:
                    cur.append(k)
                else:
                    runs.append(cur); cur = [k]
            if cur:
                runs.append(cur)
            best_run = max(runs, key=len) if runs else list(range(len(xs_r)))
            xs_k, ys_k = xs_r[best_run], ys_r[best_run]
            cum_k = cum[best_run] - cum[best_run[0]]
        else:
            xs_k, ys_k, cum_k = xs_r, ys_r, cum
        total_km_exact = float(cum_k[-1] - cum_k[0]) if len(cum_k) else 0.0
        head_list = []
        for hd in heads:
            arc_km, j = nearest_arc_position(hd["y"], hd["x"], xs_k, ys_k, cum_k)
            lat, lon = geom.latlon_local(np.array([hd["y"]]), np.array([hd["x"]]))
            head_list.append(dict(y_local=hd["y"], x_local=hd["x"], arc_km=round(arc_km, 1),
                                   depth_km=hd["depth_km"], area_km2=hd["area_km2"],
                                   lat=round(float(lat[0]), 4), lon=round(float(lon[0]), 4)))
        head_list.sort(key=lambda d_: d_["arc_km"])
        scales[str(S)] = dict(sigma_km=S, n_vertices=int(len(xs_k)), total_km_exact=round(total_km_exact, 1),
                               n_heads=len(head_list), heads=head_list,
                               polyline_x=xs_k.tolist(), polyline_y=ys_k.tolist())
    report["scales"] = scales
    not_land = ~land
    dist_px = ndimage.distance_transform_edt(~not_land, sampling=(dy_mean, dx_mean))
    depth_vals = dist_px[district & land]
    report["land_depth_km"] = dict(p10=round(float(np.percentile(depth_vals, 10)), 2),
                                    p50=round(float(np.percentile(depth_vals, 50)), 2),
                                    p90=round(float(np.percentile(depth_vals, 90)), 2),
                                    max=round(float(depth_vals.max()), 2), n=int(depth_vals.size))
    return report, land, district


def norway_measure():
    nw = np.load(C.RF / "etopo2022_windows_20260924_v1" / "norway_fjords.npz")
    z = nw["z"]; lat = nw["lat"]; lon = nw["lon"]
    land = z > 0.0
    dlat = abs(float(lat[1] - lat[0])); dlon = abs(float(lon[1] - lon[0]))
    dy_mean = dlat * C.EARTH_KM_PER_DEG
    ew = C.EARTH_KM_PER_DEG * np.cos(np.radians(lat))
    dx_mean = float(np.mean(ew)) * dlon
    area_km2_per_px = dy_mean * dx_mean
    h, w = z.shape
    scales = {}
    for S in SMOOTH_KM:
        sigma = (S / dy_mean, S / dx_mean)
        f = smoothed_field(land, sigma)
        coarse_land = f > 0.5
        lines = contour_of(f, 0.5)
        ring, ring_len = pick_main_ring(lines, dy_mean, dx_mean, z_for_lat=h, lat_arr=lat)
        heads, lab, open_sea = embayment_heads(land, coarse_land, dy_mean, dx_mean, area_km2_per_px)
        xs_r, ys_r = ring[:, 0], ring[:, 1]
        row_mid = 0.5 * (ys_r[:-1] + ys_r[1:])
        lat_mid = np.interp(row_mid, np.arange(h), lat)
        ew_mid = C.EARTH_KM_PER_DEG * np.cos(np.radians(lat_mid))
        seglen_exact = np.hypot(np.diff(ys_r) * dy_mean, np.diff(xs_r) * ew_mid * dlon)
        cum = np.concatenate([[0.0], np.cumsum(seglen_exact)])
        total_km = float(cum[-1])
        head_list = []
        for hd in heads:
            arc_km, j = nearest_arc_position(hd["y"], hd["x"], xs_r, ys_r, cum)
            head_list.append(dict(y_local=hd["y"], x_local=hd["x"], arc_km=round(arc_km, 1),
                                   depth_km=hd["depth_km"], area_km2=hd["area_km2"],
                                   lat=round(float(np.interp(hd["y"], np.arange(h), lat)), 4),
                                   lon=round(float(np.interp(hd["x"], np.arange(w), lon)), 4)))
        head_list.sort(key=lambda d_: d_["arc_km"])
        arcs = [d_["arc_km"] for d_ in head_list]
        spac = np.diff(arcs) if len(arcs) > 1 else np.array([])
        scales[str(S)] = dict(sigma_km=S, n_vertices=int(len(xs_r)), total_km=round(total_km, 1),
                               n_heads=len(head_list), heads=head_list,
                               spacing_km=dict(n=int(spac.size),
                                                mean=round(float(spac.mean()), 1) if spac.size else None,
                                                std=round(float(spac.std()), 1) if spac.size else None,
                                                cv=round(float(spac.std() / spac.mean()), 3) if spac.size and spac.mean() > 0 else None,
                                                p10=round(float(np.percentile(spac, 10)), 1) if spac.size else None,
                                                p50=round(float(np.percentile(spac, 50)), 1) if spac.size else None,
                                                p90=round(float(np.percentile(spac, 90)), 1) if spac.size else None,
                                                values=[round(float(v), 1) for v in spac]),
                               polyline_x=xs_r.tolist(), polyline_y=ys_r.tolist())
    return dict(shape=[h, w], dy_mean_km=round(dy_mean, 4), dx_mean_km=round(dx_mean, 4), scales=scales), land


def save_plate(land, district, scales, out_path, title):
    H, W = land.shape
    img = np.zeros((H, W, 3), np.uint8)
    img[land] = (210, 205, 185)
    img[~land] = (150, 185, 210)
    if district is not None:
        edge = district & ~ndimage.binary_erosion(district, iterations=2)
        img[edge] = (90, 90, 90)
    im = Image.fromarray(img)
    draw = ImageDraw.Draw(im)
    colors = {"25.0": (220, 30, 30), "100.0": (30, 120, 220)}
    for key, sc in scales.items():
        if "polyline_x" not in sc:
            continue
        pts = list(zip(sc["polyline_x"], sc["polyline_y"]))
        if len(pts) > 1:
            draw.line(pts, fill=colors.get(key, (0, 200, 0)), width=2)
        for hd in sc.get("heads", []):
            x_, y_ = hd.get("x_local"), hd.get("y_local")
            if x_ is None:
                continue
            r = 5
            draw.ellipse([x_ - r, y_ - r, x_ + r, y_ + r], outline=colors.get(key, (0, 200, 0)), width=2)
    draw.text((8, 8), title, fill=(0, 0, 0))
    im.save(out_path)


def main():
    t0 = time.time()
    et_report, land, district = et_measure()
    save_plate(land, district, et_report["scales"], HERE / "measure_et_coast.png",
               "ET district coast: 25km (red) / 100km (blue) generalized, circles = candidate embayment heads")
    nw_report, nland = norway_measure()
    save_plate(nland, None, nw_report["scales"], HERE / "measure_norway_coast.png",
               "Norway window coast: 25km (red) / 100km (blue) generalized, circles = candidate fjord mouths")
    report = dict(schema="cearoi_s13_w2_coast_measure_v2", et=et_report, norway=nw_report,
                  elapsed_s=round(time.time() - t0, 1))
    (HERE / "measure_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("ET land_district_px", et_report["land_district_px"])
    for k, v in et_report["scales"].items():
        print("ET scale", k, "km_exact", v.get("total_km_exact"), "n_heads", v.get("n_heads"))
    print("land_depth_km", et_report["land_depth_km"])
    for k, v in nw_report["scales"].items():
        print("Norway scale", k, "total_km", v.get("total_km"), "n_heads", v.get("n_heads"),
              "spacing", v.get("spacing_km"))
    print("elapsed", report["elapsed_s"])


if __name__ == "__main__":
    main()
