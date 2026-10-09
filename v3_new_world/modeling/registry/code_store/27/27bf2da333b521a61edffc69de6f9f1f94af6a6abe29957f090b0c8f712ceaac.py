#!/usr/bin/env python3
"""
l3_uplift_field_v1.py -- Stage C of the terrain-detail architecture (§C; R84-2, R85; derivation 46): per sheet, the
DIMENSIONLESS fields the Stage D landscape-evolution driver consumes. Magnitudes (U0 in m/yr, K_alp) are Stage D's
pilot candidates; this stage fixes the SHAPES and the family structure only.

    python l3_uplift_field_v1.py --slug lp --part <partition_20260924_v17_<slug> dir> --out <new dir>

Outputs <slug>_uplift_field.npz:
  u_shape   float32 0..1   relative uplift (0 outside mountain/hill classes)
  k_mult    float32        erodibility multiplier on K_alp (1 = alpine)
  z_start   float32 m      the LOW START: inside mountain/hill classes base + 0.12 x (dome - base) + 5 m noise;
                           elsewhere the heights of record (partition v17's shore-adjusted heights)
  ceiling   float32 m      per range: the v13 envelope (R18/R22/ADQ-14; R85 ADQ-75: the height the peaks reach);
                           lones: the record summit height per lone (one summit, the authored identity); hills: record + 100 m (R19
                           variance); inf elsewhere
  family    uint8          district class code per pixel (mountain pixels in non-mountain blocks take the nearest
                           mountain-family block)
  protect   bool           never moves: water/fjord/lake/channel classes, the v13 protection bits (lakes, channels,
                           rift floor + rim, cliff arcs, authored passes, margins)
  outlets   bool           sea/fjord/lake + the sheet border
  glacial   bool           the district glacial flag (Stage E, ADQ-83)
plus <slug>_uplift_table.json (per range / lone: family mix, envelope, base, prior stats) and a plate of every field.

Family recipes (architecture §C table; each number a candidate judged on the Stage D plates against Stage A):
  p = the v13 dome of the pixel's component normalised to 0..1 (base = component minimum, top = maximum);
  q = distance from the component edge normalised to 0..1 (the medial axis at 1)
  alpine D01 / fjord D08     0.15 + 0.85 p^1.5            k 1.0     + fabric +-0.12 along OP-STRUCT theta
  himalayan D10              front-loaded: (0.6 + 0.4 exp(-((q - 0.2)/0.12)^2)) x smoothstep(q / 0.08)   k 1.0 + fabric
                             ONE-SIDED where polarity is recorded (R87-3, POLARITY): t = 0 at the hinterland side,
                             1 at the front side; (0.6 + 0.4 exp(-((t - 0.8)/0.12)^2)) x smoothstep(q / 0.08)
  cordillera D11             q^1.2 (single crest on the medial axis)   k 1.0   (windward asymmetry DEFERRED: needs the
                                                                               winds decision, ADQ-67..69)
  trellis D02                (0.15 + 0.85 p) x (1 + 0.5 cos(2 pi u / 12 km)), u across theta    k 0.7
  dissected D03              0.4 + 0.6 p^0.7               k 3.0
  basin-and-range D16        (0.2 + 0.8 max(0, sin(2 pi u / 28 km))^0.7) x (0.3 + 0.7 p)      k 1.0
  rift highlands D04         0.15 + 0.85 p                 k 1.0
  plateau D05                min(p, 0.7) / 0.7             k 0.5 on the top (p > 0.7), 2.0 on the rim (0.3 < p <= 0.7)
  rocky coast D09            0.5 x (0.15 + 0.85 p^1.5)     k 1.0
  lone (class 5)             0.15 + 0.85 p^1.5 of the lone's own dome   k 1.0   (ceiling = the record summit height)
  hill (class 6)             0.3 x (0.15 + 0.85 p)         k 2.0
The fold wavelength (12 km) and the basin-and-range block spacing (28 km) are declared defaults (Appalachian
Valley-and-Ridge ridge spacing ~5-15 km; Basin and Range horst spacing ~25-35 km), candidates on the plates.
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_districts_loader_v1 as DL
import cearoi_noise_v1 as NZ
import cearoi_render_v1 as RD
import cearoi_sheet_geom_v2 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
BLOCK = 96
MOUNTAIN_FAMILY_CODES = (1, 2, 3, 4, 5, 8, 9, 10, 11, 16)
FAMILY_NAME = {0: "plain_humid", 1: "alpine", 2: "trellis", 3: "dissected", 4: "rift", 5: "plateau", 6: "plain_humid",
               7: "lake_lowland", 8: "fjord", 9: "rocky_coast", 10: "himalayan", 11: "cordillera", 12: "piedmont",
               13: "intermontane", 14: "shield_lakes", 15: "river_mouth", 16: "basin_range"}
K_MULT = {1: 1.0, 2: 0.7, 3: 3.0, 4: 1.0, 5: 1.0, 8: 1.0, 9: 1.0, 10: 1.0, 11: 1.0, 16: 1.0}
FABRIC_FAMS = (1, 8, 10)
FABRIC_AMP, FOLD_KM, BR_KM = 0.12, 12.0, 28.0
P_LAKE, P_CHANNEL, P_RIFT_FLOOR, P_RIFT_RIM, P_CLIFF, P_PASS, P_MARGIN = 1, 2, 4, 8, 16, 32, 64
# R87-3 (ADQ-88): himalayan front on the DOWNGOING-plate side, hinterland shelf behind it -- where polarity is recorded.
#   ("azimuth", deg): the hinterland lies toward this map azimuth (0 = north/up, 90 = east/right)
#   ("toward_instance", i): the hinterland lies toward district instance i's centroid
POLARITY = {
    "lp": {8: ("azimuth", 270.0)},               # R35 + R87-3: Lishan subducting west under Palantine -> front east, shelf west
    "arisca_ulthwain": {18: ("toward_instance", 3)},   # author round 3: the Y-system is the FRONT, E003 its high-plain hinterland
}


def v13_dir(slug):
    return RF / {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(slug, "heights_v13_20260920_v3")


def blocks_to_px(blk, H, W):
    a = np.kron(blk, np.ones((BLOCK, BLOCK), blk.dtype))
    return np.pad(a, ((0, max(0, H - a.shape[0])), (0, max(0, W - a.shape[1]))), mode="edge")[:H, :W]


def comp_norm(z13, lab, n):
    """Per-component dome normalisation p (0..1) and edge-distance normalisation q (0..1)."""
    idx = np.arange(n + 1)
    lo = ndimage.minimum(z13, lab, idx); hi = ndimage.maximum(z13, lab, idx)
    ok = lab > 0
    p = np.zeros(z13.shape, np.float32)
    p[ok] = np.clip((z13[ok] - lo[lab[ok]]) / np.maximum(hi[lab[ok]] - lo[lab[ok]], 1.0), 0, 1)
    dt = ndimage.distance_transform_edt(ok)
    dmax = ndimage.maximum(dt, lab, idx)
    q = np.zeros(z13.shape, np.float32)
    q[ok] = np.clip(dt[ok] / np.maximum(dmax[lab[ok]], 1.0), 0, 1)
    return p, q, lo, hi


def smoothstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--part", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    slug, part, out = a.slug, Path(a.part), Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    P = np.load(part / f"{slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    z_rec = np.load(part / f"{slug}_elev_feathered.npy").astype(np.float32)
    H, W = cls.shape
    dy, dx = SG.sheet_geom(slug).mean_step_km()
    px = 0.5 * (dy + dx)
    h13 = v13_dir(slug)
    z13 = np.load(h13 / f"{slug}_elev_v13.npy").astype(np.float32)
    aux = np.load(h13 / f"{slug}_elev_v13_aux.npz")
    v13rep = json.loads((h13 / f"{slug}_elev_v13.json").read_text(encoding="utf-8"))
    rz = np.load(RF / f"ranges_20260918_v3/{slug}_ranges.npz")
    owner = rz["owner"]
    rng_c, lone_c, hill_c = cls == 4, cls == 5, cls == 6
    # ---- protection and outlets
    protect = (aux["protect"] > 0) | np.isin(cls, (0, 1, 2, 3)) | (lake_id > 0)
    outlets = np.isin(cls, (0, 1, 2))
    outlets[0, :] = outlets[-1, :] = outlets[:, 0] = outlets[:, -1] = True
    outlets &= ~(protect & ~np.isin(cls, (0, 1, 2)))
    # ---- families: district blocks; mountain pixels outside mountain-family blocks take the nearest one
    dl = DL.load_districts(slug, purpose="terrain")
    dblk = dl["district"].astype(np.uint8)
    mfam_blk = np.isin(dblk, MOUNTAIN_FAMILY_CODES)
    if mfam_blk.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~mfam_blk, return_indices=True)
        near_blk = dblk[iy, ix]
    else:
        near_blk = np.ones_like(dblk)
    fam_blk_m = np.where(mfam_blk, dblk, near_blk)
    fam_px = blocks_to_px(dblk, H, W)
    fam_m_px = blocks_to_px(fam_blk_m, H, W)
    mtn_all = rng_c | lone_c | hill_c
    family = np.where(mtn_all, fam_m_px, fam_px).astype(np.uint8)
    glacial = blocks_to_px(dl["glacial"].astype(np.uint8), H, W).astype(bool)
    st = np.load(RF / f"opstruct_20260920_v1/{slug}_struct.npz", allow_pickle=True)
    th = ndimage.gaussian_filter(blocks_to_px(st["theta_deg"].astype(np.float32), H, W), 24).astype(np.float32)
    # ---- priors per component
    lab_r, n_r = ndimage.label(rng_c, np.ones((3, 3), bool))
    p_r, q_r, lo_r, hi_r = comp_norm(z13, lab_r, n_r)
    lab_l, n_l = ndimage.label(lone_c, np.ones((3, 3), bool))
    p_l, q_l, lo_l, hi_l = comp_norm(z13, lab_l, n_l)
    lab_h, n_h = ndimage.label(hill_c, np.ones((3, 3), bool))
    p_h, q_h, lo_h, hi_h = comp_norm(z13, lab_h, n_h)
    # coordinate across the structure (for the fold / block families), km
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    thr = np.radians(th)
    u_km = (-np.sin(thr) * X * dx + np.cos(thr) * Y * dy).astype(np.float32)
    del Y, X, thr
    u = np.zeros((H, W), np.float32)
    k = np.ones((H, W), np.float32)
    # ranges by family
    polar_rec = []
    for code in MOUNTAIN_FAMILY_CODES:
        m = rng_c & (family == code)
        if not m.any():
            continue
        p, q = p_r[m], q_r[m]
        if code in (1, 8):
            s = 0.15 + 0.85 * p ** 1.5
        elif code == 10:
            s = (0.6 + 0.4 * np.exp(-((q - 0.2) / 0.12) ** 2)) * smoothstep(q / 0.08)
        elif code == 11:
            s = q ** 1.2
        elif code == 2:
            s = (0.15 + 0.85 * p) * (1 + 0.5 * np.cos(2 * np.pi * u_km[m] / FOLD_KM)) / 1.5
        elif code == 3:
            s = 0.4 + 0.6 * p ** 0.7
        elif code == 16:
            s = (0.2 + 0.8 * np.maximum(0, np.sin(2 * np.pi * u_km[m] / BR_KM)) ** 0.7) * (0.3 + 0.7 * p)
        elif code == 5:
            s = np.minimum(p, 0.7) / 0.7
        elif code == 9:
            s = 0.5 * (0.15 + 0.85 * p ** 1.5)
        else:                                                  # 4 rift highlands
            s = 0.15 + 0.85 * p
        u[m] = s
        if code == 10 and POLARITY.get(slug):
            inst_px = blocks_to_px(dl["instance"].astype(np.int32), H, W)
            for inst_id, (kind, val) in POLARITY[slug].items():
                mi = m & (inst_px == inst_id)
                if not mi.any():
                    continue
                if kind == "azimuth":
                    az = np.radians(val); hy, hx = -np.cos(az), np.sin(az)       # map: y down
                else:
                    iy_, ix_ = np.nonzero(dl["instance"] == val); jy_, jx_ = np.nonzero(dl["instance"] == inst_id)
                    hy, hx = iy_.mean() - jy_.mean(), ix_.mean() - jx_.mean()
                    nrm = max(np.hypot(hy, hx), 1e-9); hy, hx = hy / nrm, hx / nrm
                yy_, xx_ = np.nonzero(mi)
                proj = -(yy_ * hy + xx_ * hx)                      # increases toward the FRONT (away from the hinterland)
                labs = lab_r[yy_, xx_]
                t = np.zeros(proj.shape, np.float64)
                for lb in np.unique(labs):
                    k_ = labs == lb
                    lo_, hi_ = proj[k_].min(), proj[k_].max()
                    t[k_] = (proj[k_] - lo_) / max(hi_ - lo_, 1.0)
                qq = q_r[yy_, xx_]
                u[yy_, xx_] = (0.6 + 0.4 * np.exp(-((t - 0.8) / 0.12) ** 2)) * smoothstep(qq / 0.08)
                polar_rec.append(dict(instance=int(inst_id), rule=[kind, val], px=int(mi.sum()),
                                      hinterland_unit_yx=[round(float(hy), 3), round(float(hx), 3)]))
        kk = np.full(p.shape, K_MULT[code], np.float32)
        if code == 5:
            kk = np.where(p > 0.7, 0.5, np.where(p > 0.3, 2.0, 1.0)).astype(np.float32)
        k[m] = kk
    u[lone_c] = 0.15 + 0.85 * p_l[lone_c] ** 1.5
    u[hill_c] = 0.3 * (0.15 + 0.85 * p_h[hill_c])
    k[hill_c] = 2.0
    # secondary structure: non-periodic fabric stretched along theta (coherence-weighted) in alpine/fjord/himalayan
    fab = NZ.value_noise((H, W), 12.0 / px, slug, "uplift_field_v1", "fabric", octaves=3).astype(np.float32)
    fab = (fab - fab.mean()) / max(float(fab.std()), 1e-9)
    coh = np.clip(blocks_to_px(st["coherence"].astype(np.float32), H, W), 0, 1)
    fm = mtn_all & np.isin(family, FABRIC_FAMS)
    u[fm] *= (1.0 + FABRIC_AMP * np.clip(fab[fm], -2, 2) * (0.5 + 0.5 * coh[fm]))
    u = np.clip(u, 0, None)
    u[protect] = 0.0
    k[protect] = 1.0
    # ---- low start inside the mountain/hill classes
    zs = z_rec.copy()
    noise5 = 5.0 * NZ.value_noise((H, W), 3.0, slug, "uplift_field_v1", "seed", octaves=2).astype(np.float32)
    for lab, lo, mask in ((lab_r, lo_r, rng_c), (lab_l, lo_l, lone_c), (lab_h, lo_h, hill_c)):
        mm = mask & ~protect
        base = lo[lab[mm]].astype(np.float32)
        zs[mm] = base + 0.12 * (z13[mm] - base) + noise5[mm]
    # ---- ceilings
    ceiling = np.full((H, W), np.inf, np.float32)
    for rid_s, e in v13rep.get("envelopes", {}).items():
        ceiling[(owner == int(rid_s)) & rng_c] = np.float32(e)
    # lones: the record SUMMIT (a scalar per lone), not the record dome -- capping at the dome flat-topped the
    # lones into several summits in the Stage D sanity run (and proof v7); the driver rescales each lone's maximum
    # to this summit, so exactly one cell per lone sits at it
    if n_l:
        lone_top = ndimage.maximum(z_rec, lab_l, np.arange(n_l + 1)).astype(np.float32)
        ceiling[lone_c] = lone_top[lab_l[lone_c]]
    ceiling[hill_c] = z_rec[hill_c] + 100.0
    unowned = rng_c & ~np.isfinite(ceiling)
    if unowned.any():                                        # range pixels without an owner envelope: their record
        ceiling[unowned] = z_rec[unowned]
    # ---- table
    table = []
    for rid_s, e in v13rep.get("envelopes", {}).items():
        m = (owner == int(rid_s)) & rng_c
        if not m.any():
            continue
        fams, cnt = np.unique(family[m], return_counts=True)
        table.append(dict(range_id=int(rid_s), px=int(m.sum()), envelope_m=float(e),
                          family_mix={FAMILY_NAME[int(f)]: round(int(c) / int(m.sum()), 3) for f, c in zip(fams, cnt)},
                          u_mean=round(float(u[m].mean()), 3), k_mean=round(float(k[m].mean()), 3),
                          record_p99_m=round(float(np.percentile(z_rec[m], 99)), 1),
                          start_mean_m=round(float(zs[m].mean()), 1), record_mean_m=round(float(z_rec[m].mean()), 1)))
    out.mkdir(parents=True)
    np.savez_compressed(out / f"{slug}_uplift_field.npz", u_shape=u.astype(np.float32), k_mult=k.astype(np.float32),
                        z_start=zs.astype(np.float32), ceiling=ceiling, family=family, protect=protect, outlets=outlets,
                        glacial=glacial)
    fam_counts = {FAMILY_NAME[int(f)]: int(c) for f, c in zip(*np.unique(family[mtn_all], return_counts=True))}
    rep = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()),
               authority="R84-2, R85 (architecture §C; ADQ-75 envelope = crest height)", derivation="46_uplift_field.md",
               inputs=dict(partition=part.name, v13=h13.name, ranges="ranges_20260918_v3", opstruct="opstruct_20260920_v1",
                           districts="cearoi_districts_loader_v1 (terrain)"),
               constants=dict(fabric_amp=FABRIC_AMP, fold_km=FOLD_KM, basin_range_km=BR_KM, k_mult=K_MULT, start_frac=0.12,
                              start_noise_m=5.0, hill_ceiling_over_record_m=100.0),
               seeds=dict(keys=[slug, "uplift_field_v1", "fabric|seed"], generator="cearoi_noise_v1.value_noise"),
               counts=dict(range_px=int(rng_c.sum()), lone_px=int(lone_c.sum()), hill_px=int(hill_c.sum()),
                           protect_px=int(protect.sum()), glacial_mtn_px=int((glacial & mtn_all).sum()),
                           unowned_range_px=int(unowned.sum()), family_px=fam_counts),
               himalayan_polarity=polar_rec,
               himalayan_instances_symmetric=sorted({int(v) for v in np.unique(blocks_to_px(dl['instance'].astype(np.int32), H, W)[rng_c & (family == 10)])} - {r_['instance'] for r_ in polar_rec}),
               ranges=table)
    (out / f"{slug}_uplift_table.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    # ---- plate: family | u_shape | k_mult | z_start | ceiling-over-start | protect, at 1/f
    f = max(1, int(np.ceil(max(H, W) / 900)))
    s = (slice(0, H, f), slice(0, W, f))
    rng = np.random.default_rng(0)
    pal = (rng.integers(40, 230, (256, 3))).astype(np.uint8); pal[0] = (235, 235, 235)
    famimg = pal[np.where(mtn_all, family, 0)[s]]
    def gray(v, lo, hi):
        g = np.clip((v - lo) / max(hi - lo, 1e-9), 0, 1)
        return (np.stack([g] * 3, -1) * 255).astype(np.uint8)
    head_u = gray(u[s], 0, 1.1)
    km = gray(np.log2(np.maximum(k[s], 0.1)), -1.5, 1.8)
    zst = RD.render(zs[s], px * f, cls[s], lake_id[s])
    cf = np.where(np.isfinite(ceiling), ceiling - zs, 0)[s]
    cimg = gray(cf, 0, 7000)
    pimg = np.where(protect[s][..., None], np.array([200, 60, 60], np.uint8), np.array([245, 245, 245], np.uint8)).astype(np.uint8)
    tiles = [("family (mountain/hill px)", famimg), ("u_shape 0..1", head_u), ("k_mult (log2)", km),
             ("z_start (low start)", zst), ("ceiling - start (0..7 km)", cimg), ("protect", pimg)]
    th_, tw_ = famimg.shape[:2]
    canvas = Image.new("RGB", (3 * (tw_ + 8), 2 * (th_ + 22) + 30), (250, 250, 250)); d = ImageDraw.Draw(canvas)
    d.text((6, 6), f"Stage C uplift fields, {slug} (1/{f} scale): the shapes Stage D consumes; magnitudes are Stage D's candidates",
           fill=(10, 10, 10))
    for i, (lab_, im) in enumerate(tiles):
        r_, c_ = divmod(i, 3)
        x0, y0 = c_ * (tw_ + 8), 30 + r_ * (th_ + 22)
        canvas.paste(Image.fromarray(im), (x0, y0 + 18)); d.text((x0 + 4, y0 + 3), lab_, fill=(10, 10, 10))
    canvas.save(out / f"{slug}_uplift_field_plate.png")
    print(json.dumps(rep["counts"], indent=0))
    print(f"{len(table)} ranges tabled; wrote {out}")


if __name__ == "__main__":
    main()
