"""Agent K (v5, R112-3): RADIAL-DRAINAGE METRICS of an island surface at 1 km, the same code on the Stage H islands and on
ETOPO 2022 analogues (Kauai, Reunion, resampled to 1 km by c1_dem_anchors_v1.resample):
  * valley spacing (c1_dem_anchors_v1.metrics on the core) and the uncut share (incision < 30 m on land >= 200 m);
  * the network: priority flood + steepest-descent receivers (cearoi_route_v2), channels draining >= A0 km2;
  * JUNCTION ANGLES: at each confluence of two channels, the angle between the two largest tributaries' directions over the
    last L cells above the junction (deg): p25 / p50 / p75, the share in 30-60 deg and the share >= 75 deg (comb-like);
  * STRAHLER orders: counts per order, the maximum, the mean bifurcation ratio;
  * TRUNKS: the main stems (max-drainage donor upward) of the basins reaching the sea, longer than TRUNK_MIN of the island's
    radius: SINUOSITY (path length / head-mouth distance) p50 / p90; RADIAL DEVIATION (the head->mouth bearing against the
    radial bearing from the nearest centre at the trunk's midpoint) sd; PARALLELISM of neighbouring trunks (sorted by mouth
    azimuth about the centre): rho = |d bearing| / |d azimuth| per neighbour pair (1 = ideally radial, 0 = parallel); p50, and
    the PARALLEL SHARE = pairs with rho < 1/3 (more parallel than radial) -- the swept-circle / parallel look;
  * the number of trunk mouths per 100 km of coast and the heads per mouth (convergence).
    python k66_network_metrics.py <out json> <label>=<npy>|etopo:<window>[:y0:x0:h:w] [--island ID --partition DIR] [--centres y,x;y,x] [--window y0 x0 h w]"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(os.environ.get("CEAROI_PROJECT", r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"))
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import c1_dem_anchors_v1 as DA  # noqa: E402
import cearoi_route_v2 as RT  # noqa: E402

A0 = 10.0
L_DIR = 4
TRUNK_MIN = 0.25


def arg(name, default=None, n=1):
    if name in sys.argv:
        i = sys.argv.index(name)
        v = sys.argv[i + 1:i + 1 + n]
        del sys.argv[i:i + 1 + n]
        return v if n > 1 else v[0]
    return default


island = arg("--island"); partdir = arg("--partition"); centres_s = arg("--centres"); win = arg("--window", None, 4)
OUT = Path(sys.argv[1]); SPECS = sys.argv[2:]


def load(spec):
    lab, src = spec.split("=", 1)
    if src.startswith("etopo:"):
        parts = src.split(":")[1:]
        d = np.load(PROJECT / "v3_new_world/modeling/intermediates/rf1/etopo2022_windows_20260924_v1" / f"{parts[0]}.npz")
        z = np.maximum(DA.resample(d["z"], float(np.mean(d["lat"])), 1.0), 0.0)
        if len(parts) == 5:
            y0, x0, h, w = (int(v) for v in parts[1:])
            z = z[y0:y0 + h, x0:x0 + w]
        land = z > 0
        lab_, n_ = ndimage.label(land, np.ones((3, 3), bool))
        big = np.argmax(np.bincount(lab_.ravel())[1:]) + 1
        land = lab_ == big
        k = np.unravel_index(int(np.argmax(np.where(land, z, -1))), z.shape)
        return lab, z.astype(np.float64), land, [k]
    a = np.load(src, mmap_mode="r")
    y0, x0, h, w = (int(v) for v in win) if win else (0, 0, a.shape[0], a.shape[1])
    P = np.load(Path(partdir) / "farhold_group_partition.npz")
    isl = P["island_id"][y0:y0 + h, x0:x0 + w]
    z = np.asarray(a[y0:y0 + h, x0:x0 + w] if a.shape != (h, w) else a, np.float64)
    land = isl == int(island)
    cs = [tuple(int(v) - o for v, o in zip(c.split(","), (y0, x0))) for c in centres_s.split(";")]
    return lab, z, land, cs


def metrics(z, land, centres):
    H, W = z.shape
    outl = RT.outlets(land)
    nog = np.zeros_like(land)
    Fz, parent, order, seen = RT.priority_flood(z, land, outl, nog, nog)
    rcv = np.asarray(RT.receivers(Fz, parent, land, outl, 1.0, 1.0))
    ordk, acyc = RT.kahn_order(rcv, land.ravel())
    acc = np.zeros(H * W)
    for i in ordk:
        acc[i] += 1.0
        if rcv[i] >= 0:
            acc[rcv[i]] += acc[i]
    chan = land.ravel() & (acc >= A0)
    # donors per cell (channel donors only)
    dn = np.nonzero(chan & (rcv >= 0))[0]
    rv = rcv[dn]
    o_ = np.lexsort((-acc[dn], rv))
    rv_s, dn_s = rv[o_], dn[o_]
    first = np.r_[True, rv_s[1:] != rv_s[:-1]]
    starts = np.nonzero(first)[0]
    cnt = np.diff(np.r_[starts, rv_s.size])
    mainup = np.full(H * W, -1, np.int64); mainup[rv_s[starts]] = dn_s[starts]
    second = np.full(H * W, -1, np.int64)
    two = cnt >= 2
    second[rv_s[starts[two]]] = dn_s[starts[two] + 1]

    def up_vec(c):
        p = c
        for _ in range(L_DIR):
            u = mainup[p]
            if u < 0:
                break
            p = u
        return np.array([c // W - p // W, c % W - p % W], float)    # pointing downstream (from the upstream point to c)
    ang = []
    for j in np.nonzero(second >= 0)[0]:
        if not chan[j]:
            continue
        a1 = up_vec(mainup[j]) + np.array([j // W - mainup[j] // W, j % W - mainup[j] % W]); a2 = up_vec(second[j]) + np.array([j // W - second[j] // W, j % W - second[j] % W])
        n1, n2 = np.linalg.norm(a1), np.linalg.norm(a2)
        if n1 > 0 and n2 > 0:
            ang.append(float(np.degrees(np.arccos(np.clip(a1 @ a2 / (n1 * n2), -1, 1)))))
    ang = np.array(ang)
    so = RT.strahler(np.asarray(ordk, np.int64), rcv, chan)
    so = np.asarray(so)
    heads_ = chan & (np.bincount(np.where(chan & (rcv >= 0), rcv, H * W), minlength=H * W + 1)[:H * W] == 0)
    # Strahler stream counts: a stream of order k starts where the order changes (or at a head)
    stream_start = chan & ((mainup < 0) | (so[np.maximum(mainup, 0)] != so))
    counts = {int(k): int((stream_start & (so == k)).sum()) for k in range(1, int(so.max()) + 1)} if so.max() > 0 else {}
    rb = [counts[k] / counts[k + 1] for k in counts if k + 1 in counts and counts[k + 1] > 0]
    # trunks: basins reaching the sea (receiver = -1 sea outlet code in RT.receivers is < 0 at an outlet cell)
    lab_isl = land
    rad = float(np.sqrt(land.sum() / np.pi)) if not centres else float(np.median([np.sqrt(land.sum() / np.pi)]))
    mouths = np.nonzero(chan & (rcv < 0) & outl.ravel())[0]
    trunks = []
    for m in mouths:
        path = [m]; p = m
        while mainup[p] >= 0:
            p = mainup[p]; path.append(p)
        path = np.array(path)
        ys, xs = path // W, path % W
        L = float(np.sum(np.hypot(np.diff(ys), np.diff(xs))))
        dstr = float(np.hypot(ys[-1] - ys[0], xs[-1] - xs[0]))
        if dstr < TRUNK_MIN * rad or dstr <= 0:
            continue
        cy, cx = min(centres, key=lambda c: (c[0] - ys[0]) ** 2 + (c[1] - xs[0]) ** 2)
        brg = np.arctan2(ys[0] - ys[-1], xs[0] - xs[-1])                       # head -> mouth
        mid = len(path) // 2
        rbrg = np.arctan2(ys[mid] - cy, xs[mid] - cx)                           # radial (outward) at the midpoint
        az = np.arctan2(ys[0] - cy, xs[0] - cx)                                 # mouth azimuth
        trunks.append(dict(L=L, d=dstr, sin=L / dstr, brg=brg, dev=float(np.degrees(np.angle(np.exp(1j * (brg - rbrg))))), az=az, acc=float(acc[m]), centre=(cy, cx)))
    rho, par = [], []
    by_c = {}
    for t in trunks:
        by_c.setdefault(t["centre"], []).append(t)
    for c, ts in by_c.items():
        ts.sort(key=lambda t: t["az"])
        for i in range(len(ts)):
            t1, t2 = ts[i], ts[(i + 1) % len(ts)]
            daz = abs(np.angle(np.exp(1j * (t2["az"] - t1["az"]))))
            dbr = abs(np.angle(np.exp(1j * (t2["brg"] - t1["brg"]))))
            if daz < 1e-3 or len(ts) < 3:
                continue
            rho.append(dbr / daz)
    rho = np.array(rho)
    coast_km = float((outl & land).sum())
    out = dict(land_km2=int(land.sum()), A0_km2=A0, junctions=int(ang.size),
               junction_angle_deg_p25_p50_p75=[round(float(np.percentile(ang, q)), 1) for q in (25, 50, 75)] if ang.size else None,
               junction_share_30_60=round(float(((ang >= 30) & (ang <= 60)).mean()), 3) if ang.size else None,
               junction_share_ge75=round(float((ang >= 75).mean()), 3) if ang.size else None,
               strahler_counts=counts, strahler_max=int(so.max()), bifurcation_ratio=round(float(np.mean(rb)), 2) if rb else None,
               trunks=len(trunks), trunk_sinuosity_p50_p90=[round(float(np.percentile([t["sin"] for t in trunks], q)), 3) for q in (50, 90)] if trunks else None,
               radial_deviation_deg_sd=round(float(np.std([t["dev"] for t in trunks])), 1) if trunks else None,
               parallel_rho_p50=round(float(np.median(rho)), 2) if rho.size else None,
               parallel_share_rho_lt_0p33=round(float((rho < 1 / 3).mean()), 3) if rho.size else None,
               mouths_per_100km_coast=round(100.0 * len(trunks) / max(coast_km, 1.0), 2), heads_per_trunk_mouth=round(float(heads_.sum()) / max(len(mouths), 1), 1))
    core = land & (ndimage.distance_transform_edt(land) >= 5)
    m = DA.metrics(z, 1.0, core, land, outl)
    yy, xx = np.mgrid[-3:4, -3:4]
    inc = np.maximum(ndimage.grey_closing(np.where(land, z, 0.0), footprint=(yy ** 2 + xx ** 2) <= 9) - z, 0.0)
    hi = core & (z >= 200)
    out.update(valley_spacing_km=m.get("valley_spacing_km"), band_rms_m=m.get("band_rms_m"), uncut_share=round(float((inc[hi] < 30).mean()), 3) if hi.any() else None)
    return out


res = {}
for spec in SPECS:
    lab, z, land, cs = load(spec)
    res[lab] = metrics(z, land, cs)
    r = res[lab]
    print(f"{lab:22s} vs {r['valley_spacing_km']} km | junction p25/50/75 {r['junction_angle_deg_p25_p50_p75']} 30-60 {r['junction_share_30_60']} >=75 {r['junction_share_ge75']} | "
          f"orders {r['strahler_counts']} Rb {r['bifurcation_ratio']} | trunks {r['trunks']} sinuosity {r['trunk_sinuosity_p50_p90']} radial dev sd {r['radial_deviation_deg_sd']} | "
          f"rho p50 {r['parallel_rho_p50']} parallel share {r['parallel_share_rho_lt_0p33']} | heads/mouth {r['heads_per_trunk_mouth']} | uncut {r['uncut_share']}")
OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
