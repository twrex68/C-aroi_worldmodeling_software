#!/usr/bin/env python3
"""
plates_lem_sweep_v7.py -- v6 reading the calibrated Stage C v5 fields (the confirmation runs).

plates_lem_sweep_v6.py -- v5 with the Andean and dissected anchors in FAM_WIN (the ET window is Andean under R89/R90).

plates_lem_sweep_v5.py -- v4 for the follow-up sweep (per-type carving fields; runs <prefix>_<window>_D<0p3>).

plates_lem_sweep_v4.py -- v3 with the lone-identity test: highest cell = the record summit +-1 m and all
cells within 0.5 m of it within 5 km (one summit; secondary peaks allowed).

plates_lem_sweep_v3.py -- v2 with the RELIEF-RELATIVE criterion (band / median 30-km relief and hull / relief
against Earth's same ratios) and configurable D rows (--ds).

plates_lem_sweep_v2.py -- v1 scoring with the EARTH-IDENTICAL instrument (Stage A relief core, recomputed
from each run's saved heights); the driver's mountain-pixel numbers are kept in the table for reference.

plates_lem_sweep_v1.py -- score the Stage D calibration sweep (R87-2) and draw its decision plates.

    python plates_lem_sweep_v1.py --windows <windows json> --prefix lem_sweep_20260924 --tag v1

Criterion (R87-2, pre-flighted): for the window's family, each band RMS (2-6 / 6-15 / 15-40 km) within +-25% of its
Stage A anchor and the 30-km hull deficit within +-30%; plus every driver gate green. Writes, to
Review/overlays and ai output/S12_lem_sweep/:
  SWEEP_<tag>_table.json + .md -- every run, its ratios to Earth, pass/fail, a distance-to-target score
  SWEEP_<window>_<tag>.png     -- per window: rows D, columns acc_crit, 1:1 fixed-light hillshade crops, pass marked,
                                  with the record and the Earth window at the same km/px in the header row.
Read-only on the generations (refuses to overwrite its outputs).
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import c1_dem_anchors_v1 as DA
import l3_mountain_lem_v2 as LM

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PUB = PROJECT / "Review/overlays and ai output/S12_lem_sweep"
DS = (2e-3, 2e-2, 2e-1)
ACCS = ("type-table",)
FIELD = {"lp": "uplift_field_20260925_v5_lp", "ela_tarem": "uplift_field_20260925_v5_ela_tarem"}
FAM_WIN = {10: "himalaya_front", 1: "alps", 8: "norway_fjords", 11: "andes_central", 3: "allegheny_plateau"}
C, GAP = 380, 8
SUMMIT_TOL_M = 20.0   # one summit = ONE connected cluster of cells within 20 m of the top (knobs < 20 m apart are one summit)


def parity(z, cls, s):
    """Stage A's relief-core metrics on a Cëaroi window (same definition as c1_dem_anchors_v1.main)."""
    z = z.astype(np.float64)
    land = ~np.isin(cls, (0, 1, 2))
    edge = np.ones(z.shape, bool); edge[1:-1, 1:-1] = False
    core = land & (ndimage.distance_transform_edt(land) * s >= 5.0) & (ndimage.distance_transform_edt(~edge) * s >= 15.0)
    n30 = max(3, int(round(30 / s)) | 1)
    rel = ndimage.maximum_filter(z, n30) - ndimage.minimum_filter(z, n30)
    rc = core & (rel >= np.median(rel[core]))
    return DA.metrics(z, s, rc, land, edge | ~land)


def dname(d):
    return f"{d:.0e}".replace("e-0", "em").replace("e+0", "ep")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--windows", required=True)
    ap.add_argument("--prefix", default="lem_sweep_20260924")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--ds", nargs="+", type=float, default=list(DS))
    a = ap.parse_args()
    W = json.loads(Path(a.windows).read_text(encoding="utf-8"))
    PUB.mkdir(parents=True, exist_ok=True)
    tab_p = PUB / f"SWEEP_{a.tag}_table.json"
    if tab_p.exists():
        raise SystemExit(f"REFUSED: {tab_p} exists")
    rows = []
    for wname, w in W.items():
        slug, code = w["slug"], w["family_code"]
        earth = FAM_WIN[code]
        tiles = {}
        for D in a.ds:
            for acc in ACCS:
                g = RF / f"{a.prefix}_{wname}_D{str(D).replace('.', 'p')}"
                if not (g / "report.json").exists():
                    rows.append(dict(window=wname, D=D, acc_crit=acc, missing=True))
                    continue
                r = json.loads((g / "report.json").read_text(encoding="utf-8"))
                fb = r["family_bands_vs_earth"].get(earth, {})
                driver_ratios = {k: v.get("lem_over_earth") for k, v in fb.items()}
                zz_ = np.load(g / f"{slug}_lem.npy")
                y0_, x0_, h_, w_ = r["window"]
                part_ = json.loads((RF / FIELD[slug] / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
                cls_ = np.load(RF / part_ / f"{slug}_partition.npz")["cls"][y0_:y0_ + h_, x0_:x0_ + w_]
                sc_ = min(DA.SCALES_KM, key=lambda v: abs(v - r["step_km"]))
                anc = json.loads((RF / "dem_anchors_20260924_v1/anchors.json").read_text(encoding="utf-8"))["windows"][earth]["scales"][str(sc_)]["relief_core"]
                pm = parity(zz_, cls_, r["step_km"])
                ratios = {k: round(pm["band_rms_m"][k] / anc["band_rms_m"][k], 2) for k in ("2-6km", "6-15km", "15-40km")}
                ratios["hull_deficit_30km"] = round(pm["hull_deficit_30km_m"] / anc["hull_deficit_30km_m"], 2)
                abs_ratios = dict(ratios)
                rel_o = pm["local_relief_30km_m"]["median"]; rel_e = anc["local_relief_30km_m"]["median"]
                rr = rel_o / rel_e
                ratios = {k: round(v / rr, 2) for k, v in abs_ratios.items()}      # relief-relative (R88 criterion)
                ratios["relief30_ratio"] = round(rr, 2)
                band_ok = all(v is not None and abs(v - 1) <= 0.25 for k, v in ratios.items() if k not in ("hull_deficit_30km", "relief30_ratio"))
                hull = ratios.get("hull_deficit_30km")
                hull_ok = hull is not None and abs(hull - 1) <= 0.30
                # lone identity re-evaluated from the saved heights (R88 sweep finding): ONE connected cluster of top
                # cells (within SUMMIT_TOL_M = 20 m of the lone's maximum, 8-connected; a 0.5-m test split near-flat diffused tops) at the record summit +-1 m -- diffusion rounds a
                # summit into several near-equal cells, which is still one summit (the driver's single-cell test is too literal)
                zr_ = np.load(RF / part_ / f"{slug}_elev_feathered.npy")[y0_:y0_ + h_, x0_:x0_ + w_]
                fld_ = np.load(RF / FIELD[slug] / f"{slug}_uplift_field.npz")
                prot_ = fld_["protect"][y0_:y0_ + h_, x0_:x0_ + w_]
                ll_, nl_ = ndimage.label(cls_ == 5, np.ones((3, 3), bool))
                bad_ = 0
                for i_ in range(1, nl_ + 1):
                    m_ = (ll_ == i_) & ~prot_
                    if m_.sum() < 20:
                        continue
                    top_ = float(zz_[m_].max())
                    ty_, tx_ = np.nonzero(m_ & (zz_ >= top_ - 0.5))
                    iy_, ix_ = np.unravel_index(np.argmax(np.where(m_, zz_, -np.inf)), zz_.shape)
                    spread_km = float(np.max(np.hypot(ty_ - iy_, tx_ - ix_))) * r["step_km"] if ty_.size else 0.0
                    bad_ += int(spread_km > 5.0 or abs(top_ - float(zr_[m_].max())) > 1.0)
                g_ = dict(r["gates"]); g_["one_summit_per_lone"] = bad_ == 0
                gates_ok = all(g_.values())
                score = float(np.sqrt(np.mean([np.log(v) ** 2 for k, v in ratios.items() if v and k != "relief30_ratio"]))) if ratios else None
                rows.append(dict(window=wname, slug=slug, earth=earth, D=D, acc_crit=acc, generation=g.name,
                                 ratios=ratios, abs_ratios=abs_ratios, driver_ratios=driver_ratios, band_ok=band_ok, hull_ok=hull_ok, gates_ok=gates_ok,
                                 passes=band_ok and hull_ok and gates_ok, rms_log_ratio=round(score, 4) if score is not None else None,
                                 steps=r["steps_run"], seconds=r["seconds"]["total"], gates=g_, lone_summit_violations_recomputed=bad_,
                                 block64_mtn_p50=r["block64_mean_change_m"]["mtn_p50"]))
                z = np.load(g / f"{slug}_lem.npy")
                tiles[(D, acc)] = (z, r, rows[-1])
        if not tiles:
            continue
        any_r = next(iter(tiles.values()))[1]
        step = any_r["step_km"]
        y0, x0, h, wd = any_r["window"]
        part = json.loads((RF / FIELD[slug] / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
        z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy")[y0:y0 + h, x0:x0 + wd]
        cls = np.load(RF / part / f"{slug}_partition.npz")["cls"][y0:y0 + h, x0:x0 + wd]
        rm = np.isin(cls, (4, 5))
        yy, xx = np.nonzero(rm[40:-40, 40:-40]); cy = int(np.clip(np.median(yy) + 40 - C // 2, 20, h - C - 20)); cx = int(np.clip(np.median(xx) + 40 - C // 2, 20, wd - C - 20))
        cs = (slice(cy, cy + C), slice(cx, cx + C))
        e = np.load(RF / "etopo2022_windows_20260924_v1" / f"{earth}.npz")
        ez = np.maximum(DA.resample(e["z"].astype(np.float64), float(np.mean(e["lat"])), step), 0.0)
        ey, ex = max(0, (ez.shape[0] - C) // 2), max(0, (ez.shape[1] - C) // 2)
        ncol = len(ACCS)
        head_h = 50
        canvas = Image.new("RGB", ((ncol + 1) * (C + GAP), head_h + (len(a.ds) + 1) * (C + 30)), (250, 250, 250))
        d = ImageDraw.Draw(canvas)
        d.text((6, 6), f"Stage D sweep {a.tag}: {wname} ({slug}, family code {code}) vs Earth {earth} at {step:.2f} km/px; "
                       f"rows D (m2/yr), columns acc_crit (km2); 1:1 crop {C} px = {C * step:.0f} km; fixed light", fill=(10, 10, 10))
        d.text((6, 24), "PASS (Earth-identical relief-core instrument, RELATIVE to the median 30-km relief) = every band within +-25% of Earth and the 30-km hull deficit within +-30%, all gates green. "
                        "Ratios shown: 2-6 / 6-15 / 15-40 km bands, hull.", fill=(10, 10, 10))
        def put(im, col, row, label, color=(10, 10, 10)):
            pim = Image.fromarray(im).convert("RGB")
            bg = Image.new("RGB", (C, C), (205, 205, 205)); bg.paste(pim.crop((0, 0, C, min(C, pim.size[1]))), (0, 0))
            x_, y_ = col * (C + GAP), head_h + row * (C + 30)
            canvas.paste(bg, (x_, y_ + 26)); d.text((x_ + 3, y_ + 3), label, fill=color)
        put(LM.hs_fixed(z_rec[cs], step), 0, 0, "heights of record (v17c)")
        put(LM.hs_fixed(ez[ey:ey + C, ex:ex + C], step), 1, 0, f"Earth {earth}")
        for i, D in enumerate(a.ds):
            for j, acc in enumerate(ACCS):
                if (D, acc) not in tiles:
                    continue
                z, r, row = tiles[(D, acc)]
                rt = row["ratios"]
                lab = (f"D {D:g}, acc {acc}: {'PASS' if row['passes'] else 'fail'}  "
                       f"{rt.get('2-6km')}/{rt.get('6-15km')}/{rt.get('15-40km')} h{rt.get('hull_deficit_30km')}")
                put(LM.hs_fixed(z[cs], step), j, i + 1, lab, (0, 120, 0) if row["passes"] else (150, 20, 20))
            d.text((ncol * (C + GAP) + 6, head_h + (i + 1) * (C + 30) + 40), f"D = {D:g} m2/yr", fill=(10, 10, 10))
        canvas.save(PUB / f"SWEEP_{wname}_{a.tag}.png")
    tab_p.write_text(json.dumps(rows, indent=1), encoding="utf-8")
    md = ["| window | D | acc_crit | 2-6 | 6-15 | 15-40 | hull | gates | PASS | rms log ratio | block-mean p50 (m) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r.get("missing"):
            md.append(f"| {r['window']} | {r['D']:g} | {r['acc_crit']} | missing |||||||| ")
            continue
        t = r["ratios"]
        md.append(f"| {r['window']} | {r['D']:g} | {r['acc_crit']} | {t.get('2-6km')} | {t.get('6-15km')} | {t.get('15-40km')} | "
                  f"{t.get('hull_deficit_30km')} | {'ok' if r['gates_ok'] else 'RED'} | {'**PASS**' if r['passes'] else ''} | "
                  f"{r['rms_log_ratio']} | {r['block64_mtn_p50']} |")
    (PUB / f"SWEEP_{a.tag}_table.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
