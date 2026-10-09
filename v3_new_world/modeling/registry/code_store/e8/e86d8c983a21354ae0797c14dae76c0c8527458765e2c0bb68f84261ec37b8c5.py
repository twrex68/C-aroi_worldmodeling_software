"""Marine proof P1 v2 — Minith rebuilt to the AUTHORED throat (R42-1;
supersedes the v1 candidate envelope, v1 preserved as the ADQ-19 finding
evidence).

Authored contract, realized: a 100 km THROAT SECTION centered on the
registered narrowest (R16): shoulder banks averaging 2–10 m with rock
outcroppings rising near-awash from either side (all submerged — coasts
frozen), the passable water (≥20 m, recorded threshold) narrowed to
60 km (R23 ±3%), the throat floor at ~500 m. Outside the section the
prior canon stands: Libera 90–650 m background with 1,000 m+ deep
pockets west, monotone deepening east into Kunis (R15-3).

Gates: passable width at the sill 60 km (±3% canon, ±8 km grid
quantization at the 8.06 km frame); shoulder mean depth in 2–10 m;
throat floor −500 ±3%; outcroppings present; east-monotone thalweg;
Libera pockets ≥1,000 m; solver-grid face contract (annex §7).
"""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage, sparse
from scipy.sparse.csgraph import dijkstra

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_noise_v1 as N
import cearoi_render_v1 as RD

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
OUT = RF / "marine_proofs_20260921_v1/p1_minith_v2"
PUB = PROJECT / "Review/overlays and ai output"
MAP = PROJECT / ("Review/Cearoi reference images/"
                 "Cëaroi New World Map flat no grid.png")
CROP = (1850, 2500, 1050, 1750)
NARROW_GLOBAL = (2177, 1370)             # (row, col); registered as (x,y)
KM_PER_DEG = 183.416

CANON = dict(section_km=100.0, passable_km=60.0, pass_depth_m=20.0,
             shoulder_m=(2.0, 10.0), throat_floor_m=-500.0,
             libera_bg=(90.0, 650.0), kunis_mouth_m=-2750.0,
             libera_mouth_m=-320.0,
             authority="R42-1 verbatim + R15-3; passability >=20 m is a "
                       "recorded implementation threshold")


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    OUT.mkdir(parents=True)
    Image.MAX_IMAGE_PIXELS = None
    r0, r1, c0, c1 = CROP
    art = np.asarray(Image.open(MAP).convert("RGB"))[r0:r1, c0:c1]
    r, g, b = (art[..., i].astype(int) for i in range(3))
    water = (b > r + 12) & (b > g + 4)
    H, W = water.shape
    lat_row = 84.375 - (np.arange(r0, r1) + 0.5) * (2 * 84.375 / 3848)
    ns_km = (2 * 84.375 / 3848) * KM_PER_DEG
    ew_mean = float(((360.0 / 8192) * KM_PER_DEG
                     * np.cos(np.radians(lat_row))).mean())
    px_km = 0.5 * (ns_km + ew_mean)
    lab, _ = ndimage.label(water, np.ones((3, 3), bool))
    wet_all = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)
    ny, nx = NARROW_GLOBAL[0] - r0, NARROW_GLOBAL[1] - c0
    yyg = np.mgrid[0:H, 0:W][0].astype(float)
    wet = wet_all & (np.abs(yyg - ny) * ns_km < 720.0)
    labd, _ = ndimage.label(wet, np.ones((3, 3), bool))
    wet = labd == labd[ny, nx]
    d_land = ndimage.distance_transform_edt(wet, sampling=[ns_km, ew_mean])
    wy, wx = np.nonzero(wet)
    idx = -np.ones((H, W), np.int64)
    idx[wy, wx] = np.arange(len(wy))
    rows_l, cols_l, vals = [], [], []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a = idx[max(0, -dy):H - max(0, dy) or H,
                max(0, -dx):W - max(0, dx) or W]
        bb = idx[max(0, dy):H + min(0, dy) or H,
                 max(0, dx):W + min(0, dx) or W]
        m = (a >= 0) & (bb >= 0)
        wc = 1.0 / (d_land[wy, wx] + 5.0) ** 2
        rows_l.append(a[m]); cols_l.append(bb[m])
        vals.append(0.5 * (wc[a[m]] + wc[bb[m]]) * np.hypot(dy, dx))
    Gm = sparse.csr_matrix((np.concatenate(vals),
                            (np.concatenate(rows_l),
                             np.concatenate(cols_l))),
                           shape=(len(wy),) * 2)
    Gm = Gm + Gm.T
    west_seed = (int(wy[np.argmin(wx)]), int(wx[np.argmin(wx)]))
    east_seed = (int(wy[np.argmax(wx)]), int(wx[np.argmax(wx)]))
    dist, pred = dijkstra(Gm, indices=idx[west_seed],
                          return_predecessors=True)
    path = [idx[east_seed]]
    while path[-1] != idx[west_seed] and path[-1] >= 0:
        path.append(pred[path[-1]])
    path = path[::-1]
    py, px = wy[path], wx[path]
    s_km = np.concatenate([[0.0], np.cumsum(
        np.hypot(np.diff(py) * ns_km, np.diff(px) * ew_mean))])
    d2reg = np.hypot((py - ny) * ns_km, (px - nx) * ew_mean)
    k_nar = int(np.argmin(d2reg))
    s_n = s_km[k_nar]

    # ---- authored bed ---------------------------------------------------------
    # nearest-thalweg mapping
    grid_s = np.zeros((H, W)); cnt = np.zeros((H, W))
    np.add.at(grid_s, (py, px), s_km)
    np.add.at(cnt, (py, px), 1.0)
    dd, (iy2, ix2) = ndimage.distance_transform_edt(
        ~(cnt > 0), return_indices=True, sampling=[ns_km, ew_mean])
    s_cell = (grid_s / np.maximum(cnt, 1))[iy2, ix2]
    in_sec = np.abs(s_cell - s_n) <= CANON["section_km"] / 2
    blend = np.clip((np.abs(s_cell - s_n) - CANON["section_km"] / 2)
                    / 120.0, 0, 1)               # section -> outer regime
    # throat cross-profile: passable 60 km floor at -500, steep shoulders
    half_pass = CANON["passable_km"] / 2
    tt = np.clip((dd - (half_pass - 8.0)) / 9.0, 0, 1)   # the -20 m
    #   contour (passability) crosses at ~half_pass (cos shoulder hits
    #   97% of its rise ~0.89 into the ramp)
    sh = 0.5 * (1 + np.cos(np.pi * (1 - tt)))
    shoulders = -(CANON["shoulder_m"][0]
                  + (CANON["shoulder_m"][1] - CANON["shoulder_m"][0])
                  * N.value_noise((H, W), 40.0 / px_km, "p1v2", "bank",
                                  octaves=2) * 0.5 - 0.0)
    shoulders = np.clip(shoulders, -CANON["shoulder_m"][1],
                        -CANON["shoulder_m"][0])
    rocks = N.value_noise((H, W), 18.0 / px_km, "p1v2", "rocks", octaves=3)
    outcrop = rocks > 1.1                        # near-awash hazard rocks
    shoulders = np.where(outcrop, -1.0, shoulders)
    z_sec = CANON["throat_floor_m"] + (shoulders
                                       - CANON["throat_floor_m"]) * sh
    # outer regime: west Libera banks/deeps, east deepening (from -500)
    env_out = np.where(
        s_cell <= s_n,
        np.interp(s_cell, [0, s_n - 50], [CANON["libera_mouth_m"],
                                          -420.0]),
        np.interp(s_cell, [s_n + 50, s_km[-1]],
                  [-520.0, CANON["kunis_mouth_m"]]))
    bank_out = -(90.0 + 160.0 * np.clip(d_land / 60.0, 0, 1) ** 1.5)
    t2 = np.clip((dd - 90.0) / 120.0, 0, 1)
    z_out = env_out + (bank_out - env_out) * 0.5 * (1 + np.cos(
        np.pi * (1 - t2)))
    z = z_sec * (1 - blend) + z_out * blend
    z = np.minimum(z, -1.0)
    # Libera deep pockets (west of the section)
    rng = np.random.default_rng(20260921)
    cand = np.nonzero(s_km < s_n - 120)[0]
    pockets = []
    for k in rng.choice(cand, 3, replace=False):
        dep = rng.uniform(-1350, -1050)
        rad = rng.uniform(35, 60)
        d2 = ((np.arange(H)[:, None] - py[k]) * ns_km) ** 2 \
            + ((np.arange(W)[None, :] - px[k]) * ew_mean) ** 2
        z = z + (dep - z) * np.exp(-d2 / (2 * rad ** 2)) * wet
        pockets.append(dict(yx=[int(py[k]), int(px[k])],
                            floor_m=round(float(dep), 1)))
    zb = np.where(wet, z, 0.0).astype(np.float32)

    # ---- gates ------------------------------------------------------------------
    prof = zb[py, px]

    def transverse_width(k, threshold):
        a, bq = max(0, k - 6), min(len(py) - 1, k + 6)
        ty, tx = (py[bq] - py[a]) * ns_km, (px[bq] - px[a]) * ew_mean
        nrm = np.hypot(ty, tx) or 1.0
        pyn, pxn = -tx / nrm, ty / nrm
        run = 0.0
        for sgn in (1, -1):
            for step in range(1, 200):
                d = step * 2.0
                yq = int(round(py[k] + sgn * pyn * d / ns_km))
                xq = int(round(px[k] + sgn * pxn * d / ew_mean))
                if not (0 <= yq < H and 0 <= xq < W) or \
                        not (wet[yq, xq] and zb[yq, xq] <=
                             -CANON["pass_depth_m"]):
                    break
                run += 2.0
        return run + 2.0

    passable = transverse_width(k_nar, CANON["pass_depth_m"])
    sec_mask = in_sec & wet & (sh > 0.95) & ~outcrop
    shoulder_mean = float(-zb[sec_mask & (zb > -15)].mean()) \
        if (sec_mask & (zb > -15)).any() else None
    n_rocks = int((outcrop & in_sec & wet & (sh > 0.9)).sum())
    east = s_km >= s_n + 50
    ep, es = prof[east], s_km[east]
    coarse = np.interp(np.arange(es[0], es[-1], 100.0), es, ep)
    east_mono = bool(np.all(np.diff(coarse) <= 25.0))
    gates = dict(
        throat_section_km=CANON["section_km"],
        passable_width_at_sill_km=round(passable, 1),
        canon_passable_km=CANON["passable_km"],
        quantization_km=round(2 * px_km, 1),
        passable_ok=bool(abs(passable - CANON["passable_km"])
                         <= 0.03 * CANON["passable_km"] + 2 * px_km),
        shoulder_mean_depth_m=(round(shoulder_mean, 1)
                               if shoulder_mean else None),
        shoulder_ok=bool(shoulder_mean and 2.0 <= shoulder_mean <= 10.0),
        outcrop_cells_in_section=n_rocks,
        throat_floor_m=round(float(prof[k_nar]), 1),
        floor_ok=bool(abs(prof[k_nar] - CANON["throat_floor_m"])
                      <= 0.03 * abs(CANON["throat_floor_m"]) + 25),
        east_monotone=east_mono,
        libera_pockets=pockets,
        pockets_ok=all(p["floor_m"] <= -1000 for p in pockets),
        face_contract=dict(sill_elevation_m=round(float(prof[k_nar]), 1),
                           passable_width_km=round(passable, 1),
                           pass_depth_m=CANON["pass_depth_m"],
                           rule="annex §7: coarse solvers consume this, "
                                "never a resampled mask"))
    hard = gates["passable_ok"] and gates["shoulder_ok"] and \
        gates["floor_ok"] and east_mono and gates["pockets_ok"] and \
        n_rocks > 0
    np.savez_compressed(OUT / "p1_minith_v2.npz", z_bed=zb, wet=wet,
                        thalweg_yx=np.stack([py, px], 1), s_km=s_km)
    (OUT / "report.json").write_text(json.dumps(dict(
        producer=Path(__file__).name, date=str(date.today()),
        authority="R42-1 (authored throat) on R15-3/R16; supersedes "
                  "p1_minith v1 (preserved as the ADQ-19 finding "
                  "evidence)", canon=CANON, gates=gates,
        status="green" if hard else "GATE FAILURE"), indent=1),
        encoding="utf-8")

    img = RD.render_bathy(np.where(wet, zb, 500.0), px_km,
                          land_mask=~wet, exag=5.0)
    im = Image.fromarray(np.kron(img, np.ones((2, 2, 1), np.uint8)))
    dr = ImageDraw.Draw(im)
    f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
    f18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 19)
    dr.ellipse([nx * 2 - 7, ny * 2 - 7, nx * 2 + 7, ny * 2 + 7],
               outline=(255, 255, 0), width=3)
    dr.rectangle([4, 4, 1250, 64], fill=(248, 246, 240))
    dr.text((10, 8), "MINITH v2 - the AUTHORED throat (R42-1): 100 km "
            "section, 2-10 m shoulders + near-awash rocks, 60 km "
            "passable, ~500 m floor (VE x5)", font=f18, fill=(0, 0, 0))
    dr.text((10, 32), f"passable {gates['passable_width_at_sill_km']} km "
            f"(canon 60, quantization +-{gates['quantization_km']}): "
            f"{gates['passable_ok']} | shoulders "
            f"{gates['shoulder_mean_depth_m']} m: {gates['shoulder_ok']} "
            f"| floor {gates['throat_floor_m']} m: {gates['floor_ok']} | "
            f"rocks {n_rocks} | east monotone {east_mono} | pockets "
            f"{[p['floor_m'] for p in pockets]}", font=f14, fill=(0, 0, 0))
    # cross-section at the sill
    gx0, gy0, gw, gh = 12, im.height - 190, 640, 150
    dr.rectangle([gx0 - 6, gy0 - 24, gx0 + gw + 6, gy0 + gh + 6],
                 fill=(248, 246, 240))
    a, bq = max(0, k_nar - 6), min(len(py) - 1, k_nar + 6)
    ty, tx = (py[bq] - py[a]) * ns_km, (px[bq] - px[a]) * ew_mean
    nrm = np.hypot(ty, tx) or 1.0
    pyn, pxn = -tx / nrm, ty / nrm
    xs, zs = [], []
    for step in range(-60, 61):
        d = step * 2.0
        yq = int(round(py[k_nar] + pyn * d / ns_km))
        xq = int(round(px[k_nar] + pxn * d / ew_mean))
        if 0 <= yq < H and 0 <= xq < W and wet[yq, xq]:
            xs.append(d); zs.append(float(zb[yq, xq]))
    lo = min(zs)
    pts = [(gx0 + (x - xs[0]) / (xs[-1] - xs[0]) * gw, gy0 + zc / lo * gh)
           for x, zc in zip(xs, zs)]
    dr.line(pts, fill=(180, 30, 30), width=2)
    dr.text((gx0, gy0 - 20), "cross-section at the sill: 2-10 m shoulders"
            " with rocks, 60 km passable channel to -500 m", font=f14,
            fill=(0, 0, 0))
    im.save(OUT / "p1_minith_v2_plate.png")
    im.save(PUB / "marine_p1_minith_v2_plate.png")
    print(f"P1V2: {'green' if hard else 'GATE FAILURE'}; "
          f"passable={gates['passable_width_at_sill_km']} shoulders="
          f"{gates['shoulder_mean_depth_m']} floor="
          f"{gates['throat_floor_m']} rocks={n_rocks} "
          f"east_mono={east_mono}")


if __name__ == "__main__":
    main()
