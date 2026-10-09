"""Round 2 of the detail candidates (R36: A CARRIES, with the author's
per-case corrections). Same six frozen patches; ONE carried recipe A2 =
S1 fabric seed -> engine v4 with the R36-revised class coefficients:

  - trellis: fold amplitude 550 m, sharper ridges (0.4), 14 incision
    steps at K(D08)x1.6 - MORE EXTREME FOLDING AND GAPS (R36-2.1).
  - quiet_plain: K(plain) 5e-7, fabric 8 m, 6 steps - LESS DISSECTED
    (R36-2.2).
  - plateau_edge / mountain_spurs (and all mountain families): K x~1.5,
    10 steps - SLIGHTLY DEEPER VALLEYS (R36-2.3). Crest envelopes and
    protections untouched (engine guarantees).

Plates: comparative rows base / round-1 A / round-2 A2, same four columns
(overview, 1:1, drainage, low-freq diff) + F5 deltas. Outputs under
rf1/detail_round2_20260920_v1/{case}/.
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_erosion_v4 as E4
import cearoi_f5_metrics_v1 as F5
import cearoi_operators_v1 as OPS
import l3_detail_candidates_v1 as R1

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
CASES = RF / "detail_cases_20260920_v1"
OUT = RF / "detail_round2_20260920_v1"
PUB = PROJECT / "Review/overlays and ai output"
BANDS_KM = R1.BANDS_KM

# R36 parameter revisions (candidate values, recorded)
K2 = dict(R1.K_BY_CLASS)
K2.update({1: 6.0e-6, 2: 5.0e-6, 3: 3.0e-6, 4: 3.5e-6, 5: 4.0e-6,
           10: 6.0e-6, 11: 5.0e-6, 16: 4.5e-6,          # deeper valleys
           6: 5.0e-7, 15: 5.0e-7})                      # quieter plains
AMP2 = dict(R1.FABRIC_AMP)
AMP2.update({6: 8, 15: 7})                              # quieter plains
N_STEPS = dict(default=10, quiet_plain=6, trellis=14)
TRELLIS_FOLD_AMP = 550.0
TRELLIS_SHARP = 0.4
TRELLIS_K_MULT = 1.6
TRELLIS_WAVELENGTH_KM = 70.0   # r2 iterate: 22 km gave ~90 ridges across
#                                the 2000-km patch (reads as texture);
#                                70 km gives ~15 BOLD ridges (PA look)


def run(case):
    cm, z0, geom, protect, outlets, dist_px, step, theta, d = \
        R1.load_case(case)
    if case == "trellis":                    # R36-2.1 extreme folds
        br = cm["base_recipe"]
        z0 = OPS.base_trellis(cm["shape"][0], step, br["fold_axis_deg"],
                              TRELLIS_WAVELENGTH_KM, case,
                              fold_amp_m=TRELLIS_FOLD_AMP,
                              ridge_sharp=TRELLIS_SHARP)
        theta = np.full(z0.shape, br["fold_axis_deg"], np.float32)
    cdir = OUT / case
    cdir.mkdir(parents=True)
    amp = R1.class_field(dist_px, AMP2, z0.shape)
    kf = R1.class_field(dist_px, K2, z0.shape, smooth_px=48)
    if case == "trellis":
        kf *= TRELLIS_K_MULT
    mountain = np.isin(dist_px, R1.MOUNTAIN_CODES)
    quiet = np.isin(dist_px, R1.QUIET_CODES)
    land = ~np.isin(dist_px, (0,)) & ~protect
    n_steps = N_STEPS.get(case, N_STEPS["default"])

    za, repf = OPS.op_fabric(z0, amp * 0.6, 8.0, step, case, "A2",
                             theta_deg=theta, protect=protect)
    z2, repE = E4.erode(
        za, geom=geom, protect=protect.astype(np.uint8), outlets=outlets,
        params=dict(K=kf.astype(np.float64), D=2.0e-3, n_steps=n_steps,
                    dt=2.0e4), fill_mode="drain")
    np.save(cdir / "candidate_A2.npy", z2)

    masks = dict(mountain=mountain & land, quiet=quiet & land,
                 all_land=land)
    met = dict(texture=F5.texture_gain(z2, z0, step, BANDS_KM, masks),
               ridge=F5.ridge_continuity(z2, mountain & land),
               hygiene=F5.pits_and_protection(z0, z2, protect, outlets))
    net, chan2 = F5.network_stats(z2, geom, outlets, 40.0)
    met["network"] = net
    if theta is not None:
        met["directional"] = F5.directional_bias(z2, float(theta[0, 0]),
                                                 land)
    # valley-depth measure for the R36 "deeper valleys" check: mean cut
    # below base along the result's own channels
    cutc = (z0.astype(np.float64) - z2)[chan2 & ~protect]
    met["valley_cut_on_channels_m"] = dict(
        mean=round(float(cutc.mean()), 1) if cutc.size else 0.0,
        p90=round(float(np.percentile(cutc, 90)), 1) if cutc.size else 0.0)
    rep = dict(producer=Path(__file__).name, case=case,
               date=str(date.today()),
               authority="R36 (A carries; per-case corrections)",
               n_steps=n_steps,
               parameters=dict(K2=K2, AMP2=AMP2,
                               trellis=dict(fold_amp_m=TRELLIS_FOLD_AMP,
                                            ridge_sharp=TRELLIS_SHARP,
                                            k_mult=TRELLIS_K_MULT)),
               fabric=repf, engine_last_step=repE["steps"][-1],
               metrics=met)
    (cdir / "report.json").write_text(json.dumps(rep, indent=1),
                                      encoding="utf-8")

    # ---- comparative plate: base | round-1 A | round-2 A2 -----------------------
    zA1 = np.load(CASES / case / "candidate_A.npy")
    H, W = z0.shape
    f13 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
    f18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    if (mountain & land).any():
        dens = ndimage.uniform_filter((mountain & land).astype(np.float32),
                                      256)
        cy0, cx0 = np.unravel_index(int(dens.argmax()), dens.shape)
    else:
        cy0, cx0 = H // 2, W // 2
    cy0 = int(np.clip(cy0, 256, H - 256))
    cx0 = int(np.clip(cx0, 256, W - 256))
    crop = (slice(cy0 - 256, cy0 + 256), slice(cx0 - 256, cx0 + 256))
    ov_q = max(1, int(np.ceil(max(H, W) / 512)))
    tile_h = H // ov_q
    plate = Image.new("RGB", (8 + 4 * (512 + 8) + 300,
                              40 + 3 * (max(tile_h, 512) + 30)),
                      (248, 246, 240))
    dr = ImageDraw.Draw(plate)
    dr.text((10, 8), f"CASE {case} - ROUND 2 (R36: A carries + "
            "corrections): base | round-1 A | round-2 A2", font=f18,
            fill=(0, 0, 0))
    rows = [("base", z0, None), ("A (r1)", zA1, None), ("A2 (r2)", z2,
                                                        chan2)]
    for ri, (name, zz, chanm) in enumerate(rows):
        y_off = 40 + ri * (max(tile_h, 512) + 30)
        plate.paste(Image.fromarray(
            R1.hillshade(zz, step)[::ov_q, ::ov_q]).convert("RGB"),
            (8, y_off))
        plate.paste(Image.fromarray(
            R1.hillshade(zz[crop], step)).convert("RGB"),
            (8 + (512 + 8), y_off))
        c2 = np.stack([R1.hillshade(zz[crop], step)] * 3, -1)
        if chanm is None:
            _, cm_ = F5.network_stats(zz, geom, outlets, 40.0)
        else:
            cm_ = chanm
        c2[cm_[crop]] = (30, 90, 220)
        plate.paste(Image.fromarray(c2), (8 + 2 * (512 + 8), y_off))
        lf = ndimage.gaussian_filter(zz.astype(np.float64) - z0, 20)[crop]
        lfi = np.zeros((512, 512, 3), np.uint8)
        lfi[..., 0] = np.clip(127 + lf * 2.0, 0, 255)
        lfi[..., 2] = np.clip(127 - lf * 2.0, 0, 255)
        lfi[..., 1] = 127
        plate.paste(Image.fromarray(lfi), (8 + 3 * (512 + 8), y_off))
        dr.text((10, y_off + max(tile_h, 512) + 4), name, font=f18,
                fill=(0, 0, 0))
    tx = 8 + 4 * (512 + 8)
    ty = 40
    dr.text((tx, ty), "R36 deltas", font=f18, fill=(0, 0, 0))
    ty += 26
    prov = "mountain" if met["texture"]["mountain"]["3-6km"]["base"] \
        else "all_land"
    g = met["texture"][prov]
    for k in g:
        dr.text((tx, ty), f"gain[{k}] {prov}: {g[k]['gain']}", font=f13,
                fill=(0, 0, 0))
        ty += 17
    dr.text((tx, ty), f"valley cut on channels: mean "
            f"{met['valley_cut_on_channels_m']['mean']} m, p90 "
            f"{met['valley_cut_on_channels_m']['p90']} m", font=f13,
            fill=(0, 0, 0))
    ty += 17
    dr.text((tx, ty), f"net={met['network']['outlet_connected_frac']} "
            f"pits={met['hygiene']['new_interior_pits']} prot="
            f"{'OK' if met['hygiene']['protected_bitexact'] else 'X'}",
            font=f13, fill=(0, 0, 0))
    plate.save(cdir / f"{case}_round2_plate.png")
    plate.save(PUB / f"{case}_round2_plate_v1.png")
    print(f"ROUND2_OK {case}: steps={n_steps} "
          f"cut(mean/p90)={met['valley_cut_on_channels_m']['mean']}/"
          f"{met['valley_cut_on_channels_m']['p90']} m "
          f"prot={met['hygiene']['protected_bitexact']}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", required=True)
    run(ap.parse_args().case)
