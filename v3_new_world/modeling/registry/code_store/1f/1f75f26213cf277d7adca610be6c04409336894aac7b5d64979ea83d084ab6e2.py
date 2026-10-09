#!/usr/bin/env python3
"""
l3_mountain_lem_v5.py -- v4 with the rescale clip widened to [0.2, 5] (exact for n = 1 and linear diffusion:
a rescale by r = growing under r x U); v4's [0.5, 3] left caps where the free relief exceeded 2x the envelope.

l3_mountain_lem_v4.py -- v3 reading Stage C v2's per-type carving fields: acc_crit = --acc-scale x the field
(lones 0 in the field), D = --D x d_mult (--D is the alpine value). Requires a Stage C v2 field.

l3_mountain_lem_v3.py -- v2 on engine v6 with a per-class channel-initiation area (--acc-crit-lone for lone
pixels; lones incise freely to avoid mesa tops) and the lone-identity gate of scorer v4.

l3_mountain_lem_v2.py -- v1 with the family metrics, crest tracking, plate crop and ridge metric on the
MOUNTAIN pixels (range + lone classes): LP's fjord family is lone/hill stamps only, so v1's range-only
measures were empty there.

l3_mountain_lem_v1.py -- Stage D, the mountain landscape-evolution driver (architecture §D; R84-2, R85).

    python l3_mountain_lem_v1.py --slug lp --field <Stage C dir> --out <new dir>
        [--window Y0 X0 H W] --kalp 1e-3 --u0 6e-4 --acc-crit 0 --D 2e-3 --dt 1e5 --max-steps 300 [--tag name]

1. load the Stage C fields (u_shape, k_mult, z_start, ceiling, family, protect, outlets); crop to --window (the
   window border then drains);
2. engine v5 from z_start under U = u0 x u_shape, K = kalp x k_mult, channel initiation acc_crit (km2), diffusion D,
   NO ceiling during growth, stop at BALANCE: the tracked crest p99 grew < 0.1% per step over the last 10 steps
   (cap: max-steps);
3. per-range LINEAR RESCALE about the component base so the crest p99 meets the envelope (exact for n = 1: the
   steady state is proportional to U), guarded: scale clipped to [0.5, 3]; components whose free relief is < 10%
   of the target are left unscaled and flagged (proof v7); lones rescaled so their maximum meets the record
   summit; then the CEILING (envelope / lone record summit / hill cap) -- the cap is the result, its share is gated;
4. protected cells restored bit-exact;
5. gates + report: protection bit-exact; ceiling zero exceedance; at-ceiling share per range < 5%; one summit per
   lone (exactly one cell at the lone's maximum, and that maximum = the record summit +-1 m); outlet-connected fraction (F5
   network at 40 km2); band relief per family vs the Stage A anchor at the nearest scale (ratio reported; the
   gate band is the author's pilot pick); 64-km block-mean change (ADQ-80); step records;
6. plates: fixed-light hillshade (NO per-image stretch: s in [0, 1] mapped linearly) 1:1 crop and the whole
   window at 4x reduction, start | result, beside the family's Stage A Earth window rendered at the SAME km/px
   and the same light; long profile along the steepest-descent path from the highest cell.
Outputs <slug>_lem.npy (the window or sheet heights), report.json, plate PNG.
"""
import argparse
import json
import time
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import c1_dem_anchors_v1 as DA
import cearoi_erosion_v6 as E5
import cearoi_f5_metrics_v1 as F5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_render_v1 as RD

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
ANCH = RF / "dem_anchors_20260924_v1/anchors.json"
ETOPO = RF / "etopo2022_windows_20260924_v1"
FAM_ANCHOR = {1: "alps", 8: "norway_fjords", 10: "himalaya_front", 11: "andes_central", 2: "appalachian_vr",
              3: "allegheny_plateau", 16: "basin_and_range", 4: "ethiopian_rift", 5: "colorado_plateau", 9: "maine_coast"}
BANDS = ((2, 6), (6, 15), (15, 40))


def hs_fixed(z, step_km, exag=1.0):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0 / exag)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return (np.clip(s, 0, 1) * 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--field", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--window", nargs=4, type=int, default=None)
    ap.add_argument("--kalp", type=float, default=1e-3)
    ap.add_argument("--u0", type=float, default=6e-4)
    ap.add_argument("--acc-crit", type=float, default=0.0)
    ap.add_argument("--acc-crit-lone", type=float, default=None)
    ap.add_argument("--acc-scale", type=float, default=1.0)
    ap.add_argument("--D", type=float, default=2e-3)
    ap.add_argument("--dt", type=float, default=1e5)
    ap.add_argument("--max-steps", type=int, default=300)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    slug, out = a.slug, Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    t0 = time.perf_counter()
    F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")
    Hf, Wf = F["u_shape"].shape
    if a.window:
        y0, x0, h, w = a.window
        y1, x1 = min(Hf, y0 + h), min(Wf, x0 + w)
    else:
        y0, x0, y1, x1 = 0, 0, Hf, Wf
    sl = (slice(y0, y1), slice(x0, x1))
    u = F["u_shape"][sl].astype(np.float64); km = F["k_mult"][sl].astype(np.float64)
    zs = F["z_start"][sl].astype(np.float32); ceil = F["ceiling"][sl].astype(np.float64)
    fam = F["family"][sl]; prot = F["protect"][sl].copy(); outl = F["outlets"][sl].copy()
    H, W = u.shape
    if a.window:
        outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
    part = json.loads((Path(a.field) / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls = P["cls"][sl]
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy")[sl].astype(np.float32)
    owner = np.load(RF / "ranges_20260918_v3" / f"{slug}_ranges.npz")["owner"][sl]
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine()
    lat = c0 + np.add.outer(cy * np.arange(y0, y1, dtype=np.float64), cx * np.arange(x0, x1, dtype=np.float64))
    WH, WW = nt.world_shape
    geom = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)
    step = float(np.mean(nt.mean_step_km()))
    mtn = np.isin(cls, (4, 5, 6)) & ~prot
    rngm = (cls == 4) & ~prot
    mtm = np.isin(cls, (4, 5)) & ~prot          # v2: the measured mountain = range + lone classes
    # ---- grow to balance
    acc_lone = 0.0
    acc_f = (a.acc_scale * F["acc_crit_km2"][sl]).astype(np.float64)
    d_field = (a.D * F["d_mult"][sl]).astype(np.float64)
    hist = []

    def stop(s, zz, rec):
        hist.append(rec.get("crest_p99_m", 0.0))
        if s < 20:
            return False
        g = (hist[-1] - hist[-11]) / max(abs(hist[-11]), 1.0) / 10.0
        return g < 1e-3
    zf, rep = E5.erode(zs, geom=geom, protect=prot.astype(np.uint8), outlets=outl,
                       params=dict(K=a.kalp * km, D=d_field, n_steps=a.max_steps, dt=a.dt),
                       fill_mode="drain", uplift=a.u0 * u, acc_crit_km2=acc_f, stop=stop, track_mask=mtm)
    z = zf.astype(np.float64)
    t_grow = time.perf_counter() - t0
    # ---- per-range rescale to the envelope; lones to their record summit
    scale_rec = []
    lab_r, n_r = ndimage.label(cls == 4, np.ones((3, 3), bool))
    for i in range(1, n_r + 1):
        m = (lab_r == i) & ~prot
        if m.sum() < 50:
            continue
        cap_i = ceil[m]; fin = np.isfinite(cap_i)
        if not fin.any():
            continue
        target = float(np.median(cap_i[fin])); bl = float(zs[m].min())
        ach = float(np.percentile(z[m], 99))
        if (ach - bl) < 0.10 * (target - bl):
            scale_rec.append(dict(comp=i, px=int(m.sum()), base=round(bl), p99_free=round(ach), envelope=round(target), scale=None,
                                  flag="free relief < 10% of target: unscaled"))
            continue
        r = float(np.clip((target - bl) / max(ach - bl, 1.0), 0.2, 5.0))
        z[m] = bl + (z[m] - bl) * r
        scale_rec.append(dict(comp=i, px=int(m.sum()), base=round(bl), p99_free=round(ach), envelope=round(target), scale=round(r, 3)))
    lab_l, n_l = ndimage.label(cls == 5, np.ones((3, 3), bool))
    lone_rec = []
    for i in range(1, n_l + 1):
        m = (lab_l == i) & ~prot
        if m.sum() < 5:
            continue
        top = float(z_rec[m].max()); bl = float(zs[m].min()); ach = float(z[m].max())
        if ach - bl > 1.0:
            z[m] = bl + (z[m] - bl) * float(np.clip((top - bl) / (ach - bl), 0.2, 5.0))
    z = np.minimum(z, np.where(np.isfinite(ceil), ceil, np.inf))
    z = z.astype(np.float32)
    z[prot] = zs[prot]
    # ---- gates and metrics
    g = {}
    g["protection_bit_exact"] = bool(np.array_equal(z[prot], zs[prot]))
    fin = np.isfinite(ceil)
    g["ceiling_zero_exceedance"] = bool((z[fin] <= ceil[fin].astype(np.float32) + 1e-3).all())
    atc = []
    for i in range(1, n_r + 1):
        m = (lab_r == i) & ~prot & fin
        if m.sum() < 200:
            continue
        sh = float((z[m] >= ceil[m] - 5.0).mean())
        atc.append(dict(comp=i, px=int(m.sum()), at_ceiling_share=round(sh, 4)))
    g["at_ceiling_share_lt_5pct"] = all(r_["at_ceiling_share"] < 0.05 for r_ in atc)
    summit_bad = 0
    for i in range(1, n_l + 1):
        m = (lab_l == i) & ~prot
        if m.sum() < 20:
            continue
        top = float(z[m].max())
        # lone identity (architecture §D step 4): ONE highest cell, AT the record summit (+-1 m); subsidiary peaks of a
        # dissected massif are allowed (the sanity run's 2%-cluster test flagged 70-m-lower secondary summits)
        ty_, tx_ = np.nonzero(m & (z >= top - 0.5))
        iy_, ix_ = np.unravel_index(np.argmax(np.where(m, z, -np.inf)), z.shape)
        spread_km = float(np.max(np.hypot(ty_ - iy_, tx_ - ix_))) * step if ty_.size else 0.0
        summit_bad += int(spread_km > 5.0 or abs(top - float(z_rec[m].max())) > 1.0)
    g["one_summit_per_lone"] = summit_bad == 0
    net, _ = F5.network_stats(z, geom, outl, 40.0)
    g["outlet_connected"] = net["outlet_connected_frac"] >= 0.999
    anchors = json.loads(ANCH.read_text(encoding="utf-8"))
    sc = min(DA.SCALES_KM, key=lambda s_: abs(s_ - step))
    fam_bands = {}
    for code, win in FAM_ANCHOR.items():
        m = mtm & (fam == code)
        if m.sum() < 2000:
            continue
        b_new = F5.band_rms(z, step, BANDS, m); b_rec = F5.band_rms(z_rec, step, BANDS, m)
        b_anc = anchors["windows"][win]["scales"][str(sc)]["relief_core"]["band_rms_m"]
        fam_bands[win] = {k: dict(record=round(b_rec[k], 1), lem=round(b_new[k], 1), earth=b_anc.get(k),
                                  lem_over_earth=round(b_new[k] / b_anc[k], 2) if b_anc.get(k) else None) for k in b_new}
        # the dissected-vs-hull mean deficit at 30 km (Stage A's ADQ-80 number), same instrument as c1_dem_anchors_v1
        n30 = max(3, int(round(30.0 / step)) | 1)
        h_new = float((ndimage.grey_closing(z.astype(np.float64), size=(n30, n30)) - z)[m].mean())
        h_rec = float((ndimage.grey_closing(z_rec.astype(np.float64), size=(n30, n30)) - z_rec)[m].mean())
        h_anc = anchors["windows"][win]["scales"][str(sc)]["relief_core"].get("hull_deficit_30km_m")
        fam_bands[win]["hull_deficit_30km"] = dict(record=round(h_rec, 1), lem=round(h_new, 1), earth=h_anc,
                                                   lem_over_earth=round(h_new / h_anc, 2) if h_anc else None)
    bpx = max(4, int(round(64.0 / step)))
    dz = np.where(prot, 0.0, z.astype(np.float64) - z_rec)
    bm = ndimage.uniform_filter(dz, bpx)
    L = rep.get("lem", {})
    report = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()), tag=a.tag,
                  authority="R84-2, R85 (Stage D pilot; ADQ-75 envelope = crest height; ADQ-80 block means may fall)",
                  field=Path(a.field).name, window=[y0, x0, y1 - y0, x1 - x0], step_km=round(step, 4),
                  params=dict(kalp=a.kalp, u0=a.u0, acc_scale=a.acc_scale, acc_field='Stage C v2 per type (lones 0)', D_alpine=a.D, d_field='Stage C v2 d_mult', D=a.D, dt=a.dt, max_steps=a.max_steps),
                  steps_run=L.get("steps_run"), stopped_at=L.get("stopped_at"), crest_records=L.get("records", [])[::10],
                  seconds=dict(grow=round(t_grow, 1), total=round(time.perf_counter() - t0, 1), warm_step=rep["seconds_warm_step"]),
                  rescale=scale_rec, at_ceiling=atc, lone_summit_violations=summit_bad, network=net,
                  ridge=F5.ridge_continuity(z, mtm), family_bands_vs_earth=fam_bands, anchor_scale_km=sc,
                  block64_mean_change_m=dict(mtn_p50=round(float(np.percentile(bm[mtn], 50)), 1) if mtn.any() else None,
                                             mtn_min=round(float(bm[mtn].min()), 1) if mtn.any() else None),
                  range_mean_m=dict(record=round(float(z_rec[rngm].mean()), 1), lem=round(float(z[rngm].mean()), 1)),
                  gates=g, all_green=all(g.values()))
    out.mkdir(parents=True)
    np.save(out / f"{slug}_lem.npy", z)
    (out / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    # ---- plate: 1:1 crop start | result | Earth; whole window /4 record | result | Earth
    dom = max(fam_bands, key=lambda k_: int((mtm & (fam == [c for c, w_ in FAM_ANCHOR.items() if w_ == k_][0])).sum())) if fam_bands else "alps"
    e = np.load(ETOPO / f"{dom}.npz")
    ez = np.maximum(DA.resample(e["z"].astype(np.float64), float(np.mean(e["lat"])), step), 0.0)
    C = 500
    yy, xx = np.nonzero(rngm)
    inner = mtm.copy(); inner[:40, :] = inner[-40:, :] = False; inner[:, :40] = inner[:, -40:] = False   # away from a window's draining border
    yy, xx = np.nonzero(inner if inner.any() else mtm)
    cyc = int(np.clip(np.median(yy) - C // 2, 20, max(20, H - C - 20))); cxc = int(np.clip(np.median(xx) - C // 2, 20, max(20, W - C - 20)))
    cs = (slice(cyc, cyc + C), slice(cxc, cxc + C))
    ey = max(0, (ez.shape[0] - C) // 2); ex = max(0, (ez.shape[1] - C) // 2)
    tiles = [(hs_fixed(z_rec[cs], step), "heights of record (v17) 1:1"), (hs_fixed(z[cs], step), f"LEM {a.tag} 1:1"),
             (hs_fixed(ez[ey:ey + C, ex:ex + C], step), f"Earth: {dom} at {step:.2f} km/px (ETOPO 2022), same light")]
    f4 = 4
    zr4 = z_rec[: H // f4 * f4, : W // f4 * f4].reshape(H // f4, f4, W // f4, f4).mean(axis=(1, 3))
    z4 = z[: H // f4 * f4, : W // f4 * f4].reshape(H // f4, f4, W // f4, f4).mean(axis=(1, 3))
    tiles += [(hs_fixed(zr4, step * f4), "record, whole window /4"), (hs_fixed(z4, step * f4), "LEM, whole window /4")]
    ez4 = ez[: ez.shape[0] // f4 * f4, : ez.shape[1] // f4 * f4].reshape(ez.shape[0] // f4, f4, ez.shape[1] // f4, f4).mean(axis=(1, 3))
    tiles.append((hs_fixed(ez4, step * f4), f"Earth {dom} /4"))
    T = 500
    canvas = Image.new("RGB", (3 * (T + 8), 2 * (T + 22) + 60), (250, 250, 250)); d = ImageDraw.Draw(canvas)
    d.text((6, 6), f"Stage D {slug} {a.tag}: kalp {a.kalp:g}, u0 {a.u0:g}, acc_crit {a.acc_crit:g} km2, D {a.D:g}, dt {a.dt:g}; "
                   f"steps {L.get('steps_run')} (balance at {L.get('stopped_at')}); gates {'GREEN' if report['all_green'] else g}",
           fill=(10, 10, 10))
    bl_ = fam_bands.get(dom, {})
    d.text((6, 24), "bands (lem / earth, m): " + ", ".join(f"{k} {v['lem']}/{v['earth']}" for k, v in bl_.items()), fill=(10, 10, 10))
    d.text((6, 40), "fixed light (no per-image stretch), no exaggeration, north up", fill=(10, 10, 10))
    for i, (im, lab_) in enumerate(tiles):
        r_, c_ = divmod(i, 3)
        pim = Image.fromarray(im).convert("RGB")
        pim = pim.resize((T, int(T * pim.size[1] / pim.size[0]))) if pim.size[0] != T else pim
        bg = Image.new("RGB", (T, T), (205, 205, 205)); bg.paste(pim.crop((0, 0, T, min(T, pim.size[1]))), (0, 0))
        canvas.paste(bg, (c_ * (T + 8), 60 + r_ * (T + 22) + 18))
        d.text((c_ * (T + 8) + 4, 60 + r_ * (T + 22) + 2), lab_, fill=(10, 10, 10))
    canvas.save(out / f"{slug}_lem_plate.png")
    print(json.dumps({k: report[k] for k in ("steps_run", "stopped_at", "seconds", "gates", "range_mean_m", "block64_mean_change_m")}, indent=0))
    print(json.dumps(fam_bands, indent=0)[:1500])


if __name__ == "__main__":
    main()
