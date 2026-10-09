#!/usr/bin/env python3
"""c1_l8_route_sheet_v16.py -- v15 + R81 LEVER D, --lake-storage: every SPILLING reservoir's per-phase outflow is
level-pool routed (cearoi_route_v3.accumulate_phases_storage: S = A h, weir Q = 1.7 w h^1.5, w = W_COEF Qbar^0.5,
periodic steady state) instead of v15's pass-through with deficit carry. A = the reservoir's open-water area at spill
level (the same pixels whose evaporation is its loss). Annual decisions, masses and every other step are unchanged;
without --lake-storage it is v15 (null regression). Earth anchor: cearoi_route_v3.earth_anchor_level_pool (Ladoga-Neva).


c1_l8_route_sheet_v15.py -- v14 with the binding capture applied LAST. The trace of v14 showed that the reservoir-node
re-pointing and the endorheic re-route (both later than v14's override) re-pointed falls-course pixels lying in depressions
and breached valleys: the site-1 river went to the sea. v15 re-applies the course pointers immediately before the final
topological order. Also: each site's capture point must lie >= 60 px from earlier capture points (v14's sites 1 and 2 took
the same river, 16 px apart), and the falls are reported PER SITE (lip nearest each site's crest), not sorted by discharge.

c1_l8_route_sheet_v14.py -- v13 with the falls capture made BINDING. In v13 the site-1 falls got 0 m3/s: at the capture
point the steepest-descent receiver chose the river's natural downstream slope over the burned course (similar gradients).
v14 re-points every falls-course pixel to the next pixel along its course, from the capture point to the interior entry.
The course is a simple path ending in the interior, which drains only to the aquifer windows, so no cycle can form;
kahn_order re-checks it. The falls drop is now reported from the APPROVED heights (crest - floor), not the routing copy.

c1_l8_route_sheet_v13.py -- v12 + the R80-3 RIFTLANDS FALLS (LP only). v12's divide worked, but there were no falls: no
authored pass touches the rim. The author chose the rim saddles 1 (WSW, crest 358 m), 2 (W, 542 m) and the eastern pair,
taken at site 4 (E, 619 m), from l8_rift_falls_candidates_20260923_v1, with "Capture a river". For each site:
  * CAPTURE POINT: among outside river pixels of the v12 LP routing (Q >= 20 m3/s, relaxed to 5 if none) within 200 px of
    the saddle and >= 20 m ABOVE its crest (so the river can flow over by gravity), the one maximising Q / (1 + d / 50 px);
  * COURSE: a least-cost 8-connected path (step length x (1 + uphill m / 10)) from the capture point to the saddle crest,
    then straight down to the nearest interior pixel beyond the wall;
  * burned into the ROUTING COPY as an edge (kind "falls", monotone profile), and its pixels open the rim wall (they are
    falls lips where they touch the interior). The captured river and its whole upstream catchment pour onto the floor
    and into the local aquifer system. Approved heights are untouched.

c1_l8_route_sheet_v12.py -- v11 + the RIFTLANDS HYDROLOGY the author specified (R80), LP only:
  "the majority of the rivers and streams coming out of the surrounding mountains should route around the riftlands due
  to the rim around it, a few penetrate in stunning falls near areas where the rim is lower/eroded, these are also the
  usual locations where there are passes allowing descent and ascent into and out of the riftlands without climbing gear
  needed, within the riftlands their should be two aquifer systems, and underground river/lake systems each penetrated
  by one of the sil crater canyons." + ADQ-51: Eterna + Noxa primary windows, Inferma and Arctinis secondary windows.
  * INTERIOR = the rift class (partition v16) filled. A 2-px WALL just outside it is removed from the flood domain, so
    neither the sea flood nor the interior flood can cross the rim. Outside water routes AROUND the Riftlands.
  * FALLS LIPS = pass-corridor / authored-pass pixels (class 9/7) touching the interior: the only openings. They are
    outlets of the outside flood, and each lip's receiver is re-pointed to its lowest interior neighbour, so their local
    catchments fall onto the floor.
  * The interior is flooded ONLY from the four crater WINDOWS (gate: interior entered only from inside). Every floor pixel
    drains to a window. Windows map to TWO AQUIFER SYSTEMS (R80_SYSTEMS); window terminals are aquifer export, not salt
    basins. No reservoirs inside the interior.
  * Wall pixels drain to their lowest outside neighbour (no water lost).
Other sheets: identical to v11.

c1_l8_route_sheet_v11.py -- v10 with the course rasterizer deduplicating only CONSECUTIVE repeats. v10 removed every
repeated pixel, so a winding course that crosses its own path (LP head:5 -> pit:5, sinuosity 2.35) left a gap and
failed the connectivity assertion (LP attempts 1-4, logs kept in the _FAILED_a* folders).

c1_l8_route_sheet_v10.py -- v9 + (i) heights / partition / graph paths from cearoi_sheet_geom_v1 (LP:
heights v16 + partition v5 after R78-1, graph v3 with the Carrand falls R77-1); (ii) the RIFTLANDS AQUIFER
rule (R15-6): an ENDORHEIC reservoir that contains Sil crater pixels (heights json "craters" windows)
drains to the underground aquifers -- low salinity, no evaporative terminal lake; its inflow is
reported as aquifer export. Other endorheic rift depressions stay terminal (salt flat / marsh). Rift
class stays excluded from the mountain breach (R75-5).

c1_l8_route_sheet_v9.py -- v8 + ONE GEOMETRY INTERFACE (cearoi_sheet_geom_v1) so Polnaria's fitted
south-polar azimuthal-equidistant sheet (R10-4) routes natively; partition v4 for Polnaria (R33-2).
Numerics for the ten continent sheets are unchanged (same NativeTransform calls).

c1_l8_route_sheet_v8.py -- v7 + a WIDER mountain test. p7 still left terminal lakes in pockets between
lone-mountain stamps: their floors and 2-px rims are plain/margin, but they sit inside mountain country.
v8 also breaches a depression whose SURROUNDINGS within SURR_KM = 10 km are >= SURR_FRAC = 25%
mountain classes (measured on p7: 383 of 876 endorheic depressions). Large lowland basins with plains
floors and plains surroundings are still judged by water balance.

c1_l8_route_sheet_v7.py -- v6 + MOUNTAIN VALLEYS ARE BREACHED, NOT FILLED (the author on the p6
plate: "dont fill mountain valleys with water ... almost all of which should have drainage paths
through passes and down slopes. You've filled every mountain valley because the scale of terrain is
incorrectly reading them as closed since pixel resolution is still multiple kilometers").
  * A significant depression whose RIM (2-px band) or FLOOR is >= 50% mountain classes (range 4,
    lone 5, hill 6, pass_authored 7, valley 8, pass_corridor 9; NOT rift 10) is BREACHED: its
    sub-pixel outlet is taken as real, so it drains through its lowest pass (forced through-flow,
    never endorheic, never flagged).
  * It keeps a small VALLEY LAKE on its floor (pixels within TARN_M = 20 m of its lowest point).
    Only that holds water and evaporates; the rest of the valley floor is land.
  * Lowland/plains depressions are still judged by water balance (R74-3); ruled lakes, rules
    unchanged.

c1_l8_route_sheet_v6.py -- v5 + R75-1 SEEDED MEANDER NOISE and R75-3 AUTHOR-SUSTAINED LAKES.
  * Physical reservoirs (depressions >= 100 km2, ruled lakes) are identified on the UN-NOISED
    conditioned copy, exactly as v5. Then seeded smooth noise (cearoi_seeds_v1, project seed
    20260918; octaves 6/15/40 km, weights .25/.5/.25) is added to a SECOND copy, outside
    reservoirs (+3 px), lakes, ports, rings and burned courses. Its amplitude is scaled to the local
    regional gradient (A = 0.5 x g x 15 km, capped at 25 m), so it diverts flow without reversing
    it. Directions come from the noised flood. Every pointer still goes to an earlier-visited pixel,
    so the network is acyclic. Noise pits are passed through, never reservoirs: noise creates no
    lakes and no endorheic basins.
  * AUTHOR_SUSTAINED ruled lakes (R75-3: ela_tarem lake 2) report their deficit as a declared
    spring/aquifer inflow, not a flag.
  * Diagnostic: reach sinuosity (100-km reaches) along the 10 largest rivers (R26 target 1.15-1.24).
  Approved heights are never modified.

c1_l8_route_sheet_v5.py -- v4 + RESERVOIRS AS NODES. In v4 the lake-edge pixels beside the port had
receivers straight into the (lower) burned channel, so lake water left through several pixels and
bypassed the exit where the balance is applied (ET-61 carried the full 2,963 km3/yr catchment,
55,907 m3/s, with no lake evaporation). v5: every reservoir pixel routes to its EXIT pixel and only
the exit routes onward, so each reservoir's balance sees all of its inflow. (Endorheic interiors are
re-routed afterwards, unchanged.)

c1_l8_route_sheet_v4.py -- v3 + an 8-CONNECTED course rasterizer. v3's raster_course left 2-px
gaps where segment endpoints rounded differently (ET-61: gaps at steps 9, 26, 44, 57, 64...), so
the burned channel was broken and the sea-side flood could not climb it: lake 1 filled to 784 m
and drained over a rim into an endorheic basin. v4 bridges every jump between consecutive
rasterized points and ASSERTS 8-connectivity for every burned course.

c1_l8_route_sheet_v3.py -- v2 + RULED LAKES ARE THEIR OWN RESERVOIRS. v2 labelled lakes together
with any depression touching them, so the merged reservoir's exit (its first-visited pixel) fell
in the depression, not at the lake's port: lake 1 read 0.02 km3/yr inflow. v3 labels depressions
on (dep & ~lake) and appends each ruled lake as a separate reservoir; a lake's exit is its
first-visited LAKE pixel (the port entry).

c1_l8_route_sheet_v2.py -- v1 + two fixes found in pilot p1 (ela_tarem):
  (1) ONE-WAY lake gates (cearoi_route_v2): rings keep their true heights and may be entered only
      from the lake side; v1's two-way 1e7 wall cut every ported lake off from its own catchment.
  (2) SIGNIFICANCE FLOOR: depressions smaller than A_SIG_KM2 = 100 km2 at spill level (and not
      holding a ruled lake) are DEM roughness (R19 variance), treated as filled pass-through land
      -- p1 had 699,579 depressions, median 1 px, and read 64% of land as endorheic.
      A_SIG is a declared parameter for the author's review.

c1_l8_route_sheet_v1.py -- L8 stage B: water balance + routing on ONE native sheet (R74-1..4).

    python c1_l8_route_sheet_v1.py --slug ela_tarem --tag p1

Steps
 1. Terrain: approved final heights (v14 / ET v14b / LP v15), partition land_final + lake_id,
    lake levels (final_rechecks), drainage graph (ports, edges with courses).
 2. CONDITIONED COPY zc (approved heights are never modified):
      * lakes flat at their one ruled level (R12);
      * for lakes with graph ports: the 3-px seal ring (plus 1 px) is impassable except within
        2 px of a port or on an edge course -- a lake is crossed ONLY at its ports (R35-5);
      * every graph edge course (authored ET-61, LP channels/watercourses) is burned as a
        monotone profile from src level to dst level (-5 m), so the router follows it.
 3. Priority flood from the sea outlets -> filled level F, visit order, parent; receivers by
    steepest descent on F (acyclic by construction).
 4. RESERVOIRS = connected depressions (F > zc) and ruled lakes. Exit pixel = first visited.
    R74-3: a depression SPILLS if inflow + P*A >= PET_openwater*A (annual), else ENDORHEIC;
    ruled lakes always spill (R12 freshwater) and any deficit is FLAGGED. Endorheic interiors
    are re-routed by raw steepest descent to their low points (terminals); a terminal-lake
    extent is estimated by hypsometry (A = inflow / net evaporation rate).
 5. Forcing on native pixels: the cearoi_hydro_v2 kernel runs once per (climate cell, 50-m
    elevation band) combination with T lapsed 6.5 K/km from the climate cell's elevation (as
    air2d) and P unchanged (L6 orography is at 100 km); each pixel blends its four surrounding
    climate cells bilinearly at its own band. Open-water combos for reservoir pixels.
 6. Accumulation: 16 phases (m3 per phase; periodic buffering at spilling reservoirs), annual
    = sum. Discharge m3/s. Mass balance: runoff in = sea outflow + terminal loss + reservoir
    evaporation + flagged deficits.
Outputs: rf1/l8_routing_20260923_v1_{tag}/{slug}_l8.npz, {slug}_l8_report.json, run.log.
"""
import argparse
import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

import cearoi_climate_loader_v1 as CL
import cearoi_hydro_v2 as H
import cearoi_native_geom_v1 as G
import cearoi_route_v3 as RT                      # v16: v2 + level-pool storage (v2 paths unchanged)
import cearoi_seeds_v1 as SS
import cearoi_sheet_geom_v2 as SG
import c1_greenhouse_tunes_v1 as EBM

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFIT = RF / "c1/refit_drymatched_20260918"
S0 = EBM.S0_CEAROI * 1.002
LAPSE = 6.5e-3
BAND_M = 50.0
N_YEARS = 15
RIVER_Q = 5.0                                     # m3/s (legacy class floor)
CLASSES = (5.0, 50.0, 500.0, 5000.0, 50000.0)
A_SIG_KM2 = 100.0
R80_SYSTEMS = {"west (Noxa + Inferma)": ["Sil Noxa", "Sil Inferma"],
               "centre-east (Eterna + Arctinis)": ["Sil Eterna", "Sil Arctinis"]}
PASS_CLS = (7, 9)
FALLS_CAND = RF / "l8_rift_falls_candidates_20260923_v1/candidates.json"
FALLS_SITES = (1, 2, 4)                          # R80-3: the author's choice (4 = the better of the eastern pair 4/5)
FALLS_Q_BASIS = RF / "l8_routing_20260923_v12_r4_lp/lp_l8.npz"
MTN_CLS = (4, 5, 6, 7, 8, 9)
MTN_FRAC = 0.5
TARN_M = 20.0
SURR_KM, SURR_FRAC = 10.0, 0.25
SEED = 20260918                                   # project seed (l3_heights_v13_v1)
NOISE_OCT_KM = ((6.0, 0.25), (15.0, 0.5), (40.0, 0.25))
NOISE_C, NOISE_L_KM, NOISE_CAP_M = 0.5, 15.0, 25.0
AUTHOR_SUSTAINED = {("ela_tarem", 2): "R75-3: freshwater; spring/aquifer-fed inflow declared"}


def elev_path(slug):
    if slug == "lp":
        return RF / "heights_v15_20260921_v1/lp_elev_v15.npy"
    if slug == "ela_tarem":
        return RF / "heights_v14_20260921_v2/ela_tarem_elev_v14.npy"
    return RF / f"heights_v14_20260920_v1/{slug}_elev_v14.npy"


def graph_path(slug):
    if slug == "ela_tarem":
        return RF / "drainage_graph_20260921_v2/ela_tarem_graph.json"
    return RF / f"drainage_graph_20260920_v1/{slug}_graph.json"


class Tee:
    def __init__(self, p):
        self.f = open(p, "a", encoding="utf-8"); self.o = sys.stdout

    def write(self, s):
        self.o.write(s); self.f.write(s)

    def flush(self):
        self.o.flush(); self.f.flush()


def raster_course(pts, H_, W_):
    """8-connected raster of a polyline (v4): round every vertex, then walk each pair of
    consecutive rounded points with a Chebyshev-step line so no gap can occur."""
    rp = [(int(round(y)), int(round(x))) for y, x in pts]
    out = [rp[0]]
    for (y0, x0), (y1, x1) in zip(rp[:-1], rp[1:]):
        n = max(abs(y1 - y0), abs(x1 - x0))
        for k in range(1, n + 1):
            out.append((y0 + int(round((y1 - y0) * k / n)), x0 + int(round((x1 - x0) * k / n))))
    res = []
    for p in out:                                   # v11: drop only consecutive repeats (a course may cross itself)
        if 0 <= p[0] < H_ and 0 <= p[1] < W_ and (not res or res[-1] != p):
            res.append(p)
    for a_, b_ in zip(res[:-1], res[1:]):
        assert max(abs(a_[0] - b_[0]), abs(a_[1] - b_[1])) <= 1, ("course gap", a_, b_)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--freeze", default=None)
    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    ap.add_argument("--lake-storage", action="store_true", help="R81 lever D: level-pool routing at spilling lakes")
    ap.add_argument("--w-coef", type=float, default=RT.W_COEF, help="outlet width coefficient (w = c Qbar^0.5)")
    a = ap.parse_args()
    FZ = Path(a.freeze) if a.freeze else None
    GEN = RF / f"l8_routing_20260924_v16_{a.tag}"
    GEN.mkdir(parents=True, exist_ok=True)
    out_npz = GEN / f"{a.slug}_l8.npz"
    if out_npz.exists():
        raise SystemExit(f"REFUSED (S7-06 guard): {out_npz.name} exists")
    sys.stdout = Tee(GEN / f"{a.slug}_run.log")
    T0 = time.time()
    print("=" * 78)
    print(f"L8 STAGE B -- native routing + water balance: {a.slug}  (R74-1..4)")
    print("=" * 78)

    # ---- 1. terrain ------------------------------------------------------------------
    z = np.load(SG.elev_path(a.slug)).astype(np.float64)
    Pz = np.load(SG.partition_path(a.slug))
    land = Pz["land_final"].astype(bool)
    lake = Pz["lake_id"].astype(np.int32)
    Hh, Ww = z.shape
    rc = json.loads((RF / "final_rechecks_20260921_v1.json").read_text(encoding="utf-8"))
    levels = {int(k): float(v) for k, v in rc["sheets"][a.slug]["lake_levels_m"].items()}
    gr = json.loads(SG.graph_path(a.slug).read_text(encoding="utf-8"))
    nt = SG.sheet_geom(a.slug)
    dyk, dxk = nt.mean_step_km()
    print(f"  heights {SG.elev_path(a.slug).relative_to(RF)}  {Hh}x{Ww}  land {land.sum():,} px  step {dyk:.3f}x{dxk:.3f} km")
    print(f"  lakes {levels}  graph {SG.graph_path(a.slug).relative_to(RF)}: {len(gr['edges'])} edges, {len(gr['ports'])} ports")

    # ---- R80-3: synthetic FALLS edges (LP) -----------------------------------------------------
    falls_info = []
    if a.slug == "lp":
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import dijkstra
        cand = {c["id"]: c for c in json.loads(FALLS_CAND.read_text(encoding="utf-8"))["candidates"]}
        Qb = np.load(FALLS_Q_BASIS)["Q_ann_m3s"]
        clsF = Pz["cls"]
        intF = ndimage.binary_fill_holes((clsF == 10) & land)
        wallF = ndimage.binary_dilation(intF, np.ones((3, 3), bool), iterations=2) & ~intF
        dti, (tiy, tix) = ndimage.distance_transform_edt(~intF, return_indices=True)
        taken = []                                            # v15: distinct rivers per falls
        for sid in FALLS_SITES:
            c = cand[sid]
            cy_, cx_ = c["crest_yx"]
            zc_crest = float(z[cy_, cx_])
            win = 200
            wy0, wy1 = max(0, cy_ - win), min(Hh, cy_ + win + 1)
            wx0, wx1 = max(0, cx_ - win), min(Ww, cx_ + win + 1)
            Qw = Qb[wy0:wy1, wx0:wx1]; zw_ = z[wy0:wy1, wx0:wx1]
            ok_ = land[wy0:wy1, wx0:wx1] & ~intF[wy0:wy1, wx0:wx1] & ~wallF[wy0:wy1, wx0:wx1] & (zw_ >= zc_crest + 20.0)
            Yw, Xw = np.mgrid[wy0:wy1, wx0:wx1]
            for (ty, tx) in taken:
                ok_ &= np.hypot(Yw - ty, Xw - tx) >= 60.0
            dd = np.hypot(Yw - cy_, Xw - cx_)
            pick = None
            for qmin in (20.0, 5.0):
                m_ = ok_ & (Qw >= qmin) & (dd <= win)
                if m_.any():
                    sc = np.where(m_, Qw / (1.0 + dd / 50.0), -1.0)
                    k_ = int(np.argmax(sc)); pick = (Yw.ravel()[k_], Xw.ravel()[k_], float(Qw.ravel()[k_]), qmin)
                    break
            if pick is None:
                falls_info.append(dict(site=sid, status="no capturable river", crest_yx=[cy_, cx_]))
                continue
            py_, px_, qcap, qmin = pick
            taken.append((py_, px_))
            # least-cost path capture -> crest on the window
            hh, ww = wy1 - wy0, wx1 - wx0
            idx = np.arange(hh * ww).reshape(hh, ww)
            rows, cols, vals = [], [], []
            for dy_, dx_ in ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)):
                sa = (slice(max(0, -dy_), hh - max(0, dy_)), slice(max(0, -dx_), ww - max(0, dx_)))
                sb = (slice(max(0, dy_), hh - max(0, -dy_)), slice(max(0, dx_), ww - max(0, -dx_)))
                up = np.maximum(zw_[sb] - zw_[sa], 0.0)
                blocked = intF[wy0:wy1, wx0:wx1][sb]
                cost = np.hypot(dy_, dx_) * (1.0 + up / 10.0) + np.where(blocked, 1e6, 0.0)
                rows.append(idx[sa].ravel()); cols.append(idx[sb].ravel()); vals.append(cost.ravel())
            G_ = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(hh * ww, hh * ww)).tocsr()
            src = (py_ - wy0) * ww + (px_ - wx0); dstn = (cy_ - wy0) * ww + (cx_ - wx0)
            dist, pred = dijkstra(G_, indices=src, return_predecessors=True)
            path = [dstn]
            while path[-1] != src and pred[path[-1]] >= 0:
                path.append(int(pred[path[-1]]))
            path = path[::-1]
            pts = [[float(p // ww + wy0), float(p % ww + wx0)] for p in path]
            ey_, ex_ = int(tiy[cy_, cx_]), int(tix[cy_, cx_])        # nearest interior pixel to the crest
            pts.append([float(ey_), float(ex_)])
            floor_z = float(np.percentile(z[intF & (dti == 0)][::50], 50)) if False else float(z[ey_, ex_])
            gr["edges"].append(dict(edge=len(gr["edges"]), kind="falls", src=f"capture:{sid}", dst="riftlands",
                                    src_level_m=float(z[py_, px_]), dst_level_m=floor_z, course_yx=pts))
            la_, lo_ = nt.latlon(float(cy_), float(cx_))
            falls_info.append(dict(site=sid, crest_yx=[cy_, cx_], crest_m=round(zc_crest, 0), lat=round(float(la_), 2), lon=round(float(lo_), 2),
                                   capture_yx=[int(py_), int(px_)], capture_z_m=round(float(z[py_, px_]), 0),
                                   captured_q_basis_m3s=round(qcap, 1), q_threshold=qmin, course_px=len(pts),
                                   drop_crest_to_floor_m=round(zc_crest - floor_z, 0)))
        print(f"  R80-3 falls edges: " + "; ".join(f"site {f_['site']}: capture {f_.get('captured_q_basis_m3s')} m3/s, "
                                                    f"{f_.get('course_px')} px" for f_ in falls_info))

    # ---- 2. conditioned copy -------------------------------------------------------------
    zc = z.copy()
    for lid, lev in levels.items():
        zc[lake == lid] = lev
    course_px = np.zeros((Hh, Ww), bool)
    burned = []
    for e in gr["edges"]:
        pts = e["course_yx"]
        px = raster_course(pts, Hh, Ww)
        L = len(px)
        s_lev, d_lev = float(e["src_level_m"]), float(e["dst_level_m"])
        for k, (y, x) in enumerate(px):
            prof = s_lev + (d_lev - s_lev) * k / max(L - 1, 1) - 5.0
            if land[y, x]:
                zc[y, x] = min(zc[y, x], prof)
            course_px[y, x] = True
        burned.append(dict(edge=e["edge"], kind=e["kind"], src=e["src"], dst=e["dst"], px=L))
    ported = {p["lake_id"] for p in gr["ports"]}
    port_zone = np.zeros((Hh, Ww), bool)
    for p in gr["ports"]:
        y, x = p["yx"]
        port_zone[max(0, y - 2):y + 3, max(0, x - 2):x + 3] = True
    ring_block = np.zeros((Hh, Ww), bool)
    for lid in ported:
        m = lake == lid
        ring = ndimage.binary_dilation(m, iterations=4) & ~m & land
        ring_block |= ring & ~port_zone & ~ndimage.binary_dilation(course_px, iterations=1)
    print(f"  conditioned: {len(burned)} courses burned; {int(ring_block.sum()):,} ring px gated one-way "
          f"(ported lakes {sorted(ported)}); approved heights untouched")

    # ---- R80 Riftlands: interior, wall, falls lips, crater windows (LP only) ----------------
    interior = np.zeros((Hh, Ww), bool)
    wall = np.zeros((Hh, Ww), bool)
    lips = np.zeros((Hh, Ww), bool)
    windows = np.zeros((Hh, Ww), bool)
    win_sys = np.zeros((Hh, Ww), np.int8)
    rift_info = None
    if a.slug == "lp":
        clsP_ = Pz["cls"]
        interior = ndimage.binary_fill_holes((clsP_ == 10) & land)
        falls_mask = np.zeros((Hh, Ww), bool)
        for e in gr["edges"]:
            if e.get("kind") == "falls":
                for (yy__, xx__) in raster_course(e["course_yx"], Hh, Ww):
                    falls_mask[yy__, xx__] = True
        falls_mask = ndimage.binary_dilation(falls_mask, np.ones((3, 3), bool))
        passes_ = (np.isin(clsP_, PASS_CLS) | falls_mask) & land & ~interior
        lips = passes_ & ndimage.binary_dilation(interior, np.ones((3, 3), bool))
        wall = ndimage.binary_dilation(interior, np.ones((3, 3), bool), iterations=2) & ~interior & land & ~passes_
        crs = json.loads(SG.elev_path(a.slug).with_suffix(".json").read_text(encoding="utf-8"))["craters"]
        cmap = {}
        for si, (sname, members) in enumerate(R80_SYSTEMS.items(), 1):
            for c_ in crs:
                if c_["name"] in members:
                    wy0, wx0, wy1, wx1 = c_["window"]
                    blk = np.zeros((Hh, Ww), bool); blk[wy0:wy1 + 1, wx0:wx1 + 1] = True
                    blk &= interior & (z <= np.percentile(z[wy0:wy1 + 1, wx0:wx1 + 1], 25))
                    windows |= blk
                    win_sys[blk] = si
                    cmap[c_["name"]] = dict(system=sname, px=int(blk.sum()))
        lip_lab, n_lips = ndimage.label(lips, np.ones((3, 3), bool))
        rift_info = dict(interior_px=int(interior.sum()), wall_px=int(wall.sum()), n_falls=int(n_lips), windows=cmap)
        print(f"  R80 Riftlands: interior {int(interior.sum()):,} px; wall {int(wall.sum()):,} px; {n_lips} falls lips "
              f"({int(lips.sum())} px); windows {cmap}")
    dom = land & ~wall
    gate_c = ring_block | interior
    inside_c = (lake > 0) | interior

    # ---- 3. flood + receivers -----------------------------------------------------------
    t = time.time()
    outl = (RT.outlets(land) & ~interior & ~wall) | windows | lips
    F, parent, order, seen = RT.priority_flood(zc, dom, outl, gate_c, inside_c)
    rank = np.full(Hh * Ww, -1, np.int64)
    rank[order] = np.arange(order.size)
    rcv = RT.receivers(F, parent, dom, outl, dyk, dxk)
    unreached = int((dom.ravel() & ~seen).sum())
    print(f"  flood: {order.size:,} px from {int(outl.sum()):,} outlets in {time.time()-t:.0f} s; unreached (sealed) {unreached:,}")

    # ---- 4. reservoirs ------------------------------------------------------------------
    Ff = F.reshape(Hh, Ww)
    dep = land & np.isfinite(Ff) & (Ff > zc + 0.01) & ~interior & ~wall
    lab, ndep = ndimage.label(dep & (lake == 0), np.ones((3, 3), bool))
    # significance floor: small depressions are roughness, not basins
    cnt0 = np.bincount(lab.ravel(), minlength=ndep + 1)
    keep = cnt0 * dyk * dxk >= A_SIG_KM2
    keep[0] = False
    newid = np.zeros(ndep + 1, np.int64)
    newid[keep] = np.arange(1, int(keep.sum()) + 1)
    n_noise = int(ndep - keep[1:].sum())
    lab = newid[lab].astype(np.int64)
    ndep = int(keep.sum())
    lake_res = {}
    for lid in sorted(levels):                             # each ruled lake: its own reservoir
        ndep += 1
        lab[lake == lid] = ndep
        lake_res[lid] = ndep
    print(f"  significance floor {A_SIG_KM2:.0f} km2: {n_noise:,} roughness depressions filled (pass-through); {ndep:,} kept")
    labf = lab.ravel()
    nres = ndep

    # ---- R75-1: seeded meander noise on a SECOND routing copy ------------------------------
    t = time.time()
    km_px = 0.5 * (dyk + dxk)
    zs_ = ndimage.gaussian_filter(np.where(land, zc, 0.0).astype(np.float32), sigma=max(1.0, 15.0 / km_px))
    gy_, gx_ = np.gradient(zs_, dyk, dxk)
    g_ = np.hypot(gy_, gx_)                                     # m/km, regional
    amp = np.minimum(NOISE_C * g_ * NOISE_L_KM, NOISE_CAP_M).astype(np.float32)
    nz = np.zeros((Hh, Ww), np.float32)
    for ok_km, wgt in NOISE_OCT_KM:
        wn = SS.rng(SEED, a.slug, "l8_meander", int(ok_km)).standard_normal((Hh, Ww)).astype(np.float32)
        f_ = ndimage.gaussian_filter(wn, sigma=max(1.0, ok_km / km_px))
        nz += wgt * f_ / max(float(f_.std()), 1e-9)
    excl = (lab > 0) | (lake > 0) | ring_block | port_zone | course_px | interior | wall | lips
    excl = ndimage.binary_dilation(excl, iterations=3)
    mask_n = land & ~excl
    zc_n = zc.copy()
    zc_n[mask_n] += (amp * nz)[mask_n]
    F2, parent2, order_n, seen2 = RT.priority_flood(zc_n, dom, outl, gate_c, inside_c)
    rank = np.full(Hh * Ww, -1, np.int64)
    rank[order_n] = np.arange(order_n.size)
    rcv = RT.receivers(F2, parent2, dom, outl, dyk, dxk)
    if a.slug == "lp":
        # falls: each lip drains to its lowest interior neighbour; wall px drain to their lowest outside neighbour
        zf = zc.ravel()
        for msk, target in ((lips, interior), (wall, dom & ~interior)):
            yy_, xx_ = np.nonzero(msk)
            best = np.full(yy_.size, -1, np.int64); bz = np.full(yy_.size, np.inf)
            for k in range(8):
                ny, nx = yy_ + RT.DY[k], xx_ + RT.DX[k]
                okk = (ny >= 0) & (nx >= 0) & (ny < Hh) & (nx < Ww)
                ny, nx = np.where(okk, ny, 0), np.where(okk, nx, 0)
                j = ny * Ww + nx
                cand = okk & target[ny, nx] & (zf[j] < bz)
                bz = np.where(cand, zf[j], bz); best = np.where(cand, j, best)
            ii = yy_ * Ww + xx_
            rcv[ii[best >= 0]] = best[best >= 0]
        # v14: binding capture -- each falls-course pixel routes to the next along its course
        for e in gr["edges"]:
            if e.get("kind") == "falls":
                cp = raster_course(e["course_yx"], Hh, Ww)
                for (ya, xa), (yb, xb) in zip(cp[:-1], cp[1:]):
                    if land[ya, xa] and not interior[ya, xa]:
                        rcv[ya * Ww + xa] = yb * Ww + xb
        # window terminals are the aquifers (counted apart from salt basins)
        aq_term = interior.ravel() & (rcv == -1)
        rcv[aq_term] = -2
    noise_stats = dict(px_noised=int(mask_n.sum()), amp_p50_m=float(np.median(amp[mask_n])) if mask_n.any() else 0.0,
                       amp_p99_m=float(np.percentile(amp[mask_n], 99)) if mask_n.any() else 0.0,
                       octaves_km=NOISE_OCT_KM, c=NOISE_C, L_km=NOISE_L_KM, cap_m=NOISE_CAP_M, seed=SEED,
                       seed_keys=[a.slug, "l8_meander", "<octave km>"], seed_schema=SS.SEED_SCHEMA)
    print(f"  R75-1 meander noise: {noise_stats['px_noised']:,} px, amplitude p50 {noise_stats['amp_p50_m']:.1f} m / "
          f"p99 {noise_stats['amp_p99_m']:.1f} m; noised flood + receivers in {time.time()-t:.0f} s")
    res_exit = np.full(nres, -1, np.int64)
    res_rule = np.zeros(nres, np.int64)
    res_lakes = [[] for _ in range(nres)]
    # exit = min rank per reservoir (vectorised)
    idx = np.nonzero(labf)[0]
    rk = rank[idx]
    okr = rk >= 0
    idx, rk = idx[okr], rk[okr]
    lr = labf[idx] - 1
    o = np.lexsort((rk, lr))
    first = np.r_[True, lr[o][1:] != lr[o][:-1]]
    res_exit[lr[o][first]] = idx[o][first]
    for lid, r in lake_res.items():
        res_rule[r - 1] = 1
        res_lakes[r - 1].append(lid)
    res_area_px = np.bincount(labf, minlength=nres + 1)[1:]
    # ---- mountain valleys: breach, not fill ------------------------------------------------
    clsP = Pz["cls"]
    is_mtn = np.isin(clsP, MTN_CLS)
    dep_lab = np.where(res_rule[np.maximum(lab - 1, 0)] == 0, lab, 0) * (lab > 0)
    rim = ndimage.binary_dilation(dep_lab > 0, iterations=2) & (dep_lab == 0) & land
    lab_d = ndimage.maximum_filter(dep_lab, size=5)
    rl = lab_d[rim]
    rim_n = np.bincount(rl, minlength=nres + 1)[1:]
    rim_m = np.bincount(rl, weights=is_mtn[rim].astype(float), minlength=nres + 1)[1:]
    fl = dep_lab[dep_lab > 0]
    fl_n = np.bincount(fl, minlength=nres + 1)[1:]
    fl_m = np.bincount(fl, weights=is_mtn[dep_lab > 0].astype(float), minlength=nres + 1)[1:]
    rim_f = rim_m / np.maximum(rim_n, 1)
    fl_f = fl_m / np.maximum(fl_n, 1)
    it_s = max(1, int(round(SURR_KM / (0.5 * (dyk + dxk)))))
    lab_s = ndimage.grey_dilation(dep_lab, size=(2 * it_s + 1, 2 * it_s + 1))
    ring_s = (lab_s > 0) & (dep_lab == 0) & land
    rs = lab_s[ring_s]
    s_n = np.bincount(rs, minlength=nres + 1)[1:]
    s_m = np.bincount(rs, weights=is_mtn[ring_s].astype(float), minlength=nres + 1)[1:]
    surr_f = s_m / np.maximum(s_n, 1)
    res_breach = (res_rule == 0) & ((rim_f >= MTN_FRAC) | (fl_f >= MTN_FRAC) | (surr_f >= SURR_FRAC))
    zmin = np.full(nres + 1, np.inf)
    np.minimum.at(zmin, labf[labf > 0], zc.ravel()[labf > 0])
    tarn_full = (labf > 0) & res_breach[np.maximum(labf - 1, 0)] & (zc.ravel() <= zmin[labf] + TARN_M)
    res_rule[res_breach] = 1                                  # forced through-flow via the pass
    print(f"  mountain valleys BREACHED: {int(res_breach.sum()):,} of {int((res_rule == 1).sum() - len(lake_res)):,} forced; "
          f"valley-lake px {int(tarn_full.sum()):,}")
    print(f"  reservoirs: {nres:,} ({int(res_rule.sum())} holding ruled lakes); "
          f"median {int(np.median(res_area_px)) if nres else 0} px, max {int(res_area_px.max()) if nres else 0} px")

    # ---- 5. forcing on native pixels --------------------------------------------------------
    t = time.time()
    A2, a2m = CL.load("air2d", purpose=a.purpose, freeze_path=FZ,
                      expect_keys=["T_surface_phases", "elev", "land", "lat"])
    PR, prm = CL.load("precip", purpose=a.purpose, freeze_path=FZ,
                      expect_keys=["P_rate_phases", "P_rate_annual", "lat"])
    Tc = A2["T_surface_phases"].astype(np.float32)
    Ec = A2["elev"].astype(np.float64)
    latc = A2["lat"].astype(np.float64)
    Pr = PR["P_rate_phases"].astype(np.float32)
    Pa = PR["P_rate_annual"].astype(np.float64)
    Rc, Cc = Ec.shape
    assert np.all(np.diff(latc) > 0) or np.all(np.diff(latc) < 0)
    Ra_lat = H.toa_phase_mean(latc, S0)
    ly, lx = np.nonzero(land)
    npx = ly.size
    plat, plon = nt.latlon(ly.astype(np.float64), lx.astype(np.float64))
    area = nt.area_km2(ly.astype(np.float64), lx.astype(np.float64))          # km2 per pixel (true cell area)
    if latc[0] < latc[-1]:
        fr = np.interp(plat, latc, np.arange(Rc))
    else:
        fr = np.interp(-plat, -latc, np.arange(Rc))
    fcol = (plon % 360.0) / (360.0 / Cc)
    i0 = np.clip(np.floor(fr).astype(np.int64), 0, Rc - 2); wr = np.clip(fr - i0, 0, 1)
    j0 = np.floor(fcol).astype(np.int64) % Cc; wc = fcol - np.floor(fcol); j1 = (j0 + 1) % Cc
    zp = zc[ly, lx].copy()
    zp[zp > 9e6] = z[ly, lx][zp > 9e6]
    zp = np.where(lake[ly, lx] > 0, zp, z[ly, lx])
    band = np.floor(zp / BAND_M).astype(np.int64)
    bmin = int(band.min()); NB = int(band.max()) - bmin + 1
    in_res = labf[ly * Ww + lx] > 0
    _br = res_breach[np.maximum(labf[ly * Ww + lx] - 1, 0)] & in_res
    in_wat = in_res & (~_br | tarn_full[ly * Ww + lx])        # breached valleys: only the valley lake holds water
    is_lake = lake[ly, lx] > 0
    corners = [(i0, j0, (1 - wr) * (1 - wc)), (i0, j1, (1 - wr) * wc),
               (i0 + 1, j0, wr * (1 - wc)), (i0 + 1, j1, wr * wc)]

    def run_combos(water_mask_px):
        keys = np.concatenate([((ci * Cc + cj) * NB + (band - bmin)) * 2 + water_mask_px.astype(np.int64)
                               for ci, cj, _ in corners])
        uk, inv = np.unique(keys, return_inverse=True)
        wat = (uk % 2).astype(bool)
        b = (uk // 2) % NB + bmin
        cell = (uk // 2) // NB
        ci, cj = cell // Cc, cell % Cc
        zb = (b + 0.5) * BAND_M
        Pmm = (Pr[:, ci, cj].T * H.PHASE_D / 360.0).astype(np.float32).copy()
        Tb = (Tc[:, ci, cj].T - LAPSE * (zb - np.maximum(Ec[ci, cj], 0.0))[:, None]).astype(np.float32).copy()
        Ra = Ra_lat[:, ci].T.astype(np.float32).copy()
        run, aet, pet, swe, gl = H.bucket(Pmm, Tb, Ra, Pa[ci, cj], zb, wat, N_YEARS)
        inv = inv.reshape(4, npx)
        return run, aet, pet, swe, Pmm, inv, uk.size

    runL, aetL, petL, sweL, PmmL, invL, nL = run_combos(np.zeros(npx, bool) | is_lake)
    W4 = np.stack([c[2] for c in corners])                                   # (4, npx)

    def blend(arr, inv):
        outv = np.zeros((npx,) + arr.shape[1:], np.float32)
        for c in range(4):
            outv += (W4[c][:, None] if arr.ndim == 2 else W4[c]) * arr[inv[c]]
        return outv
    run_px = blend(runL, invL)                                               # mm per phase (land or lake)
    P_px = blend(PmmL, invL)
    aet_px = blend(aetL, invL).sum(1); pet_px = blend(petL, invL).sum(1); swe_px = blend(sweL, invL).max(1)
    # open-water evaporation for reservoir pixels (depressions may hold water)
    rp = np.nonzero(in_res)[0]
    runW, aetW, petW, sweW, PmmW, invW, nW = run_combos(np.ones(npx, bool))
    E_w = blend(aetW, invW)                                                  # mm per phase, open water
    print(f"  forcing: {nL:,} land/lake combos + {nW:,} open-water combos for {npx:,} px in {time.time()-t:.0f} s")

    # ---- volumes ---------------------------------------------------------------------------
    m3 = area * 1e3                                                         # mm -> m3 per pixel
    Nf = Hh * Ww
    flat = ly * Ww + lx
    local_ph = np.zeros((Nf, 16), np.float32)
    lp_ph = run_px.copy()
    # reservoir pixels: when holding water they receive full P; loss is open-water E
    lp_ph[in_wat] = P_px[in_wat]
    local_ph[flat] = lp_ph * m3[:, None]
    local_ann = local_ph.sum(1).astype(np.float64)
    res_loss_ph = np.zeros((nres, 16))
    resid_px = labf[flat] - 1
    for k in range(16):
        res_loss_ph[:, k] = np.bincount(resid_px[in_wat], weights=(E_w[in_wat, k] * m3[in_wat]), minlength=nres)[:nres]
    res_loss = res_loss_ph.sum(1)
    res_area_m2 = np.bincount(resid_px[in_wat], weights=area[in_wat] * 1e6, minlength=nres)[:nres].astype(np.float64)
    res_of_exit = np.full(Nf, -1, np.int64)
    ok = res_exit >= 0
    res_of_exit[res_exit[ok]] = np.nonzero(ok)[0]
    # v5: reservoirs are nodes -- every reservoir pixel drains to its exit, only the exit onward
    rpx = np.nonzero(labf > 0)[0]
    ex_of = res_exit[labf[rpx] - 1]
    notex = (rpx != ex_of) & (ex_of >= 0)
    rcv[rpx[notex]] = ex_of[notex]
    print(f"  reservoir nodes: {int(notex.sum()):,} reservoir px re-pointed to their exits")

    # ---- annual decisions (R74-3) ---------------------------------------------------------
    t = time.time()
    order1, acyc1 = RT.kahn_order(rcv, land.ravel())
    acc1, inflow, spills, deficit = RT.accumulate_annual(order1, rcv, local_ann, res_of_exit, res_rule, res_loss)
    endo = np.nonzero(~spills & (res_exit >= 0))[0]
    print(f"  decisions: {int(spills.sum()):,} spill, {endo.size:,} endorheic; ruled-lake deficits {int((deficit > 0).sum())}; acyclic {acyc1}")
    # re-route endorheic interiors; their (land) pixels revert to land runoff
    endo_mask = np.isin(lab, endo + 1)
    nterm = RT.steepest_raw(zc, endo_mask, rcv, dyk, dxk)
    e_in = np.isin(resid_px, endo) & in_wat
    lp2 = run_px.copy()
    lp2[in_wat & ~e_in] = P_px[in_wat & ~e_in]
    local_ph[flat] = lp2 * m3[:, None]
    res_spill = spills.copy()
    res_of_exit2 = res_of_exit.copy()
    res_of_exit2[res_exit[endo]] = -1
    if a.slug == "lp":                                      # v15: binding falls capture, applied LAST
        for e in gr["edges"]:
            if e.get("kind") == "falls":
                cp = raster_course(e["course_yx"], Hh, Ww)
                for (ya, xa), (yb, xb) in zip(cp[:-1], cp[1:]):
                    if land[ya, xa] and not interior[ya, xa]:
                        rcv[ya * Ww + xa] = yb * Ww + xb
    order2, acyc2 = RT.kahn_order(rcv, land.ravel())
    storage_rep = None
    if a.lake_storage:                                      # v16: R81 lever D
        acc, sdiag = RT.accumulate_phases_storage(order2, rcv, local_ph, res_of_exit2, res_loss_ph, res_spill, res_area_m2,
                                                  H.PHASE_D * 86400.0, a.w_coef, RT.C_WEIR, RT.NSUB, RT.MAX_YEARS, RT.TOL)
        rs = np.nonzero(res_spill & (sdiag[:, 0] > 0))[0]
        storage_rep = dict(w_coef=a.w_coef, c_weir=RT.C_WEIR, nsub=RT.NSUB, routed=int(rs.size),
                           years_max=int(sdiag[rs, 0].max()) if rs.size else 0,
                           unconverged=int((sdiag[rs, 0] >= RT.MAX_YEARS).sum()) if rs.size else 0,
                           closure_residual_max=float(np.abs(sdiag[rs, 1]).max()) if rs.size else 0.0,
                           level_range_m_p50=float(np.median(sdiag[rs, 3])) if rs.size else 0.0,
                           level_range_m_max=float(sdiag[rs, 3].max()) if rs.size else 0.0,
                           earth_anchor=RT.earth_anchor_level_pool())
        print(f"  LEVER D: level-pool routed {rs.size:,} spilling reservoirs (w_coef {a.w_coef}); spin-up years max "
              f"{storage_rep['years_max']}, unconverged {storage_rep['unconverged']}; closure residual max "
              f"{storage_rep['closure_residual_max']:.1e}; level range p50 {storage_rep['level_range_m_p50']:.2f} m, "
              f"max {storage_rep['level_range_m_max']:.2f} m")
    else:
        acc = RT.accumulate_phases(order2, rcv, local_ph, res_of_exit2, res_loss_ph, res_spill)
    print(f"  endorheic re-route: {nterm:,} terminal px; phase accumulation in {time.time()-t:.0f} s; acyclic {acyc2}")

    # ---- mass balance ----------------------------------------------------------------------
    tot_in = float(local_ph.sum(dtype=np.float64))
    sea = rcv == -1
    term = rcv == -2
    aq = term & interior.ravel()
    land_f = land.ravel()
    out_sea = float(acc[sea & land_f].sum(dtype=np.float64))
    out_term = float(acc[term & land_f].sum(dtype=np.float64))
    # evaporation at spilling reservoirs (and flagged deficits) = the exact residual
    lost = tot_in - out_sea - out_term
    print(f"  mass: runoff in {tot_in/1e9:,.1f} km3/yr  -> sea {out_sea/1e9:,.1f} + terminal {out_term/1e9:,.1f} "
          f"+ reservoir evaporation {lost/1e9:,.1f} km3/yr")

    # ---- products ---------------------------------------------------------------------------
    sec_year = H.YEAR_ED * 86400.0
    sec_phase = H.PHASE_D * 86400.0
    Qann = (acc.sum(1, dtype=np.float64) / sec_year).astype(np.float32)
    dest = RT.destinations(order2, rcv, sea)
    dest_kind = np.zeros(Nf, np.uint8)
    dk = np.where(rcv[dest[flat]] == -1, 1, np.where(interior.ravel()[dest[flat]], 3, 2))   # 3 = drains to a Riftlands aquifer
    dest_kind[flat] = dk
    endo_area = float(area[dk == 2].sum())
    if rift_info is not None:
        sysacc = {}
        aqi = np.nonzero(aq)[0]
        wsy = win_sys.ravel()
        acc_ann_aq = acc[aqi].sum(1, dtype=np.float64)
        for si, sname in enumerate(R80_SYSTEMS, 1):
            m_ = wsy[aqi] == si
            sysacc[sname] = round(float(acc_ann_aq[m_].sum()) / 1e9, 2)
        stray = round(float(acc_ann_aq[wsy[aqi] == 0].sum()) / 1e9, 3)
        falls = []
        lip_lab2, nl2 = ndimage.label(lips, np.ones((3, 3), bool))
        sec_y = H.YEAR_ED * 86400.0
        for li in range(1, nl2 + 1):
            pix = np.nonzero((lip_lab2 == li).ravel())[0]
            q = float(acc[pix].sum(1, dtype=np.float64).max()) / sec_y
            py_, px_ = pix[0] // Ww, pix[0] % Ww
            la_, lo_ = nt.latlon(float(py_), float(px_))
            near_ = ndimage.distance_transform_edt(~(lip_lab2 == li)) < 60
            drop = float(z[near_ & ~interior].max() - np.percentile(z[interior & near_], 5)) if (interior & near_).any() else None
            falls.append(dict(lip=li, px=int(pix.size), q_m3s=round(q, 1), lat=round(float(la_), 2), lon=round(float(lo_), 2),
                              drop_m=round(drop, 0) if drop is not None else None))
        for f_ in falls_info:                                # v15: discharge per site (course entry into the interior)
            if "crest_yx" in f_ and "capture_yx" in f_:
                e_ = next(e for e in gr["edges"] if e.get("kind") == "falls" and e["src"] == f"capture:{f_['site']}")
                cp = raster_course(e_["course_yx"], Hh, Ww)
                q_ = [float(acc[yy_ * Ww + xx_].sum(dtype=np.float64)) / sec_y for (yy_, xx_) in cp if land[yy_, xx_] and not interior[yy_, xx_]]
                f_["falls_q_m3s"] = round(max(q_) if q_ else 0.0, 1)
        falls.sort(key=lambda f_: -f_["q_m3s"])
        rift_info.update(aquifer_export_km3_yr=sysacc, aquifer_unassigned_km3_yr=stray, falls=falls,
                         interior_area_km2=round(float(area[interior[ly, lx]].sum())))
        print(f"  R80 aquifer export (km3/yr): {sysacc} (unassigned {stray}); falls: " +
              "; ".join(f"site {f_['site']}: {f_.get('falls_q_m3s')} m3/s, drop {f_.get('drop_crest_to_floor_m')} m" for f_ in falls_info))
    land_area = float(area[~is_lake].sum())
    river = (Qann >= RIVER_Q) & land_f
    so = RT.strahler(order2, rcv, river)
    rclass = np.zeros(Nf, np.uint8)
    for c, th in enumerate(CLASSES, 1):
        rclass[Qann >= th] = c
    rclass[~land_f] = 0
    # terminal lakes by hypsometry per endorheic reservoir
    tlake = np.zeros(Nf, bool)
    lab_sorted = np.argsort(labf, kind="stable")
    lab_start = np.searchsorted(labf[lab_sorted], np.arange(nres + 2))
    for r_ in endo:
        pix = lab_sorted[lab_start[r_ + 1]:lab_start[r_ + 2]]
        loc = np.searchsorted(flat, pix)
        e_rate = (E_w[loc].sum(1) - P_px[loc].sum(1))                      # mm/yr net loss
        e_rate = np.maximum(e_rate, 1e-3)
        o_ = np.argsort(zc.ravel()[pix])
        vol = inflow[r_]
        cum = np.cumsum((e_rate[o_] * m3[loc][o_]))
        nlk = int(np.searchsorted(cum, vol))
        tlake[pix[o_[:nlk]]] = True
    # ---- R15-6 Riftlands aquifer rule ----------------------------------------------------------
    aquifer = []
    hj = SG.elev_path(a.slug).with_suffix(".json")
    craters = json.loads(hj.read_text(encoding="utf-8")).get("craters", []) if hj.exists() else []
    if craters and endo.size:
        cm = np.zeros(Nf, bool)
        for c_ in craters:
            wy0, wx0, wy1, wx1 = c_["window"]
            blk = np.zeros((Hh, Ww), bool); blk[wy0:wy1 + 1, wx0:wx1 + 1] = True
            cm |= blk.ravel()
        for r_ in endo:
            pix = lab_sorted[lab_start[r_ + 1]:lab_start[r_ + 2]]
            if cm[pix].any():
                tlake[pix] = False                               # no evaporative terminal lake: aquifer-drained
                names_ = [c_["name"] for c_ in craters if cm[pix].any()]
                aquifer.append(dict(reservoir=int(r_ + 1), inflow_km3_yr=round(float(inflow[r_]) / 1e9, 3),
                                    px=int(pix.size), rule="R15-6: drains to the underground aquifers via the Sil canyons (low salinity)"))
        if aquifer:
            print(f"  R15-6 aquifer-drained rift basins: {len(aquifer)}; export {sum(x['inflow_km3_yr'] for x in aquifer):.2f} km3/yr")
    mouths = np.nonzero(sea & land_f & (Qann >= RIVER_Q))[0]
    top = mouths[np.argsort(-Qann[mouths])][:25]
    my, mx = top // Ww, top % Ww
    mlat, mlon = nt.latlon(my.astype(float), mx.astype(float))
    rivers = [dict(q_m3s=round(float(Qann[i]), 1), lat=round(float(la_), 2), lon=round(float(lo_), 2), yx=[int(y_), int(x_)],
                   q_min_phase=round(float(acc[i].min() / sec_phase), 1), q_max_phase=round(float(acc[i].max() / sec_phase), 1))
              for i, la_, lo_, y_, x_ in zip(top, mlat, mlon, my, mx)]
    lakes_tab = []
    for r_ in range(nres):
        if res_lakes[r_]:
            lakes_tab.append(dict(lakes=res_lakes[r_], exit_yx=[int(res_exit[r_] // Ww), int(res_exit[r_] % Ww)],
                                  inflow_km3=round(float(inflow[r_]) / 1e9, 2), evap_km3=round(float(res_loss[r_]) / 1e9, 2),
                                  outflow_m3s=round(max(float(inflow[r_] - res_loss[r_]), 0) / sec_year, 1),
                                  deficit_km3=round(float(deficit[r_]) / 1e9, 3),
                                  author_sustained=AUTHOR_SUSTAINED.get((a.slug, res_lakes[r_][0])) if deficit[r_] > 0 else None,
                                  FLAG=bool(deficit[r_] > 0) and (a.slug, res_lakes[r_][0]) not in AUTHOR_SUSTAINED))
    dep_sizes = res_area_px[res_rule == 0]
    print(f"\n  rivers (>= {RIVER_Q} m3/s) px {int(river.sum()):,}; max Strahler {int(so.max())}; "
          f"largest mouth {rivers[0]['q_m3s'] if rivers else 0:,.0f} m3/s")
    for r in rivers[:10]:
        print(f"    mouth {r['lat']:>7.2f} {r['lon']:>7.2f}: Q {r['q_m3s']:>10,.1f} m3/s  (phase min {r['q_min_phase']:,.1f} / max {r['q_max_phase']:,.1f})")
    print(f"  ENDORHEIC (water-balance, R74-3): {100*endo_area/land_area:.1f}% of land area; "
          f"{int(tlake.sum()):,} terminal-lake px; depressions {int((res_rule==0).sum()):,} "
          f"(p50 {int(np.median(dep_sizes)) if dep_sizes.size else 0} px)")
    for lt in lakes_tab:
        print(f"    ruled lake {lt['lakes']}: inflow {lt['inflow_km3']} km3/yr, evap {lt['evap_km3']}, "
              f"outflow {lt['outflow_m3s']} m3/s{'  ** DEFICIT FLAG **' if lt['FLAG'] else ''}"
              f"{('  [author-sustained inflow ' + str(lt['deficit_km3']) + ' km3/yr: ' + lt['author_sustained'] + ']') if lt['author_sustained'] else ''}")
    # reach sinuosity along the 10 largest rivers (100-km reaches, main stem = max-Q donor)
    qd = Qann.astype(np.float64)
    donors = np.nonzero(land_f & (rcv >= 0))[0]
    donors = donors[np.argsort(qd[donors], kind="stable")]
    best = np.full(Nf, -1, np.int64)
    best[rcv[donors]] = donors
    sins = []
    for m_ in top[:10]:
        path = [int(m_)]
        while best[path[-1]] >= 0 and len(path) < 200000 and qd[best[path[-1]]] >= RIVER_Q:
            path.append(int(best[path[-1]]))
        py_, px_ = np.array(path) // Ww, np.array(path) % Ww
        stepk = np.hypot(np.diff(py_) * dyk, np.diff(px_) * dxk)
        cum = np.r_[0, np.cumsum(stepk)]
        k0 = 0
        while k0 < len(cum) - 1:
            k1 = int(np.searchsorted(cum, cum[k0] + 100.0))
            if k1 >= len(cum):
                break
            chord = np.hypot((py_[k1] - py_[k0]) * dyk, (px_[k1] - px_[k0]) * dxk)
            if chord > 1.0:
                sins.append((cum[k1] - cum[k0]) / chord)
            k0 = k1
    sin_stats = dict(reaches=len(sins), p25=float(np.percentile(sins, 25)) if sins else None,
                     p50=float(np.median(sins)) if sins else None, p75=float(np.percentile(sins, 75)) if sins else None,
                     target="R26 ~1.15-1.24")
    if sins:
        print(f"  main-stem reach sinuosity (100 km, 10 largest rivers): p25 {sin_stats['p25']:.3f}  p50 {sin_stats['p50']:.3f}  "
              f"p75 {sin_stats['p75']:.3f}  ({len(sins)} reaches; R26 target ~1.15-1.24)")
    runoff_mm_yr = run_px.sum(1)
    Pyr = P_px.sum(1)
    lm = ~is_lake
    rr = float((runoff_mm_yr[lm] * area[lm]).sum() / (Pyr[lm] * area[lm]).sum())
    print(f"  sheet land: P {float((Pyr[lm]*area[lm]).sum()/area[lm].sum()):.0f} mm/yr, runoff ratio {rr:.3f}")

    def full(v, dt=np.float32):
        g = np.zeros(Nf, dt); g[flat] = v
        return g.reshape(Hh, Ww)
    rv = np.nonzero(river)[0]
    np.savez_compressed(out_npz, Q_ann_m3s=Qann.reshape(Hh, Ww), runoff_mm_yr=full(runoff_mm_yr), P_mm_yr=full(Pyr),
                        aet_mm_yr=full(aet_px), pet_mm_yr=full(pet_px), swe_peak_mm=full(swe_px),
                        rcv=rcv.astype(np.int64), dest_kind=dest_kind.reshape(Hh, Ww), reservoir=lab.astype(np.int32),
                        strahler=so.reshape(Hh, Ww), river_class=rclass.reshape(Hh, Ww), terminal_lake=tlake.reshape(Hh, Ww),
                        river_idx=rv.astype(np.int64), river_Q_phase_m3s=(acc[rv] / sec_phase).astype(np.float32),
                        F_filled=Ff.astype(np.float32), valley_lake=tarn_full.reshape(Hh, Ww),
                        breached=(res_breach[np.maximum(lab - 1, 0)] & (lab > 0)))
    rep = dict(producer=Path(__file__).name, date=str(date.today()), slug=a.slug, tag=a.tag, lake_storage=storage_rep,
               authority="R74-1 (native routing), R74-2 (kernel), R74-3 (closed basins by balance), R12/R35-5 (lakes/ports)",
               inputs=dict(heights=str(SG.elev_path(a.slug).relative_to(PROJECT)), graph=str(SG.graph_path(a.slug).relative_to(PROJECT)),
                           partition=str(SG.partition_path(a.slug).relative_to(PROJECT)), air2d=a2m, precip=prm,
                           hydro_kernel="cearoi_hydro_v2", router="cearoi_route_v1"),
               params=dict(H.PARAMS, lapse=LAPSE, band_m=BAND_M, n_years=N_YEARS, river_q=RIVER_Q, classes=CLASSES),
               conditioning=dict(burned=burned, ring_px_gated_one_way=int(ring_block.sum()), ported_lakes=sorted(ported),
                                 significance_floor_km2=A_SIG_KM2, roughness_depressions_filled=n_noise),
               checks=dict(acyclic=bool(acyc1 and acyc2), unreached_px=unreached,
                           mass_km3=dict(runoff_in=tot_in / 1e9, sea=out_sea / 1e9, terminal=out_term / 1e9,
                                         reservoir_evap=lost / 1e9)),
               land=dict(area_km2=land_area, runoff_ratio=rr, endorheic_pct=100 * endo_area / land_area),
               reservoirs=dict(n=nres, ruled=int(res_rule.sum()), spill=int(spills.sum()), endorheic=int(endo.size),
                               terminal_px=int(nterm), terminal_lake_px=int(tlake.sum())),
               ruled_lakes=lakes_tab, rivers_top=rivers, meander_noise=noise_stats, sinuosity=sin_stats,
               riftlands_aquifer=aquifer, riftlands_r80=rift_info, riftlands_falls_r80_3=falls_info,
               mountain_breach=dict(rule="author on p6 plate; rim or floor >= 50% mountain classes", mtn_classes=MTN_CLS,
                                    frac=MTN_FRAC, tarn_m=TARN_M, surround_km=SURR_KM, surround_frac=SURR_FRAC,
                                    breached=int(res_breach.sum()),
                                    valley_lake_px=int(tarn_full.sum())),
               runtime_s=round(time.time() - T0))
    (GEN / f"{a.slug}_l8_report.json").write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    print(f"\nwrote {GEN.name}/{out_npz.name} in {time.time()-T0:.0f} s")


if __name__ == "__main__":
    main()
