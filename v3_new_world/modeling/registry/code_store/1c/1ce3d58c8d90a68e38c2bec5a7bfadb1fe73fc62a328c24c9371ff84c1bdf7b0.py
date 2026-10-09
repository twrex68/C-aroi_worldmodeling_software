#!/usr/bin/env python3
"""
l3_shoreline_feather_v4.py -- v3 + the PERCHED-LAKE hold: land within the band of a lake whose height is
<= that lake's level is held, dilated by the R12 seal + 1 px, so no lake grows toward land below its level
(v3 unsealed two perched Karas Guran lakes). Where that mask is empty v4 == v3.

l3_shoreline_feather_v3.py -- v2 on core v3 (hold taper T = max(A_peak, 3 px); shoreline attenuation
reported).

l3_shoreline_feather_v2.py -- v1 on core v2 (octave floor 4 px, repair hold R_thin) with
SELF-SIMILAR candidates: lam_max = 40 km x mult, so every amplitude has the same shape (v1 held lam_max at
40 km: at 2x the fine octaves dominated and read as sawtooth).

l3_shoreline_feather_v1.py -- Stage G of the terrain-detail architecture (R84-3, R84-4, R85-3): feather every
drawn shoreline of one native sheet -- sea coasts AND lake shores -- with a seeded, mean-zero, multi-octave
deformation below the drawn pen width. Core: cearoi_shore_feather_v1 (fixtures: test_cearoi_shore_feather_v1).

    python l3_shoreline_feather_v1.py --slug lp --mult 1.0 --out <new generation dir>

Amplitude: A_rms = mult x 0.25 world cell (0.25 x 8.060 km = 2.015 km), A_peak = 2 A_rms (architecture §G:
"0.25 world cell (~2 km) RMS, <= 4 km peak"; the pilot shows mult 0.5 / 1 / 2 for the author's pick).
Spectrum: octaves 40 km down to 2 px, weight (lam/40 km)^0.55 (the R78 rim spectrum).

Held bit-exact (with a smooth taper outside): fjords (R13), channels and their mouths, the drainage graph's
ports and every edge course (incl. the Carrand falls, R77-1), authored passes / corridors / valleys, the
Riftlands (class 10, the R78-2 rim band) and the Sil crater windows, the R23-3 cliff arcs (v13 aux), and a
200-km disc about the Minith throat (R42-1) where it lies within reach of the sheet. The core additionally
holds thin land/water (isthmuses, straits, small islands) and the land between different water bodies
(lakes never approach the sea or each other), and gates the topology (no pond, islet, split, merge or erasure).

Applied to the sheet: new water takes the nearest original water pixel's class / lake id / surface height
(the sea 0, a lake its level); new land takes the nearest original land pixel's class / height / valley /
corridor ids. Everything outside the changed pixels is bit-identical.

Outputs (in --out): <slug>_partition.npz (+ .json meta), <slug>_elev_feathered.npy, report.json (the per-body
area ledger, island counts per lake, compactness, ring seals, lake-sea gaps, gates, seeds), the diff plate.
Exit 2 if any gate is red (the integrator sets the folder aside as _FAILED_aN).
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_render_v1 as RD
import cearoi_seeds_v1 as SS
import cearoi_sheet_geom_v2 as SG
import cearoi_shore_feather_v3 as SF

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SEED = 20260918
WORLD_CELL_KM = 360.0 / 8192 * 183.416           # the 8192-frame cell at the equator (constants: 183.416 km/deg)
LAM_MAX_KM = 40.0
THROAT_WORLD_RC = (2177.0, 1370.0)               # R16 / marine proof P1: (row, col) on the 8192x3848 world frame
THROAT_HOLD_KM = 200.0
HOLD_MARGIN_PX = 3
V13_AUX = {"lp": RF / "heights_v13_20260920_v3/lp_elev_v13_aux.npz"}
WIN = 360


def v13_aux_path(slug):
    if slug in V13_AUX:
        return V13_AUX[slug]
    cands = sorted(RF.glob(f"heights_v13_*/{slug}_elev_v13_aux.npz"))
    return cands[-1] if cands else None


def throat_px(slug, shape):
    """Sheet (y, x) of the Minith throat (may lie off the sheet) via the affine forward map, or None."""
    if slug == "polnaria":
        return None
    nt = SG.sheet_geom(slug).nt
    f = nt.world_shape[1] / 8192.0
    ty, tx = THROAT_WORLD_RC[0] * f, THROAT_WORLD_RC[1] * f
    o = np.array(nt.world_yx(0.0, 0.0)); ey = np.array(nt.world_yx(1.0, 0.0)) - o; ex = np.array(nt.world_yx(0.0, 1.0)) - o
    J = np.array([[ey[0], ex[0]], [ey[1], ex[1]]])
    yx = np.linalg.solve(J, np.array([ty, tx]) - o)
    return float(yx[0]), float(yx[1])


def dilate_px(mask, r):
    return ndimage.distance_transform_edt(~mask) <= r if mask.any() else mask


def window_sums(mask, win, stride):
    S = np.pad(mask.astype(np.int64), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    H, W = mask.shape
    ys = np.arange(0, max(H - win, 0) + 1, stride); xs = np.arange(0, max(W - win, 0) + 1, stride)
    Y, X = np.meshgrid(ys, xs, indexing="ij")
    return Y, X, S[Y + win, X + win] - S[Y, X + win] - S[Y + win, X] + S[Y, X]


def pick_sites(cls, lake_id, throat, H, W):
    sea = (cls == 0) | (cls == 1)
    coast = sea & ~ndimage.binary_erosion(sea, SF.S8) & (np.arange(H)[:, None] > 0)
    sites = []
    lk = lake_id == 1
    if lk.any():
        shore = lk & ~ndimage.binary_erosion(lk, SF.S8)
        Y, X, s = window_sums(shore, WIN, 40)
        i = np.unravel_index(s.argmax(), s.shape)
        sites.append(("carrand_busiest_shore", int(Y[i]), int(X[i])))
    top = coast.copy(); top[int(0.35 * H):] = False
    Y, X, s = window_sums(top, WIN, 40)
    i = np.unravel_index(s.argmax(), s.shape)
    sites.append(("north_fjordland_coast", int(Y[i]), int(X[i])))
    fy, fx = int(Y[i]), int(X[i])
    Y, X, s = window_sums(coast, WIN, 40)
    s = np.where((np.abs(Y - fy) < WIN) & (np.abs(X - fx) < WIN), -1, s)
    i = np.unravel_index(s.argmax(), s.shape)
    sites.append(("busiest_coast", int(Y[i]), int(X[i])))
    if throat is not None:
        ty, tx = throat
        sites.append(("minith_throat", int(np.clip(ty - WIN / 2, 0, H - WIN)), int(np.clip(tx - WIN / 2, 0, W - WIN))))
    lk2 = lake_id == 2
    if lk2.any():
        ys, xs = np.nonzero(lk2)
        sites.append(("lake_2", int(np.clip(ys.mean() - WIN / 2, 0, H - WIN)), int(np.clip(xs.mean() - WIN / 2, 0, W - WIN))))
    return sites


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--mult", type=float, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    slug, out = a.slug, Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists (generations are immutable)")
    ppath, hpath, gpath = SG.partition_path(slug), SG.elev_path(slug), SG.graph_path(slug)
    P = dict(np.load(ppath))
    cls, lake_id = P["cls"], P["lake_id"]
    z = np.load(hpath)
    H, W = cls.shape
    dy, dx = SG.sheet_geom(slug).mean_step_km()
    px = 0.5 * (dy + dx)
    a_rms = a.mult * 0.25 * WORLD_CELL_KM
    a_peak = 2.0 * a_rms
    print(f"{slug}: {H}x{W}, step {dy:.3f}/{dx:.3f} km; mult {a.mult}: A_rms {a_rms:.3f} km ({a_rms/px:.2f} px), "
          f"A_peak {a_peak:.3f} km")

    # ---- bodies: sea components (8-conn) then lakes
    sea = (cls == 0) | (cls == 1)
    sea_lab, n_sea = ndimage.label(sea, SF.S8)
    body = sea_lab.astype(np.int32)
    lake_ids = [int(k) for k in np.unique(lake_id) if k > 0]
    body[lake_id > 0] = n_sea + lake_id[lake_id > 0].astype(np.int32)
    assert not ((lake_id > 0) & sea).any()

    # ---- the caller's holds (protected features)
    prot = {}
    prot["fjord"] = cls == 1
    prot["channel"] = cls == 3
    prot["pass_valley_corridor"] = np.isin(cls, (7, 8, 9))
    prot["riftlands"] = cls == 10
    aux_p = v13_aux_path(slug)
    if aux_p is not None:
        aux = np.load(aux_p)
        prot["cliff_arcs"] = aux["cliff_arcs"].astype(bool)
    craters = []
    hj = hpath.with_suffix(".json")
    if hj.exists():
        craters = json.loads(hj.read_text(encoding="utf-8")).get("craters", [])
    cm = np.zeros((H, W), bool)
    for c_ in craters:
        y0, x0, y1, x1 = c_["window"]
        cm[y0:y1 + 1, x0:x1 + 1] = True
    prot["crater_windows"] = cm
    G = json.loads(gpath.read_text(encoding="utf-8")) if gpath.exists() else {"ports": [], "edges": []}
    pm = np.zeros((H, W), bool)
    for p_ in G.get("ports", []):
        yy, xx = p_["yx"]
        pm[max(0, yy - 8):yy + 9, max(0, xx - 8):xx + 9] = True
    em = np.zeros((H, W), bool)
    for e_ in G.get("edges", []):
        for yy, xx in e_.get("course_yx", []):
            iy, ix = int(round(yy)), int(round(xx))
            if 0 <= iy < H and 0 <= ix < W:
                em[iy, ix] = True
    prot["ports"] = pm
    prot["edge_courses"] = dilate_px(em, 4)
    throat = throat_px(slug, (H, W))
    tm = np.zeros((H, W), bool)
    if throat is not None:
        Yg, Xg = np.ogrid[0:H, 0:W]
        tm = np.hypot((Yg - throat[0]) * dy, (Xg - throat[1]) * dx) <= THROAT_HOLD_KM
    prot["minith_throat_disc"] = tm
    hold = np.zeros((H, W), bool)
    for k, m in prot.items():
        hold |= m
    hold = dilate_px(hold, HOLD_MARGIN_PX)
    # perched-lake hold (v4): land near lake k no higher than its level, dilated by the seal (3 px) + 1
    low = np.zeros((H, W), bool)
    band_px = int(np.ceil((a_peak * 1.25 + px) / min(dy, dx))) + 4
    for k_ in [int(v) for v in np.unique(lake_id) if v > 0]:
        mk = lake_id == k_
        ys_, xs_ = np.nonzero(mk)
        s_ = (slice(max(0, ys_.min() - band_px), ys_.max() + band_px + 1), slice(max(0, xs_.min() - band_px), xs_.max() + band_px + 1))
        lvl_ = float(np.unique(z[s_][mk[s_]])[0])
        near_ = ndimage.distance_transform_edt(~mk[s_]) <= band_px
        low[s_] |= near_ & ~mk[s_] & ~np.isin(cls[s_], (0, 1, 3)) & (lake_id[s_] == 0) & (z[s_] <= lvl_)
    low_h = dilate_px(low, 4)
    prot['perched_lake_low_land'] = low
    hold |= low_h
    print("holds:", {k: int(v.sum()) for k, v in prot.items()}, "dilated total", int(hold.sum()))

    # ---- noise + feather
    noise, lams = SF.octave_noise((H, W), (dy, dx), LAM_MAX_KM * a.mult,
                                  lambda lam: SS.rng(SEED, slug, "shore_feather_v3", int(round(lam * 1000))))
    new_body, frep = SF.feather(body, hold, noise, (dy, dx), a_rms, a_peak)
    del noise

    # ---- apply to the partition and heights
    water0 = body > 0
    water1 = new_body > 0
    gained_land = water0 & ~water1
    lost_land = ~water0 & water1
    _, iL = ndimage.distance_transform_edt(water0, return_indices=True)
    gy, gx = np.nonzero(gained_land)
    sy, sx = iL[0][gy, gx], iL[1][gy, gx]
    del iL
    _, iW = ndimage.distance_transform_edt(~water0, return_indices=True)
    ly, lx = np.nonzero(lost_land)
    wy, wx = iW[0][ly, lx], iW[1][ly, lx]
    del iW
    cls1, lid1, z1 = cls.copy(), lake_id.copy(), z.copy()
    vid1, cid1 = P["valley_id"].copy(), P["corridor_id"].copy()
    cls1[gy, gx] = cls[sy, sx]; z1[gy, gx] = z[sy, sx]; lid1[gy, gx] = 0
    vid1[gy, gx] = P["valley_id"][sy, sx]; cid1[gy, gx] = P["corridor_id"][sy, sx]
    cls1[ly, lx] = cls[wy, wx]; z1[ly, lx] = z[wy, wx]; lid1[ly, lx] = lake_id[wy, wx]
    vid1[ly, lx] = 0; cid1[ly, lx] = 0
    land1 = ~np.isin(cls1, (0, 1))
    # the body a new water pixel joined must agree with the nearest-water copy
    nb_chk = np.where(lid1 > 0, n_sea + lid1.astype(np.int32), 0)
    assert np.array_equal(nb_chk[lid1 > 0], new_body[lid1 > 0]), "lake id disagreement"

    # ---- ledger and gates
    changed = (cls1 != cls) | (z1 != z) | (lid1 != lake_id)
    gates = {}
    gates["topology_ok"] = bool(frep["topology_ok"])
    bodies = []
    for b_ in range(1, n_sea + 1 + (max(lake_ids) if lake_ids else 0)):
        a0, a1 = int((body == b_).sum()), int((new_body == b_).sum())
        if a0 == 0:
            continue
        kind = "sea" if b_ <= n_sea else "lake"
        bodies.append(dict(body=b_, kind=kind, lake_id=(b_ - n_sea) if kind == "lake" else None, px0=a0, px1=a1,
                           d_px=a1 - a0, d_pct=round(100.0 * (a1 - a0) / a0, 4)))
    bad_area = [b for b in bodies if abs(b["d_px"]) > max(0.005 * b["px0"], 2)]
    l0, n0 = ndimage.label(~water0, SF.S8)
    l1, n1 = ndimage.label(~water1, SF.S8)
    la0 = np.bincount(l0.ravel())[1:]
    # land components matched by overlap (topology gate guarantees 1:1)
    pairs = np.unique(l0[(l0 > 0) & (l1 > 0)].astype(np.int64) * (n1 + 1) + l1[(l0 > 0) & (l1 > 0)])
    m01 = dict(zip((pairs // (n1 + 1)).tolist(), (pairs % (n1 + 1)).tolist()))
    la1 = np.bincount(l1.ravel(), minlength=n1 + 1)
    land_led = []
    for i in range(1, n0 + 1):
        p0 = int(la0[i - 1]); p1 = int(la1[m01[i]]) if i in m01 else 0
        land_led.append((i, p0, p1))
    bad_land = [(i, p0, p1) for i, p0, p1 in land_led if abs(p1 - p0) > max(0.005 * p0, 2)]
    del l0, l1
    gates["area_per_water_body"] = not bad_area
    gates["area_per_land_component"] = not bad_land
    gates["land_components_count"] = bool(n0 == n1)
    sea1 = np.isin(cls1, (0, 1))
    gates["lake_sea_contact_zero"] = not bool((ndimage.binary_dilation(sea1, SF.S8) & (lid1 > 0)).any())
    prot_ok = {k: bool(np.array_equal(cls1[m], cls[m]) and np.array_equal(z1[m], z[m])) for k, m in prot.items()}
    gates["protected_bit_exact"] = all(prot_ok.values())
    lakes = []
    d_sea0 = ndimage.distance_transform_edt(~sea, sampling=(dy, dx))
    d_sea1 = ndimage.distance_transform_edt(~sea1, sampling=(dy, dx))
    names = {int(b["lake_id"]): b.get("name", "") for b in json.loads(str(P["_meta"])).get("lake_bodies", [])}
    for k in lake_ids:
        m0, m1 = lake_id == k, lid1 == k
        lvl = float(np.unique(z[m0])[0])
        r0 = ndimage.binary_dilation(m0, SF.S8, 3) & ~m0 & ~np.isin(cls, (0, 1))
        r1 = ndimage.binary_dilation(m1, SF.S8, 3) & ~m1 & ~sea1
        i0, i1 = SF.enclosed_islands(m0), SF.enclosed_islands(m1)
        lakes.append(dict(lake_id=k, name=names.get(k, ""), level_m=round(lvl, 2), px0=int(m0.sum()), px1=int(m1.sum()),
                          islands0=len(i0), islands1=len(i1), island_px0=i0[:20], island_px1=i1[:20],
                          compactness0=round(SF.compactness(m0), 4), compactness1=round(SF.compactness(m1), 4),
                          perimeter_px0=SF.perimeter_px(m0), perimeter_px1=SF.perimeter_px(m1),
                          ring_min_m0=round(float(z[r0].min()), 2), ring_min_m1=round(float(z1[r1].min()), 2),
                          sea_gap_km0=round(float(d_sea0[m0].min()), 2), sea_gap_km1=round(float(d_sea1[m1].min()), 2)))
    del d_sea0, d_sea1
    gates["islands_per_lake_unchanged"] = all(l_["islands0"] == l_["islands1"] for l_ in lakes)
    gates["rings_sealed"] = all(l_["ring_min_m1"] > l_["level_m"] for l_ in lakes if l_["ring_min_m0"] > l_["level_m"])
    # a gap under the core's held gap width never narrows; a wider one never falls below that width
    g_hold = float(frep.get("gap_km", 0.0))
    gates["lake_sea_gap_held"] = all(l_["sea_gap_km1"] >= min(l_["sea_gap_km0"], g_hold) - 1e-6 for l_ in lakes)
    coast0 = sea & ~ndimage.binary_erosion(sea, SF.S8)
    coast1 = sea1 & ~ndimage.binary_erosion(sea1, SF.S8)
    mtn = np.isin(cls, (4, 5, 6))
    summary = dict(changed_px=int(changed.sum()), gained_land_px=int(gy.size), lost_land_px=int(ly.size),
                   mountain_class_px_changed=int((changed & mtn).sum()),
                   sea_coast_px0=int(coast0.sum()), sea_coast_px1=int(coast1.sum()),
                   sea_perimeter_px0=SF.perimeter_px(sea), sea_perimeter_px1=SF.perimeter_px(sea1),
                   land_components=int(n0), shore_px_held_frac=round(float((hold & coast0).sum() / max(1, coast0.sum())), 4))
    all_green = all(gates.values())
    print("gates:", gates)

    # ---- write
    out.mkdir(parents=True)
    Pm = json.loads(str(P["_meta"]))
    Pm.update(producer=Path(__file__).name, generation=out.name, date=str(date.today()),
              derived_from=str(ppath.relative_to(RF)),
              authority="R84-3/R84-4 (feather lakes and coasts; drawn islands kept, none invented); R85-3 (Stage G pilot)",
              change=f"shorelines feathered (Stage G, mult {a.mult}); every other pixel identical")
    Pm["class_px"] = {n_: int((cls1 == i).sum()) for i, n_ in enumerate(
        ["ocean", "fjord", "lake", "channel", "range", "lone", "hill", "pass_authored", "valley", "pass_corridor",
         "rift", "margin", "plain"])}
    for lb_ in Pm.get("lake_bodies", []):
        lb_["pixels"] = int((lid1 == lb_["lake_id"]).sum())
    P.update(cls=cls1, lake_id=lid1, land_final=land1, valley_id=vid1, corridor_id=cid1, _meta=np.array(json.dumps(Pm)))
    np.savez_compressed(out / f"{slug}_partition.npz", **P)
    (out / f"{slug}_partition.json").write_text(json.dumps(Pm, indent=1), encoding="utf-8")
    np.save(out / f"{slug}_elev_feathered.npy", z1)
    sites = pick_sites(cls, lake_id, throat, H, W)
    rep = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()),
               authority="R84-3, R84-4, R85-3 (Stage G pilot: amplitude candidates for the author's pick)",
               inputs=dict(partition=str(ppath.relative_to(RF)), heights=str(hpath.relative_to(RF)),
                           graph=str(gpath.relative_to(RF)) if gpath.exists() else None,
                           v13_aux=str(aux_p.relative_to(RF)) if aux_p else None),
               amplitude=dict(mult=a.mult, world_cell_km=round(WORLD_CELL_KM, 4), a_rms_km=round(a_rms, 4),
                              a_peak_km=round(a_peak, 4), a_rms_px=round(a_rms / px, 3), lam_km=[round(l_, 3) for l_ in lams],
                              spec_exp=SF.SPEC_EXP, lam_max_km=round(LAM_MAX_KM * a.mult, 3), lam_min_px=SF.LAM_MIN_PX),
               seeds=dict(project_seed=SEED, seed_schema=SS.SEED_SCHEMA, keys=[slug, "shore_feather_v3", "<lam m>"],
                          realized={str(int(round(l_ * 1000))): SS.feature_seed(SEED, slug, "shore_feather_v3", int(round(l_ * 1000)))
                                    for l_ in lams}),
               throat_px=[round(throat[0], 1), round(throat[1], 1)] if throat else None,
               holds_px={k: int(v.sum()) for k, v in prot.items()}, hold_dilated_px=int(hold.sum()),
               feather=frep, protected_bit_exact=prot_ok, summary=summary, lakes=lakes,
               water_bodies=[b for b in bodies if b["px0"] >= 400 or b["kind"] == "lake"],
               water_bodies_small_count=sum(1 for b in bodies if b["px0"] < 400 and b["kind"] == "sea"),
               land_components=dict(n=len(land_led), largest=[dict(comp=i, px0=p0, px1=p1) for i, p0, p1 in
                                                               sorted(land_led, key=lambda t: -t[1])[:30]],
                                    max_abs_d_pct_ge_400px=round(max([abs(p1 - p0) / p0 * 100 for _, p0, p1 in land_led if p0 >= 400] or [0]), 4)),
               bad_area=bad_area[:50], bad_land=bad_land[:50], sites=sites, gates=gates, all_green=all_green)
    (out / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")

    # ---- diff plate: original | feathered | changes (green = new land, red = new water, grey = held)
    rows = []
    for name, y0, x0 in sites:
        sl = (slice(y0, y0 + WIN), slice(x0, x0 + WIN))
        ref = RD.render(z[sl], px, cls[sl], lake_id[sl])
        new = RD.render(z1[sl], px, cls1[sl], lid1[sl])
        d = ref.copy() // 2 + 110
        d[hold[sl]] = (d[hold[sl]] * 0.75).astype(np.uint8)
        d[gained_land[sl]] = (40, 150, 60)
        d[lost_land[sl]] = (205, 45, 45)
        row = np.concatenate([np.kron(im, np.ones((2, 2, 1), np.uint8)) for im in (ref, new, d)], 1)
        cap = np.full((26, row.shape[1], 3), 250, np.uint8)
        im = Image.fromarray(np.concatenate([cap, row], 0)); dr = ImageDraw.Draw(im)
        dr.text((6, 6), f"{name}  (y {y0}, x {x0}; {WIN} px = {WIN*px:.0f} km, shown 2x)   original | feathered | "
                        f"changes: green new land, red new water, darker = held", fill=(20, 20, 20))
        rows.append(np.asarray(im))
    head = Image.new("RGB", (rows[0].shape[1], 40), (250, 250, 250)); dh = ImageDraw.Draw(head)
    dh.text((6, 6), f"Stage G shoreline feather, {slug}, mult {a.mult}: A_rms {a_rms:.2f} km ({a_rms/px:.2f} px), "
                    f"A_peak {a_peak:.2f} km, bays to {LAM_MAX_KM * a.mult:.0f} km; changed {summary['changed_px']:,} px; gates {'ALL GREEN' if all_green else 'RED'}",
            fill=(20, 20, 20))
    dh.text((6, 22), "North up. Held: fjords, channels, ports, courses, passes, Riftlands, craters, cliff arcs, Minith disc, "
                     "thin features, gaps between water bodies.", fill=(20, 20, 20))
    plate = np.concatenate([np.asarray(head)] + rows, 0)
    Image.fromarray(plate).save(out / f"{slug}_shore_feather_diff_plate.png")
    print(json.dumps(dict(summary=summary, lakes=[{k: l_[k] for k in ("lake_id", "px0", "px1", "islands0", "islands1",
                                                                     "compactness0", "compactness1")} for l_ in lakes]), indent=0))
    print("ALL GATES GREEN" if all_green else "GATES RED")
    sys.exit(0 if all_green else 2)


if __name__ == "__main__":
    main()
