"""agent_A v20 copy (2026-09-26): run arguments may be folder PATHS (the v19 reference and the v20 runs live apart), the
plate and JSON names use their base names, and the lone checks exclude the driver's own cone cells (the lp_done set is not
saved: the cells a fix run changed outside the lones stand in for it, as before). agent_A (2026-09-26, ADQ-113 / R100-5,
D24): measure the lone-prominence window runs and render the plates.

    python measure_lones_v20.py <driver.py> <slug> <field> <outdir> <y0> <x0> <h> <w> <ref> <null> <fix> [<fix2> ...]

<dir> holds the run folders. Measured:
  - the null test: <null> == <ref> bit-for-bit on the driver's four arrays;
  - every lone of the window on <ref> and on each fix run, with the driver's own lone_checks (imported): summit, local
    base (ring median; on a fix run the cells the rule changed outside the lones -- its cone skirts -- are not the
    surroundings, as in the driver's gate), ring p90, prominence, P_min, spike / crater / moat, record relief;
  - the driver's own report rows (the rule's action, old/new target, lowering, cone) for each fix run;
  - what changed outside the lone rule's reach: cells that differ between <ref> and a fix run, by class.
Writes lones_measure_<fix>.json and, per acted lone, lones_<fix>_l<label>.png (before | after at physical proportions,
the lone outlined, with a W-E row profile and an N-S column profile through the summit, 25 km each side).
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCR / "_s12_patchers" / "scratch_2026-09-25"))
sys.path.insert(0, str(SCR))
from render_phys import phys, tint_shade  # noqa: E402
import cearoi_native_geom_v1 as G  # noqa: E402
from measure_passes import chart  # noqa: E402

RF = SCR.parents[0] / "intermediates" / "rf1"
S8 = np.ones((3, 3), bool)


def main():
    drv, slug, fld, dd = sys.argv[1:5]
    y0, x0, h, w = (int(v) for v in sys.argv[5:9])
    ref, null = sys.argv[9], sys.argv[10]
    NM = lambda k: Path(k).name  # noqa: E731
    fixes = sys.argv[11:]
    spec = importlib.util.spec_from_file_location("d19", drv)
    D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
    d = Path(dd); sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    part = json.loads((RF / fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls = P["cls"][sw]; lid = P["lake_id"][sw]
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float32)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    step = float(np.mean(nt.mean_step_km()))
    rpx = max(2, int(round(D.LONE_RING_KM / step)))
    lab_l, _ = ndimage.label(cls == 5, S8)
    lobj = ndimage.find_objects(lab_l)
    runs = {k: {nm: np.load(d / k / f"{slug}_lem{sfx}.npy") for nm, sfx in (("z", ""), ("dom", "_domain"), ("zs", "_start"), ("raw", "_raw"))}
            for k in [ref, null] + fixes}
    reps = {k: json.loads((d / k / "report.json").read_text(encoding="utf-8")) for k in [ref, null] + fixes}
    # v20 copy: <null> is here the flags-off run of the SAME driver compared with <ref>'s own reference is done by
    # null_check.py; this pair (ref, null) is reported only as "ref_vs_null_bit_exact" for the record
    out = dict(slug=slug, window=[y0, x0, h, w], driver=Path(drv).name, ring_px=rpx, runs=dict(ref=ref, null=null, fixes=fixes),
               ref_vs_null_bit_exact={nm: bool(np.array_equal(runs[ref][nm], runs[null][nm])) for nm in ("z", "dom", "zs", "raw")})
    wat = np.isin(cls, (0, 1, 2)) | (lid > 0)

    def checks(z, excl):
        rows = []
        for i, sl in enumerate(lobj, 1):
            if sl is None:
                continue
            la = float(np.asarray(nt.latlon((sl[0].start + sl[0].stop) / 2.0 + y0, (sl[1].start + sl[1].stop) / 2.0 + x0)[0]))
            dyk, dxk = (float(v) for v in nt.step_km(la))
            c = D.lone_checks(z, z_rec, cls, lab_l, i, sl, rpx, dyk, dxk, exclude=excl)
            c["y"] += y0; c["x"] += x0
            rows.append(c)
        return rows
    out["ref_lones"] = checks(runs[ref]["z"].astype(np.float64), None)
    out["ref_summary"] = dict(lones=len(out["ref_lones"]), prominence_or_p90_fail=sum(1 for c in out["ref_lones"] if not c["prom_ok"]),
                              shape_fail=sum(1 for c in out["ref_lones"] if not c["shape_ok"]))
    for fx in fixes:
        zf = runs[fx]["z"].astype(np.float64); zr = runs[ref]["z"].astype(np.float64)
        diff = zf != zr
        excl = diff & (cls != 5)
        rows = checks(zf, excl)
        drv_rows = {r["lone"]: r for r in (reps[fx].get("lone_prominence_v19") or {}).get("all_rows", [])}
        ent = dict(gates=reps[fx]["gates"], all_green=reps[fx]["all_green"], fit=(reps[fx].get("lone_prominence_v19") or {}).get("fit"),
                   changed_cells=dict(total=int(diff.sum()), lone_cells=int((diff & (cls == 5)).sum()),
                                      other_by_class={int(k): int(v) for k, v in zip(*np.unique(cls[diff & (cls != 5)], return_counts=True))},
                                      max_abs_m=round(float(np.abs(zf - zr)[diff].max()), 1) if diff.any() else 0.0),
                   lones=[])
        for c, c0 in zip(rows, out["ref_lones"]):
            dr = drv_rows.get(c["lone"], {})
            acted = bool(dr.get("acted"))
            e = dict(lone=c["lone"], y=c["y"], x=c["x"], px=c["px"], acted=acted, rule=dr.get("rule"),
                     old=dict(top=c0["top"], base=c0["base"], ring_p90=c0["ring_p90"], prominence=c0["prominence"], spike_m=c0["spike_m"],
                              crater_m=c0["crater_m"], moat_m=c0["moat_m"], prom_ok=c0["prom_ok"]),
                     new=dict(top=c["top"], base=c["base"], ring_p90=c["ring_p90"], prominence=c["prominence"], spike_m=c["spike_m"],
                              crater_m=c["crater_m"], moat_m=c["moat_m"], prom_ok=c["prom_ok"], shape_ok=c["shape_ok"]),
                     driver_gate_row={k: dr.get(k) for k in ("top", "base", "ring_p90", "prominence", "prom_ok", "shape_ok")} if dr else None,
                     p_min=c["p_min"], record_top=c["record_top"], record_relief=c["record_relief"], r_eq_km=c["r_eq_km"])
            ent["lones"].append(e)
            if not acted:
                continue
            # the plate: before | after, the lone outlined, and profiles through the new summit
            sl = lobj[c["lone"] - 1]
            pad = int(np.ceil(30.0 / min(nt.step_km(float(np.asarray(nt.latlon(c["y"], c["x"])[0])))))) + 2
            ya, yb = max(0, sl[0].start - pad), min(h, sl[0].stop + pad); xa, xb = max(0, sl[1].start - pad), min(w, sl[1].stop + pad)
            zsl = (slice(ya, yb), slice(xa, xb))
            lm = (lab_l == c["lone"]).astype(np.float64)
            ims = []
            for zz_, lab in ((zr, ref), (zf, fx)):
                zp, wp, ins = phys(zz_[zsl], wat[zsl], slug, y0 + ya, x0 + xa, 1.0)
                im = tint_shade(zp, wp, 1.0); im[~ins] = (230, 230, 230)
                mp, _, _ = phys(lm[zsl], wat[zsl], slug, y0 + ya, x0 + xa, 1.0)
                im[(mp > 0.5) & ~ndimage.binary_erosion(mp > 0.5)] = (220, 20, 20)
                pim = Image.fromarray(im)
                ims.append(pim.resize((3 * pim.size[0], 3 * pim.size[1]), Image.NEAREST))   # x3 for reading (1 km/px source)
            yy, xx = c["y"] - y0, c["x"] - x0
            dyk, dxk = (float(v) for v in nt.step_km(float(np.asarray(nt.latlon(c["y"], c["x"])[0]))))
            nx_ = int(round(25.0 / dxk)); ny_ = int(round(25.0 / dyk))
            xs = np.arange(max(0, xx - nx_), min(w, xx + nx_ + 1)); ys = np.arange(max(0, yy - ny_), min(h, yy + ny_ + 1))
            ent["lones"][-1]["profiles"] = dict(row_km=[round(float(v), 2) for v in (xs - xx) * dxk], row_ref=[round(float(v), 1) for v in zr[yy, xs]],
                                                row_fix=[round(float(v), 1) for v in zf[yy, xs]], col_km=[round(float(v), 2) for v in (ys - yy) * dyk],
                                                col_ref=[round(float(v), 1) for v in zr[ys, xx]], col_fix=[round(float(v), 1) for v in zf[ys, xx]])
            W_, H_ = ims[0].size
            cw = max(2 * W_ + 12, 900)
            c1 = chart(cw // 2 - 6, 240, [(NM(ref), (xs - xx) * dxk, zr[yy, xs], (120, 120, 120)), (NM(fx), (xs - xx) * dxk, zf[yy, xs], (220, 20, 20))],
                       f"W-E row through the summit (y{c['y']})", hlines=((c["base"], (0, 140, 0), f"local base {c['base']:.0f}"),))
            c2 = chart(cw // 2 - 6, 240, [(NM(ref), (ys - yy) * dyk, zr[ys, xx], (120, 120, 120)), (NM(fx), (ys - yy) * dyk, zf[ys, xx], (20, 120, 255))],
                       f"N-S column through the summit (x{c['x']})", hlines=((c["base"], (0, 140, 0), f"local base {c['base']:.0f}"),))
            cv = Image.new("RGB", (cw, H_ + 50 + 250), (245, 245, 245)); dr_ = ImageDraw.Draw(cv)
            cv.paste(ims[0], (0, 40)); cv.paste(ims[1], (W_ + 12, 40))
            dr_.text((4, 2), f"ADQ-113 lone {slug} (window label {c['lone']}, summit y{c['y']} x{c['x']}, {c['px']} px). LEFT {NM(ref)}: top {c0['top']} m, "
                             f"base {c0['base']} m, prominence {c0['prominence']} m. RIGHT {NM(fx)}: top {c['top']} m, base {c['base']} m, p90 {c['ring_p90']} m,", fill=(0, 0, 0))
            dr_.text((4, 18), f"prominence {c['prominence']} m (P_min {c['p_min']}), spike {c['spike_m']} m, crater {c['crater_m']} m, moat {c['moat_m']} m; "
                              f"rule: {(dr.get('rule') or {}).get('action')}; red outline = the lone stamp", fill=(0, 0, 0))
            cv.paste(c1, (0, H_ + 50)); cv.paste(c2, (cw // 2 + 6, H_ + 50))
            cv.save(d / f"lones_{NM(fx)}_l{c['lone']}.png")
            print("wrote", d / f"lones_{NM(fx)}_l{c['lone']}.png")
        out[NM(fx)] = ent
    (d / f"lones_measure_{NM(fixes[0])}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("ref_vs_null_bit_exact", "ref_summary")}, indent=1))
    for fx in fixes:
        e = out[NM(fx)]
        print(NM(fx), "all_green", e["all_green"], "changed", e["changed_cells"])
        for l_ in e["lones"]:
            if l_["acted"] or not l_["new"]["prom_ok"]:
                print("  ", {k: l_[k] for k in ("lone", "y", "x", "px", "p_min", "record_relief")}, "old", l_["old"], "new", l_["new"],
                      "action", (l_["rule"] or {}).get("action"))


main()
