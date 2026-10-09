"""A/B/C candidate runner (rev-2 step 4/6; R29-2). One frozen case per
invocation (--case). Three candidates on the identical patch:

  A  corrected seeded incision: S1 fabric seed (0.6x amplitude) then the
     repaired engine v4 (spatial K/D by district class, drain mode,
     protected bit-exact) - texture organized by physics.
  B  graph-constrained dissection + gentle refinement (the reference-first
     design): full-amplitude S1 fabric -> OP-CARVE dendritic dissection
     (engine-kernel network, per-cell frame) -> OP-FLOOR -> OP-RIDGE. No
     simulation.
  C  cheapest useful hybrid: 0.8x fabric + 0.8x carve, then a SHORT engine
     polish (3 steps, gentle K) + OP-FLOOR.

Per-class parameter draws (candidate values, judged at the plates - NOT
canon) are recorded in the report. Judged on the F5 suite; plates follow
the rev-2 §4.6 standard: fixed-light hillshade overview, 1:1 crop,
enlarged crop, drainage overlay, cross-section, low-frequency difference.
Outputs under the case dir: {cand}.npy + report.json + case plate
(published). Protected cells bit-exact in every candidate.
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
import cearoi_native_geom_v1 as G
import cearoi_noise_v1 as N
import cearoi_operators_v1 as OPS
import cearoi_metric_v1 as M

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
CASES = RF / "detail_cases_20260920_v1"
PUB = PROJECT / "Review/overlays and ai output"
BLOCK = 96
BANDS_KM = ((3, 6), (6, 15), (15, 40))

# per-class candidate parameters (recorded; judged at plates)
FABRIC_AMP = {1: 110, 2: 100, 3: 60, 4: 70, 5: 70, 6: 12, 7: 20, 8: 70,
              9: 45, 10: 110, 11: 90, 12: 35, 13: 25, 14: 30, 15: 10,
              16: 80, 0: 0}
CARVE_DEPTH = {1: 160, 2: 150, 3: 90, 4: 110, 5: 220, 6: 14, 7: 18, 8: 60,
               9: 40, 10: 160, 11: 140, 12: 45, 13: 30, 14: 35, 15: 12,
               16: 120, 0: 0}
K_BY_CLASS = {1: 4.0e-6, 2: 3.5e-6, 3: 2.0e-6, 4: 2.5e-6, 5: 2.5e-6,
              6: 8.0e-7, 7: 1.0e-6, 8: 2.0e-6, 9: 1.5e-6, 10: 4.0e-6,
              11: 3.5e-6, 12: 1.5e-6, 13: 1.0e-6, 14: 1.2e-6, 15: 8.0e-7,
              16: 3.0e-6, 0: 5.0e-7}
MOUNTAIN_CODES = (1, 2, 10, 11)
QUIET_CODES = (6, 15)


def class_field(dist_px, table, shape, smooth_px=24):
    """LUT a PIXEL-level class map to a parameter field, smoothed C1."""
    lut = np.zeros(max(table) + 1, np.float64)
    for k, v in table.items():
        lut[k] = v
    f = lut[dist_px][:shape[0], :shape[1]]
    return ndimage.gaussian_filter(f, smooth_px)


def hillshade(z, step_km, az_deg=315.0, alt_deg=45.0, exag=2.0):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0 / exag)
    az, alt = np.radians(az_deg), np.radians(alt_deg)
    sx, sy = np.cos(az), -np.sin(az)
    shade = (np.sin(alt) + np.cos(alt) * (gx * sx + gy * sy)) / \
        np.sqrt(1 + gx ** 2 + gy ** 2)
    s = np.clip((shade - shade.min()) / max(np.ptp(shade), 1e-9), 0, 1)
    return (s * 255).astype(np.uint8)


def load_case(case):
    man = json.loads((CASES / "cases_manifest.json").read_text(
        encoding="utf-8"))
    cm = next(c for c in man["cases"] if c["case"] == case)
    if cm["kind"] == "synthetic":
        size = cm["shape"][0]
        step = cm["step_km"]
        if case == "trellis":
            br = cm["base_recipe"]
            z = OPS.base_trellis(size, step, br["fold_axis_deg"],
                                 br["fold_wavelength_km"], case)
            theta = np.full(z.shape, br["fold_axis_deg"], np.float32)
        else:
            br = cm["base_recipe"]
            z = OPS.base_coastal_plain(size, step, case)
            z, _ = OPS.op_cone(z, (size * br["cone_center_frac"][0],
                                   size * br["cone_center_frac"][1]),
                               br["cone_radius_km"], br["cone_height_m"],
                               step, case)          # the cone IS the base
            theta = None
        protect = np.zeros(z.shape, bool)
        sea = z < 0
        outlets = sea.copy()
        if case == "trellis":
            outlets[:, -1] = True    # the EAST outlet edge only (base
            #                          recipe): along-valley accumulation
            #                          must EARN its water gaps (S6)
        else:
            outlets[-1] = True       # cone: the sea side
        outlets &= ~protect
        geom = E4.geom_from_rows(step, step, None, *z.shape)
        dist_px = np.full(z.shape, 5 if case == "trellis" else 6, np.uint8)
        dist_px[sea] = 0
        return cm, z, geom, protect, outlets, dist_px, step, theta, None
    z = None
    d = np.load(CASES / case / "inputs.npz", allow_pickle=False)
    z = d["elev"].astype(np.float32)
    H, W = z.shape
    slug = cm["slug"]
    nt = G.NativeTransform.from_json(
        RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    y0, x0 = (int(v) for v in d["origin_native"])
    c0, cy, cx = nt.lat_affine()
    lat = (c0 + np.add.outer(cy * (np.arange(H) + y0),
                             cx * (np.arange(W) + x0)))
    J = nt.jacobian()
    WH, WW = nt.world_shape
    ns_km = (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG
    ew_eq = (360.0 / WW) * M.KM_PER_DEG
    geom = E4.geom_from_affine(J, ns_km, ew_eq, lat)   # DT-03 exact frame
    cls, lake = d["cls"], d["lake_id"]
    protect = (d["protect"] > 0) | np.isin(cls, (0, 1, 2, 3)) | (lake > 0)
    water = np.isin(cls, (0, 1))
    outlets = water.copy()
    outlets[0] = outlets[-1] = True
    outlets[:, 0] = outlets[:, -1] = True
    outlets &= ~((d["protect"] > 0) & ~water)
    dist_px = np.kron(d["district_blk"],
                      np.ones((BLOCK, BLOCK), np.uint8))[:H, :W]
    step = float(np.mean(cm["mean_step_km"]))
    return cm, z, geom, protect, outlets, dist_px, step, None, d


def run_case(case):
    cm, z0, geom, protect, outlets, dist_px, step, theta, d = \
        load_case(case)
    cdir = CASES / case
    if (cdir / "report.json").exists():
        raise SystemExit("REFUSED (S7-06 guard): candidates exist")
    H, W = z0.shape
    amp = class_field(dist_px, FABRIC_AMP, z0.shape)
    depth = class_field(dist_px, CARVE_DEPTH, z0.shape)
    kf = class_field(dist_px, K_BY_CLASS, z0.shape, smooth_px=48)
    mountain = np.isin(dist_px, MOUNTAIN_CODES)
    quiet = np.isin(dist_px, QUIET_CODES)
    land = ~np.isin(dist_px, (0,)) & ~protect
    results = {}
    reports = {}

    def fabric(zin, frac, keys):
        return OPS.op_fabric(zin, amp * frac, 8.0, step, case, *keys,
                             theta_deg=theta, protect=protect)

    # ---- A: seeded incision ---------------------------------------------------
    za, repf = fabric(z0, 0.6, ("A",))
    za2, repA = E4.erode(
        za, geom=geom, protect=protect.astype(np.uint8), outlets=outlets,
        params=dict(K=kf.astype(np.float64), D=2.0e-3, n_steps=8,
                    dt=2.0e4),
        fill_mode="drain")
    results["A"] = za2
    reports["A"] = dict(fabric=repf, engine=dict(
        steps=repA["steps"][-1], new_pits=repA["bed_connectivity"]
        ["new_interior_pits_final"]))

    # ---- B: graph-constrained dissection ---------------------------------------
    zb, repf = fabric(z0, 1.0, ("B",))
    zb2, chanB, accB, repc = OPS.op_carve(
        zb, geom, protect, outlets, case, "B",
        depth_m=float(depth.max()), acc0_km2=40.0)
    # per-class depth: rescale the cut locally by the class depth field
    cut = np.clip(zb.astype(np.float64) - zb2.astype(np.float64), 0, None)
    scale = np.divide(depth, max(float(depth.max()), 1e-9))
    zb2 = (zb.astype(np.float64) - cut * scale).astype(np.float32)
    zb3, repfl = OPS.op_floor(zb2, chanB, protect, 3.0, 8.0, 1.5, case, "B")
    zb4, repr_ = OPS.op_ridge(zb3, 25.0, protect, mountain, case, "B")
    results["B"] = zb4
    reports["B"] = dict(fabric=repf, carve=repc, floor=repfl, ridge=repr_)

    # ---- C: hybrid ---------------------------------------------------------------
    zc, repf = fabric(z0, 0.8, ("C",))
    zc2, chanC, _, repc = OPS.op_carve(
        zc, geom, protect, outlets, case, "C",
        depth_m=0.8 * float(depth.max()), acc0_km2=50.0)
    cut = np.clip(zc.astype(np.float64) - zc2.astype(np.float64), 0, None)
    zc2 = (zc.astype(np.float64)
           - cut * np.divide(depth, max(float(depth.max()), 1e-9))) \
        .astype(np.float32)
    zc3, repE = E4.erode(
        zc2, geom=geom, protect=protect.astype(np.uint8), outlets=outlets,
        params=dict(K=(0.5 * kf).astype(np.float64), D=1.5e-3, n_steps=3,
                    dt=2.0e4), fill_mode="drain")
    zc4, repfl = OPS.op_floor(zc3, chanC, protect, 3.0, 8.0, 1.5, case, "C")
    results["C"] = zc4
    reports["C"] = dict(fabric=repf, carve=repc,
                        engine=dict(steps=repE["steps"][-1]),
                        floor=repfl)

    # ---- F5 metrics ----------------------------------------------------------------
    masks = dict(mountain=mountain & land, quiet=quiet & land,
                 all_land=land)
    metrics = {}
    chans = {}
    for cand, zz in results.items():
        mrep = dict(
            texture=F5.texture_gain(zz, z0, step, BANDS_KM, masks),
            ridge=F5.ridge_continuity(zz, mountain & land),
            hygiene=F5.pits_and_protection(z0, zz, protect, outlets))
        net, chanmask = F5.network_stats(zz, geom, outlets, 40.0)
        mrep["network"] = net
        chans[cand] = chanmask
        if theta is not None:
            mrep["directional"] = F5.directional_bias(
                zz, float(theta[0, 0]), land)
        if case == "quiet_plain" and d is not None:
            inst_px = np.kron(d["instance_blk"],
                              np.ones((BLOCK, BLOCK), np.int32))[:H, :W]
            vals, cnts = np.unique(inst_px[land & (inst_px > 0)],
                                   return_counts=True)
            ids = vals[np.argsort(-cnts)]
            if len(ids) >= 2:
                a, b = ids[:2]
                bnd = (inst_px == a) & ndimage.binary_dilation(
                    inst_px == b, iterations=1)
                mrep["seam"] = F5.seam_metric(zz, bnd, step)
        metrics[cand] = mrep
        np.save(cdir / f"candidate_{cand}.npy", zz)

    report = dict(producer=Path(__file__).name, case=case,
                  date=str(date.today()),
                  authority="rev-2 step 4 (R29-2 A/B/C); parameters are "
                            "CANDIDATE values judged at the plates",
                  parameters=dict(fabric_amp_by_class=FABRIC_AMP,
                                  carve_depth_by_class=CARVE_DEPTH,
                                  K_by_class=K_BY_CLASS,
                                  bands_km=list(BANDS_KM)),
                  ops=reports, metrics=metrics)
    (cdir / "report.json").write_text(json.dumps(report, indent=1),
                                      encoding="utf-8")

    # ---- plate (rev-2 §4.6 standard) -------------------------------------------
    f13 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
    f18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    # 1:1 crop window: the busiest mountain (or center) 512 px
    if (mountain & land).any():
        dens = ndimage.uniform_filter((mountain & land).astype(np.float32),
                                      256)
        cy0, cx0 = np.unravel_index(int(dens.argmax()), dens.shape)
    else:
        cy0, cx0 = H // 2, W // 2
    cy0 = np.clip(cy0, 256, H - 256)
    cx0 = np.clip(cx0, 256, W - 256)
    crop = (slice(cy0 - 256, cy0 + 256), slice(cx0 - 256, cx0 + 256))
    ov_q = max(1, int(np.ceil(max(H, W) / 512)))
    tile_h = H // ov_q
    cols = 4
    plate = Image.new("RGB", (8 + cols * (512 + 8) + 300,
                              40 + 4 * (max(tile_h, 512) + 30)),
                      (248, 246, 240))
    dr = ImageDraw.Draw(plate)
    dr.text((10, 8), f"CASE {case} - A/B/C candidates (rev-2 std): "
            "overview | 1:1 crop | drainage overlay | low-freq diff",
            font=f18, fill=(0, 0, 0))
    rows = [("base", z0, None)] + [(c, results[c], chans[c])
                                   for c in ("A", "B", "C")]
    for ri, (name, zz, chanm) in enumerate(rows):
        y_off = 40 + ri * (max(tile_h, 512) + 30)
        hs = hillshade(zz, step)
        ov = Image.fromarray(hs[::ov_q, ::ov_q]).convert("RGB")
        plate.paste(ov, (8, y_off))
        c1 = Image.fromarray(hillshade(zz[crop], step)).convert("RGB")
        plate.paste(c1, (8 + (512 + 8), y_off))
        # drainage overlay on 1:1 crop
        c2 = np.stack([hillshade(zz[crop], step)] * 3, -1)
        if chanm is not None:
            c2[chanm[crop]] = (30, 90, 220)
        else:
            base_net, base_chan = F5.network_stats(z0, geom, outlets, 40.0)
            c2[base_chan[crop]] = (30, 90, 220)
        plate.paste(Image.fromarray(c2), (8 + 2 * (512 + 8), y_off))
        lf = ndimage.gaussian_filter(zz.astype(np.float64) - z0, 20)[crop]
        lfi = np.zeros((512, 512, 3), np.uint8)
        lfi[..., 0] = np.clip(127 + lf * 2.0, 0, 255)
        lfi[..., 2] = np.clip(127 - lf * 2.0, 0, 255)
        lfi[..., 1] = 127
        plate.paste(Image.fromarray(lfi), (8 + 3 * (512 + 8), y_off))
        dr.text((10, y_off + max(tile_h, 512) + 4), name, font=f18,
                fill=(0, 0, 0))
    # metrics text block + cross-section
    tx = 8 + 4 * (512 + 8)
    ty = 40
    dr.text((tx, ty), "F5 summary", font=f18, fill=(0, 0, 0))
    ty += 26
    for cand in ("A", "B", "C"):
        mm = metrics[cand]
        g = mm["texture"].get("mountain") or mm["texture"]["all_land"]
        k = list(g)[0]
        dr.text((tx, ty), f"{cand}: gain[{k}]="
                f"{g[k]['gain']} net={mm['network']['outlet_connected_frac']}"
                f" pits={mm['hygiene']['new_interior_pits']}"
                f" prot={'OK' if mm['hygiene']['protected_bitexact'] else 'X'}",
                font=f13, fill=(0, 0, 0))
        ty += 18
    ty += 8
    dr.text((tx, ty), "cross-section (crop midline):", font=f13,
            fill=(0, 0, 0))
    ty += 16
    sect_w, sect_h = 280, 120
    for i, (name, zz, _) in enumerate(rows):
        prof = zz[crop][256, :]
        p = (prof - prof.min()) / max(np.ptp(prof), 1e-9)
        pts = [(tx + int(j / 512 * sect_w), ty + sect_h
                - int(p[j] * (sect_h - 10))) for j in range(0, 512, 2)]
        col = [(120, 120, 120), (200, 60, 40), (40, 110, 200),
               (40, 160, 60)][i]
        dr.line(pts, fill=col, width=1)
    ty += sect_h + 8
    for i, name in enumerate(("base", "A", "B", "C")):
        col = [(120, 120, 120), (200, 60, 40), (40, 110, 200),
               (40, 160, 60)][i]
        dr.rectangle([tx + i * 66, ty, tx + i * 66 + 14, ty + 10],
                     fill=col)
        dr.text((tx + i * 66 + 18, ty - 2), name, font=f13, fill=(0, 0, 0))
    plate.save(cdir / f"{case}_abc_plate.png")
    plate.save(PUB / f"{case}_abc_plate_v1.png")
    print(f"CASE_OK {case}: candidates A/B/C written; "
          + "; ".join(f"{c}: pits="
                      f"{metrics[c]['hygiene']['new_interior_pits']}"
                      f" prot_ok={metrics[c]['hygiene']['protected_bitexact']}"
                      for c in ("A", "B", "C")))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", required=True)
    run_case(ap.parse_args().case)
