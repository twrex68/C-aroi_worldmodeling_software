#!/usr/bin/env python3
"""
l3_uplift_field_v5.py -- v4 with the diffusion multipliers CALIBRATED by the ADQ-96 sweep (alpine base D 0.3:
himalayan x2.7, Andean x2.3; others unchanged).

l3_uplift_field_v4.py -- v3 with the polar flattening (R8, R15-4, R6-1) applied to the range ceilings, and
sheet-tag atlas ids for promoted ranges.

l3_uplift_field_v3.py -- v2 + promoted ranges (--ranges, --extra promotion.json) and the Kethara-type fjord
zone (--fjord-zone: lone/hill stamps in the zone take the fjord family; intensity stored as fjord_intensity).

l3_uplift_field_v2.py -- Stage C v2 (derivation 46 §v2; R89 + the author's carving direction of 2026-09-25):
v1's uplift / start / ceiling / protect fields, with

 1. FAMILY PER RANGE FROM THE RULING (range_types_ruled_v2): each circled range takes its ruled type; its lone and hill
    pixels take the family of the nearest range (v1's district rule where no range lies within LONE_REACH_KM).
 2. FRONTS from the ruled bearings, for every type that has one (collision: thrust front on the downgoing side with the
    hinterland shelf behind; Andean: crest shifted toward the trench, steep front; rift shoulder: escarpment facing the
    rift; alpine with a front: a mild asymmetry). t = 0 on the back side, 1 on the front side, per range.
 3. CARVING THAT VARIES BY MOUNTAIN TYPE (the author: "make sure there are some different random seeds and directions and
    that you vary channel carving and dendritic nature slightly by mountain TYPE"):
      acc_crit_km2  channel-initiation area per pixel (valley spacing / how dendritic): CARVE[family][0]; lones 0 (they
                    incise freely: acc > 0 made them mesas, R88 sweep); hills HILL_ACC
      d_mult        hillslope diffusivity multiplier per pixel (rounded vs sharp): CARVE[family][1]
      k_mult        v1's family erodibility x (1 + amp * n), n = unit noise SEEDED PER RANGE (keys slug, 'carve', range id)
                    and STRETCHED along that range's valley direction: across the range axis for transverse-valley types
                    (himalayan, Andean, rift, alpine), along it for trellis; amp and stretch = CARVE[family][2:4].
    Every number is a candidate judged on the Stage D plates against Stage A.

    python l3_uplift_field_v2.py --slug lp --part <partition dir> --ruled <range_types_ruled dir> --atlas <range_atlas dir> --out <dir>
Outputs <slug>_uplift_field.npz (v1's fields + acc_crit_km2, d_mult), <slug>_uplift_table.json, plate.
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
import cearoi_seeds_v1 as SS
import cearoi_sheet_geom_v2 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SEED = 20260918
SHEET_TAG = {"lp": "LP", "ela_tarem": "ET", "alturasia": "AL", "arisca_ulthwain": "AU", "kal_torith": "KT", "kal_ushar": "KU", "karas_guran": "KG", "kethara": "KE", "maris": "MA", "polnaria": "PO", "sironia": "SI"}
BLOCK = 96
LONE_REACH_KM = 400.0
FAMILY_NAME = {1: "alpine", 2: "trellis", 3: "dissected", 4: "rift_shoulder", 5: "plateau", 8: "fjord", 9: "rocky_coast",
               10: "himalayan", 11: "andean", 16: "basin_range", 17: "old_glaciated", 18: "volcanic"}
MOUNTAIN_FAMILY_CODES = tuple(FAMILY_NAME)
# family: (acc_crit km2, D multiplier, K-noise amplitude, stretch, valley direction 'across'|'along'|'none', K multiplier)
CARVE = {1: (10.0, 1.0, 0.15, 3.0, "across", 1.0),
         10: (14.0, 2.7, 0.25, 4.0, "across", 1.0),   # d_mult calibrated (ADQ-96): effective D 0.8 at alpine 0.3
         11: (8.0, 2.3, 0.20, 3.0, "across", 1.0),    # d_mult calibrated (ADQ-96): effective D ~0.7
         3: (6.0, 1.6, 0.05, 1.5, "none", 3.0),
         4: (12.0, 1.0, 0.20, 3.0, "across", 1.0),
         5: (16.0, 0.6, 0.10, 2.0, "none", 1.0),
         2: (12.0, 1.0, 0.50, 6.0, "along", 0.7),
         16: (20.0, 1.2, 0.30, 4.0, "along", 1.0),
         8: (10.0, 1.0, 0.15, 3.0, "across", 1.0),
         9: (10.0, 1.0, 0.10, 2.0, "none", 1.0),
         17: (12.0, 1.3, 0.10, 2.0, "none", 0.8),
         18: (6.0, 0.8, 0.00, 1.0, "none", 0.5)}
HILL_ACC, HILL_D, HILL_K = 6.0, 1.3, 2.0
NOISE_WL_KM = 20.0


def blocks_to_px(blk, H, W):
    a = np.kron(blk, np.ones((BLOCK, BLOCK), blk.dtype))
    return np.pad(a, ((0, max(0, H - a.shape[0])), (0, max(0, W - a.shape[1]))), mode="edge")[:H, :W]


def smoothstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def comp_norm(z13, mask):
    """p (dome 0..1) and q (edge distance 0..1) over one mask."""
    ys, xs = np.nonzero(mask)
    lo, hi = float(z13[mask].min()), float(z13[mask].max())
    p = np.clip((z13[mask] - lo) / max(hi - lo, 1.0), 0, 1)
    dt = ndimage.distance_transform_edt(mask)[mask]
    q = np.clip(dt / max(dt.max(), 1.0), 0, 1)
    return ys, xs, p, q, lo


def asym_peak(t, peak, w_back, w_front):
    w = np.where(t < peak, w_back, w_front)
    return np.exp(-((t - peak) / w) ** 2)


def aniso_noise(shape, bearing_deg, wl_px, stretch, rng):
    """Unit-std noise elongated along map bearing `bearing_deg` (0 = north/up, 90 = east/right) by `stretch`."""
    H, W = shape
    pad = int(3 * wl_px) + 8
    base = ndimage.gaussian_filter(rng.standard_normal((H + 2 * pad, W + 2 * pad)).astype(np.float32), max(wl_px / 4, 0.8))
    b = np.radians(bearing_deg)
    ey, ex = -np.cos(b), np.sin(b)                     # unit vector of the bearing in native (y down, x right)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    Y -= H / 2; X -= W / 2
    along = Y * ey + X * ex; across = -Y * ex + X * ey
    yy = across + H / 2 + pad; xx = along / stretch + W / 2 + pad
    f = ndimage.map_coordinates(base, [yy, xx], order=1, mode="reflect")
    return (f - f.mean()) / max(float(f.std()), 1e-9)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--part", required=True)
    ap.add_argument("--ruled", required=True)
    ap.add_argument("--atlas", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ranges", default=None)
    ap.add_argument("--extra", nargs="*", default=[])
    ap.add_argument("--fjord-zone", default=None)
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
    h13 = RF / {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(slug, "heights_v13_20260920_v3")
    z13 = np.load(h13 / f"{slug}_elev_v13.npy").astype(np.float32)
    aux = np.load(h13 / f"{slug}_elev_v13_aux.npz")
    v13rep = json.loads((h13 / f"{slug}_elev_v13.json").read_text(encoding="utf-8"))
    rdir = Path(a.ranges) if a.ranges else RF / "ranges_20260918_v3"
    owner = np.load(rdir / f"{slug}_ranges.npz")["owner"]
    extra = []
    for e_ in a.extra:
        extra += json.loads(Path(e_).read_text(encoding="utf-8"))["ranges"]
    ruled = {r["range_id"]: r for r in json.loads((Path(a.ruled) / "range_types_ruled.json").read_text(encoding="utf-8"))["ranges"]
             if r["sheet"] == slug}
    geo = {r["range_id"]: r for r in json.loads((Path(a.atlas) / "range_atlas.json").read_text(encoding="utf-8"))["sheets"][slug]["ranges"]}
    for r_ in extra:
        ruled[r_["range_id"]] = dict(range_id=r_["range_id"], atlas_id=f"{SHEET_TAG[slug]}-R{r_['range_id']:02d}", type=r_["type"],
                                     family_code=r_["family_code"], front_bearing_deg=r_["front_bearing_deg"], provisional=False)
        geo[r_["range_id"]] = dict(axis_bearing_deg=r_["axis_bearing_deg"])
    rng_c, lone_c, hill_c = cls == 4, cls == 5, cls == 6
    mtn_all = rng_c | lone_c | hill_c
    protect = (aux["protect"] > 0) | np.isin(cls, (0, 1, 2, 3)) | (lake_id > 0)
    outlets = np.isin(cls, (0, 1, 2)); outlets[0, :] = outlets[-1, :] = outlets[:, 0] = outlets[:, -1] = True
    outlets &= ~(protect & ~np.isin(cls, (0, 1, 2)))
    # ---- families: ruled per range; lones/hills from the nearest range (district fallback beyond LONE_REACH_KM)
    fam_rng = np.zeros((H, W), np.uint8)
    for rid, r in ruled.items():
        fam_rng[(owner == rid) & rng_c] = r["family_code"]
    have = fam_rng > 0
    d_r, (iy, ix) = ndimage.distance_transform_edt(~have, sampling=(dy, dx), return_indices=True)
    fam_near = fam_rng[iy, ix]
    rid_near = np.where(have, owner, 0)[iy, ix]
    del iy, ix
    dl = DL.load_districts(slug, purpose="terrain")
    dblk = dl["district"].astype(np.uint8)
    dfam = blocks_to_px(dblk, H, W)
    fallback = np.where(np.isin(dfam, MOUNTAIN_FAMILY_CODES), dfam, 1).astype(np.uint8)
    family = np.where(rng_c, fam_rng, np.where(mtn_all & (d_r <= LONE_REACH_KM), fam_near, np.where(mtn_all, fallback, dfam))).astype(np.uint8)
    family[rng_c & (fam_rng == 0)] = fallback[rng_c & (fam_rng == 0)]          # circled ranges without a ruled row
    glacial = blocks_to_px(dl["glacial"].astype(np.uint8), H, W).astype(bool)
    fjord_int = np.zeros((H, W), np.float32)
    if a.fjord_zone:
        fz = np.load(a.fjord_zone); q_ = int(fz["q"])
        zq = np.kron(fz["zone"].astype(np.uint8), np.ones((q_, q_), np.uint8))[:H, :W].astype(bool)
        iq = np.kron(fz["intensity"].astype(np.float32), np.ones((q_, q_), np.float32))[:H, :W]
        zq = np.pad(zq, ((0, H - zq.shape[0]), (0, W - zq.shape[1]))); iq = np.pad(iq, ((0, H - iq.shape[0]), (0, W - iq.shape[1])))
        family[(lone_c | hill_c) & zq] = 8
        fjord_int = np.where(zq, iq, 0).astype(np.float32)
    # ---- uplift shapes per range (with fronts), lones, hills
    u = np.zeros((H, W), np.float32); k = np.ones((H, W), np.float32)
    acc = np.zeros((H, W), np.float32); dm = np.ones((H, W), np.float32)
    table = []
    for rid in sorted(set(np.unique(owner[rng_c]).tolist()) - {0}):
        m = (owner == rid) & rng_c
        if m.sum() < 20:
            continue
        code = int(np.bincount(family[m]).argmax())
        ys, xs, p, q, lo = comp_norm(z13, m)
        rr = ruled.get(rid, {}); front = rr.get("front_bearing_deg")
        if front is not None:
            b = np.radians(front); fy, fx = -np.cos(b), np.sin(b)
            proj = ys * fy + xs * fx
            t = (proj - proj.min()) / max(proj.max() - proj.min(), 1.0)
        else:
            t = None
        if code in (1, 8, 9):
            s = 0.15 + 0.85 * p ** 1.5
            if code == 9:
                s = 0.5 * s
            if t is not None:
                s = 0.5 * s + 0.5 * asym_peak(t, 0.6, 0.35, 0.2) * smoothstep(q / 0.08)
        elif code == 10:
            s = ((0.6 + 0.4 * np.exp(-((t - 0.8) / 0.12) ** 2)) if t is not None
                 else (0.6 + 0.4 * np.exp(-((q - 0.2) / 0.12) ** 2))) * smoothstep(q / 0.08)
        elif code == 11:
            s = (asym_peak(t, 0.65, 0.35, 0.18) * smoothstep(q / 0.08)) if t is not None else q ** 1.2
        elif code == 4:
            s = (asym_peak(t, 0.85, 0.5, 0.1) * smoothstep(q / 0.08)) if t is not None else 0.15 + 0.85 * p
        elif code == 3:
            s = 0.4 + 0.6 * p ** 0.7
        elif code == 17:
            s = 0.3 + 0.7 * p ** 1.2
        elif code == 18:
            s = 0.1 + 0.9 * p
        elif code == 5:
            s = np.minimum(p, 0.7) / 0.7
        else:
            s = 0.15 + 0.85 * p
        u[ys, xs] = s
        cv = CARVE.get(code, CARVE[1])
        acc[ys, xs] = cv[0]; dm[ys, xs] = cv[1]; k[ys, xs] = cv[5]
        if code == 5:
            k[ys, xs] = np.where(p > 0.7, 0.5, np.where(p > 0.3, 2.0, 1.0))
        # per-range seeded anisotropic erodibility (different seed AND direction per range)
        if cv[2] > 0:
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            axis = float(geo.get(rid, {}).get("axis_bearing_deg", 0.0))
            bear = {"across": axis + 90.0, "along": axis}.get(cv[4], axis)
            nz = aniso_noise((y1 - y0, x1 - x0), bear, NOISE_WL_KM / px, cv[3] if cv[4] != "none" else 1.0,
                             SS.rng(SEED, slug, "uplift_field_v2", "carve", int(rid)))
            k[ys, xs] *= (1.0 + cv[2] * np.clip(nz[ys - y0, xs - x0], -2, 2)).astype(np.float32)
        table.append(dict(range_id=int(rid), atlas_id=rr.get("atlas_id"), family=FAMILY_NAME.get(code, str(code)), code=code,
                          front_bearing_deg=front, provisional=rr.get("provisional"), px=int(m.sum()),
                          acc_crit_km2=cv[0], d_mult=cv[1], k_noise_amp=cv[2], valley_dir=cv[4],
                          seed=SS.feature_seed(SEED, slug, "uplift_field_v2", "carve", int(rid))))
    lab_l, n_l = ndimage.label(lone_c, np.ones((3, 3), bool))
    if n_l:
        lo_l = ndimage.minimum(z13, lab_l, np.arange(n_l + 1)); hi_l = ndimage.maximum(z13, lab_l, np.arange(n_l + 1))
        pl = np.clip((z13[lone_c] - lo_l[lab_l[lone_c]]) / np.maximum(hi_l[lab_l[lone_c]] - lo_l[lab_l[lone_c]], 1.0), 0, 1)
        u[lone_c] = 0.15 + 0.85 * pl ** 1.5
        acc[lone_c] = 0.0
        dm[lone_c] = np.array([CARVE.get(int(c), CARVE[1])[1] for c in range(256)], np.float32)[family[lone_c]]
    lab_h, n_h = ndimage.label(hill_c, np.ones((3, 3), bool))
    if n_h:
        lo_h = ndimage.minimum(z13, lab_h, np.arange(n_h + 1)); hi_h = ndimage.maximum(z13, lab_h, np.arange(n_h + 1))
        ph = np.clip((z13[hill_c] - lo_h[lab_h[hill_c]]) / np.maximum(hi_h[lab_h[hill_c]] - lo_h[lab_h[hill_c]], 1.0), 0, 1)
        u[hill_c] = 0.3 * (0.15 + 0.85 * ph)
        acc[hill_c] = HILL_ACC; dm[hill_c] = HILL_D; k[hill_c] = HILL_K
    # sheet-scale fabric (v1) on alpine / fjord / himalayan / andean
    st = np.load(RF / f"opstruct_20260920_v1/{slug}_struct.npz", allow_pickle=True)
    fab = NZ.value_noise((H, W), 12.0 / px, slug, "uplift_field_v2", "fabric", octaves=3).astype(np.float32)
    fab = (fab - fab.mean()) / max(float(fab.std()), 1e-9)
    coh = np.clip(blocks_to_px(st["coherence"].astype(np.float32), H, W), 0, 1)
    fm = mtn_all & np.isin(family, (1, 8, 10, 11))
    u[fm] *= (1.0 + 0.12 * np.clip(fab[fm], -2, 2) * (0.5 + 0.5 * coh[fm]))
    u = np.clip(u, 0, None); u[protect] = 0.0; k[protect] = 1.0; acc[protect] = 0.0; dm[protect] = 1.0
    # low start and ceilings (v1)
    zs = z_rec.copy()
    noise5 = 5.0 * NZ.value_noise((H, W), 3.0, slug, "uplift_field_v2", "seed", octaves=2).astype(np.float32)
    for mask in (rng_c, lone_c, hill_c):
        lab, n = ndimage.label(mask, np.ones((3, 3), bool))
        if not n:
            continue
        lo = ndimage.minimum(z13, lab, np.arange(n + 1))
        mm = mask & ~protect
        base = lo[lab[mm]].astype(np.float32)
        zs[mm] = base + 0.12 * (z13[mm] - base) + noise5[mm]
    ceiling = np.full((H, W), np.inf, np.float32)
    for rid_s, e in v13rep.get("envelopes", {}).items():
        ceiling[(owner == int(rid_s)) & rng_c] = np.float32(e)
    for r_ in extra:
        ceiling[(owner == r_["range_id"]) & rng_c] = np.float32(r_["envelope_m"])
    # polar flattening on the range ceilings (as v13 applied it to every height)
    if slug == "polnaria":
        taper = np.float32(0.80)
        ceiling[rng_c] *= taper
    else:
        yy_, xx_ = np.nonzero(rng_c)
        la_, _ = SG.sheet_geom(slug).latlon(yy_.astype(np.float64), xx_.astype(np.float64))
        tp_ = (1.0 - 0.15 * np.clip((la_ - 55.0) / (84.9 - 55.0), 0, 1) - 0.15 * np.clip((-la_ - 60.0) / (75.0 - 60.0), 0, 1))
        ceiling[yy_, xx_] = (ceiling[yy_, xx_] * tp_).astype(np.float32)
    if n_l:
        top = ndimage.maximum(z_rec, lab_l, np.arange(n_l + 1)).astype(np.float32)
        ceiling[lone_c] = top[lab_l[lone_c]]
    ceiling[hill_c] = z_rec[hill_c] + 100.0
    unowned = rng_c & ~np.isfinite(ceiling); ceiling[unowned] = z_rec[unowned]
    out.mkdir(parents=True)
    np.savez_compressed(out / f"{slug}_uplift_field.npz", u_shape=u, k_mult=k, z_start=zs, ceiling=ceiling, family=family,
                        protect=protect, outlets=outlets, glacial=glacial, acc_crit_km2=acc, d_mult=dm, fjord_intensity=fjord_int)
    rep = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()),
               authority="R89 (ruled types + fronts); the author 2026-09-25 (carving varies by type, per-range seeds and directions); R85",
               inputs=dict(partition=part.name, ruled=Path(a.ruled).name, atlas=Path(a.atlas).name, v13=h13.name, ranges=rdir.name, extra=[str(e) for e in a.extra], fjord_zone=a.fjord_zone),
               carve_table=CARVE, hills=dict(acc=HILL_ACC, d=HILL_D, k=HILL_K), lone_acc=0.0, noise_wl_km=NOISE_WL_KM,
               lone_reach_km=LONE_REACH_KM, seeds=dict(project=SEED, schema=SS.SEED_SCHEMA, keys=[slug, "uplift_field_v2", "carve", "<range id>"]),
               counts=dict(range_px=int(rng_c.sum()), lone_px=int(lone_c.sum()), hill_px=int(hill_c.sum()),
                           family_px={FAMILY_NAME.get(int(f), str(int(f))): int(c) for f, c in zip(*np.unique(family[mtn_all], return_counts=True))}),
               ranges=table)
    (out / f"{slug}_uplift_table.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    f = max(1, int(np.ceil(max(H, W) / 900))); s = (slice(0, H, f), slice(0, W, f))
    def gray(v, lo_, hi_):
        g = np.clip((v - lo_) / max(hi_ - lo_, 1e-9), 0, 1); return (np.stack([g] * 3, -1) * 255).astype(np.uint8)
    pal = np.random.default_rng(1).integers(40, 230, (256, 3)).astype(np.uint8); pal[0] = (235, 235, 235)
    tiles = [("family", pal[np.where(mtn_all, family, 0)[s]]), ("u_shape", gray(u[s], 0, 1.1)),
             ("k_mult (log2; per-range seeded, directional)", gray(np.log2(np.maximum(k[s], 0.1)), -1.5, 2.0)),
             ("acc_crit km2 (0..20)", gray(acc[s], 0, 20)), ("d_mult (0.5..1.7)", gray(dm[s], 0.5, 1.7)),
             ("z_start", RD.render(zs[s], px * f, cls[s], lake_id[s]))]
    th_, tw_ = tiles[0][1].shape[:2]
    canvas = Image.new("RGB", (3 * (tw_ + 8), 2 * (th_ + 22) + 30), (250, 250, 250)); d = ImageDraw.Draw(canvas)
    d.text((6, 6), f"Stage C v2 {slug}: ruled families + fronts; carving varies by type (acc, D, directional K per range)", fill=(10, 10, 10))
    for i, (lab_, im) in enumerate(tiles):
        r_, c_ = divmod(i, 3); x0, y0 = c_ * (tw_ + 8), 30 + r_ * (th_ + 22)
        canvas.paste(Image.fromarray(im), (x0, y0 + 18)); d.text((x0 + 4, y0 + 3), lab_, fill=(10, 10, 10))
    canvas.save(out / f"{slug}_uplift_field_plate.png")
    print(json.dumps(rep["counts"])); print(len(table), "ranges")


if __name__ == "__main__":
    main()
