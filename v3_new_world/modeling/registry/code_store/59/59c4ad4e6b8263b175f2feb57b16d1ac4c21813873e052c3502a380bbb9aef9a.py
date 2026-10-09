"""Agent K: R109 / ADQ-157 -- the SOLIS BARRIER-REEF SEGMENTS (a proposal: a feature record for the marine stage, no
heights, no bathymetry). The author: "accepted, with some barrier reef in the solis range"; the integrator's reading:
roughly a quarter to a third of Solis's eligible coast, on the islands with the widest eligible shelf or the outer,
windward coasts, with a lagoon behind.
Per Solis island (the inventory v2 bodies on Kethara's partition v17d, as k32): the outer coast traced in order; per
contour point
  * rule A (R109 / ADQ-156: T_winter >= 18 C, cearoi_reef_rule_v1) and the river-mouth exclusion (L8 pass-2 mouths, k32);
  * WINDWARD: the annual-mean surface wind (winds v9 p3b_surf, the mean of the 16 phases' u, v) against the coast's
    seaward normal (geographic, through the sheet's own frame): w = -(U . n) / |U| (1 = the wind blows straight onshore);
  * OUTER: no land within 300 km upwind (bed v7's land mask, 0.35 deg cells, sampled every 30 km along -U);
  * SHELF: bed v7's depth 60 km seaward (an information column and a tie-break; the bed's cells are ~64 km);
the eligible windward runs (w >= 0.25, >= 40 km, gaps <= 10 km merged) are ranked by km x (mean w + 0.3 shelf fraction +
0.5 outer fraction) and taken to 30% of Solis's eligible coast (the outer-only runs reached 21.6% in the first pass: the
chain's islands shelter one another within 300 km, so the exposure ranks the runs instead of gating them) (the middle of the reading's 25-33%), at most 60% of any one island's
eligible coast (its leeward stays fringing). The lagoon width: 2-10 km, 2 + 8 x the shelf fraction (depth > -200 m).
    python k46_solis_barrier.py <k32 json> <plates dir> <suffix>"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(os.environ.get("CEAROI_PROJECT", r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"))
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
sys.path.insert(0, str(HERE / "install"))
import cearoi_reef_rule_v1 as RR  # noqa: E402
import cearoi_s12_sheet_geom_v1 as SG1  # noqa: E402

K32, PL, SUF = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
INV = json.loads((RF / "island_inventory_20260926_v2/inventory.json").read_text(encoding="utf-8"))
K = json.loads(K32.read_text(encoding="utf-8"))
F = {s: ImageFont.truetype("C:/Windows/Fonts/arial.ttf", s) for s in (11, 12, 13)}
FB = {s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s) for s in (13, 15, 17)}
S4 = ndimage.generate_binary_structure(2, 1)
S8 = np.ones((3, 3), bool)
SHARE, ISL_CAP, W_MIN, RUN_MIN_KM, GAP_KM, FETCH_KM = 0.30, 0.60, 0.25, 40.0, 10.0, 300.0
DIRS = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]


def trace_outer(mask):
    m = np.pad(mask, 1)
    ys, xs = np.nonzero(m)
    k = np.lexsort((xs, ys))[0]
    start = (int(ys[k]), int(xs[k])); cur, b = start, 6; out = [start]; first = None
    for _ in range(4 * int(mask.sum()) + 100):
        found = False
        for i in range(8):
            d = (b + 1 + i) % 8
            ny, nx = cur[0] + DIRS[d][0], cur[1] + DIRS[d][1]
            if m[ny, nx]:
                prev = (b + i) % 8
                pb = (cur[0] + DIRS[prev][0] - ny, cur[1] + DIRS[prev][1] - nx)
                b = DIRS.index(pb) if pb in DIRS else (d + 4) % 8
                nxt = (ny, nx); found = True
                break
        if not found:
            break
        if first is None:
            first = nxt
        elif cur == start and nxt == first:
            break
        cur = nxt; out.append(cur)
    return np.array(out[:-1] if len(out) > 1 and out[-1] == start else out) - 1


# winds (annual mean of the 16 phases) and the bed
WZ = np.load(RF / "l5_winds_20260924_v9_p3b_surf/l5_winds_v9.npz")
U = WZ["u_phases"].mean(axis=0).astype(np.float64); V = WZ["v_phases"].mean(axis=0).astype(np.float64)
WLAT, WLON = WZ["lat"], WZ["lon"]
BZ = np.load(RF / "bathymetry_20260922_v7/bathymetry_v7.npz")
BED, BLAND = BZ["z_bed"].astype(np.float64), BZ["land"]
BH, BW = BED.shape
BLAT = 84.375 - (np.arange(BH) + 0.5) * (2 * 84.375 / BH); BLON = (np.arange(BW) + 0.5) * (360.0 / BW)


def grid_rc(lat, lon, glat, glon):
    r = np.interp(-lat, -glat, np.arange(glat.size)); c = (np.mod(lon, 360.0) - glon[0]) / (glon[1] - glon[0])
    return r, c


def sample(arr, glat, glon, lat, lon, order=1):
    r, c = grid_rc(lat, lon, glat, glon)
    return ndimage.map_coordinates(arr, [r, np.mod(c, arr.shape[1])], order=order, mode="nearest")


def step(lat, lon, bear_e, bear_n, km):
    """move km along the unit (east, north) direction."""
    dlat = bear_n * km / 111.195
    dlon = bear_e * km / (111.195 * np.maximum(np.cos(np.radians(lat)), 1e-3))
    return lat + dlat, lon + dlon


slug = "kethara"
part = INV["inputs"]["partitions"][slug]
P = np.load(RF / part / f"{slug}_partition.npz")
cls, lake_id = P["cls"], P["lake_id"]
H, W = cls.shape
land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
lab, _ = ndimage.label(land, S8)
sea = np.isin(cls, (0, 1))
geom = SG1.sheet_geom(slug)
sst = RR.SSTField()
mouths = [(m["lat"], m["lon"], m["q_m3s"]) for m in K["mouths"].get(slug, [])]
recs = {r["body"]: r for r in K["islands"]["solis"]}
rows = [r for r in INV["islands"] if r.get("group") == "Solis" and r["sheet"] == slug]
isl = []
for r in rows:
    b = r["body"]; y0, x0, y1, x1 = r["bbox_yxyx"]; pad = 6
    sl = (slice(max(0, y0 - pad), min(H, y1 + pad + 1)), slice(max(0, x0 - pad), min(W, x1 + pad + 1)))
    m = lab[sl] == b
    pts = trace_outer(m)
    n = len(pts)
    dy, dx = geom.step_at((y0 + y1) / 2.0, (x0 + x1) / 2.0)
    d_ = np.diff(np.vstack([pts, pts[:1]]), axis=0).astype(float)
    seg = np.hypot(d_[:, 0] * dy, d_[:, 1] * dx)
    # seaward normal in pixel space from a smoothed land mask, then to geography through the sheet frame
    sm = ndimage.gaussian_filter(m.astype(np.float64), 3.0)
    gy, gx = np.gradient(sm)
    ny_, nx_ = -gy[pts[:, 0], pts[:, 1]], -gx[pts[:, 0], pts[:, 1]]
    nn = np.hypot(ny_, nx_) + 1e-12; ny_ /= nn; nx_ /= nn
    Y = (pts[:, 0] + sl[0].start).astype(np.float64); X = (pts[:, 1] + sl[1].start).astype(np.float64)
    la0, lo0 = (np.asarray(v, np.float64) for v in geom.latlon(Y, X))
    la1, lo1 = (np.asarray(v, np.float64) for v in geom.latlon(Y + 3.0 * ny_, X + 3.0 * nx_))
    de = (np.mod(lo1 - lo0 + 180.0, 360.0) - 180.0) * np.cos(np.radians(la0)); dn = la1 - la0
    nrm = np.hypot(de, dn) + 1e-12; ne, nnn = de / nrm, dn / nrm
    u = sample(U, WLAT, WLON, la0, lo0); v = sample(V, WLAT, WLON, la0, lo0)
    sp = np.hypot(u, v) + 1e-9
    wscore = -(u * ne + v * nnn) / sp
    # outer: no land within FETCH_KM upwind (bed v7 land mask), the coast cell's own coarse cell skipped
    outer = np.ones(n, bool)
    for kk in np.arange(60.0, FETCH_KM + 1, 30.0):
        lat_k, lon_k = step(la0, lo0, -u / sp, -v / sp, kk)
        outer &= sample(BLAND.astype(np.float64), BLAT, BLON, lat_k, lon_k, order=0) < 0.5
    lat_s, lon_s = step(la0, lo0, ne, nnn, 60.0)
    shelf_z = sample(np.where(BLAND, 0.0, BED), BLAT, BLON, lat_s, lon_s)
    okA, tw, _ = sst.eligible(la0, lo0, "A")
    ex = RR.mouth_excluded(la0, lo0, mouths)
    elig = okA & ~ex
    cand = elig & (wscore >= W_MIN)          # windward eligible coast; OUTER exposure ranks the runs (below)
    # runs on the closed contour, gaps <= GAP_KM merged, >= RUN_MIN_KM kept
    runs = []
    if cand.any() and not cand.all():
        start = int(np.argmin(cand))            # a non-candidate point: start the scan after it
        order = np.roll(np.arange(n), -start)
        cur = None; gap = 0.0
        for i in order:
            if cand[i]:
                if cur is None:
                    cur = [i, i, 0.0]
                cur[1] = i; cur[2] += seg[i] + gap; gap = 0.0
            elif cur is not None:
                gap += seg[i]
                if gap > GAP_KM:
                    runs.append(cur); cur = None; gap = 0.0
        if cur is not None:
            runs.append(cur)
    elif cand.all():
        runs = [[0, n - 1, float(seg.sum())]]
    runs = [r_ for r_ in runs if r_[2] >= RUN_MIN_KM]
    elig_km = float(seg[elig].sum())
    rr = []
    for i0, i1, km in runs:
        idx = np.arange(i0, i1 + 1) if i1 >= i0 else np.concatenate([np.arange(i0, n), np.arange(0, i1 + 1)])
        shelf_f = float((shelf_z[idx] > -200.0).mean())
        outer_f = float(outer[idx].mean())
        rr.append(dict(i0=int(i0), i1=int(i1), km=round(km, 1), w_mean=round(float(wscore[idx].mean()), 3), shelf_frac=round(shelf_f, 3),
                       shelf_z_median_m=round(float(np.median(shelf_z[idx])), 0), score=km * (float(wscore[idx].mean()) + 0.3 * shelf_f + 0.5 * outer_f), outer_frac=round(outer_f, 3),
                       lagoon_km=round(2.0 + 8.0 * shelf_f, 1), latlon_mid=[round(float(la0[idx[len(idx) // 2]]), 3), round(float(lo0[idx[len(idx) // 2]]), 3)]))
    isl.append(dict(body=b, rec=recs.get(b, {}), sl=sl, pts=pts, seg=seg, elig=elig, wscore=wscore, outer=outer, runs=rr, elig_km=elig_km,
                    coast_km=float(seg.sum()), wind_ms=[round(float(np.median(u)), 2), round(float(np.median(v)), 2)], nvec=(ny_, nx_)))
tot_elig = sum(i_["elig_km"] for i_ in isl)
target = SHARE * tot_elig
allruns = sorted([(r_["score"], j, k) for j, i_ in enumerate(isl) for k, r_ in enumerate(i_["runs"])], reverse=True)
taken = 0.0
per = {j: 0.0 for j in range(len(isl))}
chosen = []
for sc, j, k in allruns:
    if taken >= target:
        break
    r_ = isl[j]["runs"][k]
    room = ISL_CAP * isl[j]["elig_km"] - per[j]
    if room < RUN_MIN_KM:
        continue
    km = min(r_["km"], room, target - taken + 30.0)
    r_["taken_km"] = round(km, 1)
    per[j] += km; taken += km
    chosen.append((j, k))
out = dict(reading="R109 / ADQ-157: barrier segments on the Solis chain, ~1/4-1/3 of its eligible coast (the integrator's reading), on the outer, windward coasts and the widest shelf",
           method=dict(share_target=SHARE, island_cap=ISL_CAP, windward_min=W_MIN, run_min_km=RUN_MIN_KM, gap_merge_km=GAP_KM, fetch_km=FETCH_KM,
                       wind="l5_winds_20260924_v9_p3b_surf (annual mean of 16 phases, u/v)", bed="bathymetry_20260922_v7 (0.35 deg cells: the shelf is a coarse tie-break)",
                       rule="A (T_winter >= 18 C) + the river-mouth exclusion (R109 / ADQ-156)", lagoon_km="2 + 8 x shelf fraction (bed > -200 m at 60 km seaward)"),
           solis=dict(islands=len(isl), coast_km=round(sum(i_["coast_km"] for i_ in isl), 0), eligible_km=round(tot_elig, 0),
                      barrier_km=round(taken, 0), barrier_share_of_eligible=round(taken / max(tot_elig, 1.0), 4), target_km=round(target, 0)),
           islands=[dict(body=i_["body"], gazetteer_id=i_["rec"].get("gazetteer_id"), name=i_["rec"].get("name"), area_km2=i_["rec"].get("area_km2"),
                         coast_km=round(i_["coast_km"], 1), eligible_km=round(i_["elig_km"], 1), barrier_km=round(per[j], 1),
                         type=("fringing+barrier" if per[j] > 0 else (i_["rec"].get("type") or "fringing")), wind_ms_median_ue_vn=i_["wind_ms"],
                         windward_share=round(float((i_["wscore"] >= W_MIN).mean()), 3), outer_share=round(float(i_["outer"].mean()), 3),
                         segments=[{k_: v_ for k_, v_ in r_.items() if k_ not in ("i0", "i1", "score")} for k, r_ in enumerate(i_["runs"]) if (j, k) in chosen])
                    for j, i_ in enumerate(isl)])
(HERE / f"k46_solis_barrier.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
print(json.dumps(out["solis"]))
for it in out["islands"]:
    print(it["gazetteer_id"], it["name"], it["eligible_km"], it["barrier_km"], it["type"], it["windward_share"], it["outer_share"], len(it["segments"]))
# ---- the plate: the Solis region on Kethara's frame (1 px = st cells)
y0 = min(i_["sl"][0].start for i_ in isl); y1 = max(i_["sl"][0].stop for i_ in isl)
x0 = min(i_["sl"][1].start for i_ in isl); x1 = max(i_["sl"][1].stop for i_ in isl)
pad = 80; y0, y1, x0, x1 = max(0, y0 - pad), min(H, y1 + pad), max(0, x0 - pad), min(W, x1 + pad)
st = max(1, int(np.ceil(max(y1 - y0, x1 - x0) / 1500)))
L_ = land[y0:y1:st, x0:x1:st]
rgb = np.full(L_.shape + (3,), (205, 226, 240), np.uint8); rgb[L_] = (215, 213, 205)
im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
for j, i_ in enumerate(isl):
    m = lab[i_["sl"]] == i_["body"]
    ys, xs = np.nonzero(m)
    col = (40, 170, 90) if i_["elig_km"] > 0 else (150, 150, 150)
    for y_, x_ in zip((ys + i_["sl"][0].start - y0) // st, (xs + i_["sl"][1].start - x0) // st):
        pass
    sub = np.zeros((y1 - y0, x1 - x0), bool)
    sub[i_["sl"][0].start - y0:i_["sl"][0].stop - y0, i_["sl"][1].start - x0:i_["sl"][1].stop - x0] |= m
    arr = np.asarray(im).copy(); arr[sub[::st, ::st]] = col; im = Image.fromarray(arr); d = ImageDraw.Draw(im)
    pts = i_["pts"]; n = len(pts)
    cy, cx = (pts[:, 0] + i_["sl"][0].start - y0) / st, (pts[:, 1] + i_["sl"][1].start - x0) / st
    for k in range(n):
        if i_["elig"][k]:
            d.point((cx[k], cy[k]), fill=(0, 150, 210))
    ny_, nx_ = i_["nvec"]
    for k_, r_ in enumerate(i_["runs"]):
        if (j, k_) not in chosen:
            continue
        idx = np.arange(r_["i0"], r_["i1"] + 1) if r_["i1"] >= r_["i0"] else np.concatenate([np.arange(r_["i0"], n), np.arange(0, r_["i1"] + 1)])
        off = (r_["lagoon_km"] / 0.5 / max(sum(geom.mean_step_km()), 1e-6)) + 2.0
        pxy = [(float(cx[i] + nx_[i] * off / st), float(cy[i] + ny_[i] * off / st)) for i in idx]
        d.line(pxy, fill=(120, 40, 190), width=3)
    yy, xx = np.nonzero(sub[::st, ::st])
    if yy.size and i_["rec"].get("name"):
        d.text((float(xx.mean()) + 8, float(yy.mean()) - 6), i_["rec"]["name"], font=F[12], fill=(0, 0, 0))
    if yy.size:
        # the wind arrow (annual mean) at the island centre, in the sheet frame
        la_c, lo_c = (float(np.asarray(v_)) for v_ in geom.latlon(float(yy.mean() * st + y0), float(xx.mean() * st + x0)))
        uc = float(sample(U, WLAT, WLON, np.array([la_c]), np.array([lo_c]))[0]); vc = float(sample(V, WLAT, WLON, np.array([la_c]), np.array([lo_c]))[0])
        la2, lo2 = step(np.array([la_c]), np.array([lo_c]), uc / (np.hypot(uc, vc) + 1e-9), vc / (np.hypot(uc, vc) + 1e-9), 150.0)
        # back to pixels through a numerical inverse of the frame (two probes)
        r00 = np.array([yy.mean() * st + y0, xx.mean() * st + x0])
        la_y, lo_y = (float(np.asarray(v_)) for v_ in geom.latlon(r00[0] + 10, r00[1])); la_x, lo_x = (float(np.asarray(v_)) for v_ in geom.latlon(r00[0], r00[1] + 10))
        Jm = np.array([[la_y - la_c, la_x - la_c], [(lo_y - lo_c), (lo_x - lo_c)]]) / 10.0
        dpx = np.linalg.solve(Jm, np.array([la2[0] - la_c, lo2[0] - lo_c]))
        p0 = (float(xx.mean()), float(yy.mean())); p1 = (p0[0] + dpx[1] / st, p0[1] + dpx[0] / st)
        d.line([p0, p1], fill=(230, 120, 0), width=2); d.ellipse([p1[0] - 3, p1[1] - 3, p1[0] + 3, p1[1] + 3], fill=(230, 120, 0))
W0, H0 = im.size
plate = Image.new("RGB", (max(W0 + 20, 1500), H0 + 150 + 16 * len(out["islands"])), (248, 246, 240))
dp = ImageDraw.Draw(plate)
dp.text((10, 8), "R109 / ADQ-157 (Agent K, v3): SOLIS barrier-reef segments -- the outer, windward coasts (proposal; the marine stage builds the reef)", font=FB[17], fill=(0, 0, 0))
s_ = out["solis"]
dp.text((10, 34), f"purple = barrier segment (drawn offshore by its lagoon width, 2-10 km); blue dots = rule-A eligible coast (fringing elsewhere); grey island = no eligible coast; "
                  f"orange arrow = the annual-mean surface wind (150 km); Kethara frame 1 px = {st} cells", font=F[13], fill=(30, 30, 30))
dp.text((10, 54), f"Solis: {s_['islands']} islands, coast {s_['coast_km']:,.0f} km, eligible (rule A, net of river mouths) {s_['eligible_km']:,.0f} km; "
                  f"BARRIER {s_['barrier_km']:,.0f} km = {100 * s_['barrier_share_of_eligible']:.1f}% of the eligible coast (target 30%: the reading's 25-33%)", font=FB[13], fill=(80, 0, 120))
plate.paste(im, (10, 76))
y_ = 86 + H0
for i, it in enumerate(out["islands"]):
    dp.text((10, y_ + 16 * i), f"{it['gazetteer_id']} {it['name'] or ''}: eligible {it['eligible_km']:,.0f} km, barrier {it['barrier_km']:,.0f} km ({len(it['segments'])} seg.), "
                               f"type {it['type']}; windward share {it['windward_share']}, outer share {it['outer_share']}; wind (u, v) {it['wind_ms_median_ue_vn']} m/s", font=F[12], fill=(0, 0, 0))
p = PL / f"stageH_reef_solis_barrier_{SUF}.png"
plate.save(p)
print(p, plate.size)
