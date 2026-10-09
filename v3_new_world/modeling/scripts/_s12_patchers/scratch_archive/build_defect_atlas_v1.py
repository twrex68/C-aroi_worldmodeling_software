#!/usr/bin/env python3
r"""build_defect_atlas_v1.py -- Worker B: the COMB/ORIENTATION DEFECT ATLAS over all eleven sheets.

For every family-labelled review-crop centre (from each sheet's own latest plates_review_*/review.json, which chose
its sites FROM THE BUILD), measure the comb/orientation metric suite on the b1-baseline final (integrity) surface in
a 64 km / 0.5 km isotropic window, and compare to the like-terrain ETOPO reference named in that crop. Severity is
the EXCESS over the matched reference, led by axis_lock (raster-imprint), corroborated by coherence excess and
orientation-entropy deficit. Legitimate directional terrain (its grain oblique to the raster) scores low.

Writes out/defect_atlas_v1.json and a per-sheet + per-family summary to stdout.  ONLY READS rf1.
"""
from __future__ import annotations
import json, glob, re, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cearoi_comb_metrics_v1 as CM

A1 = HERE.parent / "worker_A1" / "out"
RF = CM.RF
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
SHEETS = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith", "kal_ushar", "karas_guran",
          "kethara", "lp", "maris", "sironia", "polnaria"]

FAMILY_REF = {   # default ETOPO reference when a crop names none
    "range": "himalaya_front", "fjord": "norway_fjords", "upland": "colorado_plateau",
    "island": "iceland", "canyon": "colorado_plateau", "plateau": "colorado_plateau",
    "plain": None, "river": None, "basin": None,
}
# real-terrain reference ceiling for axis_lock on a well-rough window (max of comparable families, maine excluded)
AXLOCK_REAL_CEIL = 1.6


def family_of(name):
    n = name.lower()
    if "fjord" in n: return "fjord"
    if "canyon" in n: return "canyon"
    if "plateau" in n: return "plateau"
    if "lone-cluster" in n or "upland" in n: return "upland"
    if "island" in n: return "island"
    if "range" in n: return "range"
    if "super river" in n or "river" in n: return "river"
    if "plains" in n or "plain" in n: return "plain"
    if "basin" in n or "worst" in n: return "basin"
    return "other"


def latest_review(slug):
    cands = [c for c in glob.glob(str(RF / f"plates_review_*_{slug}")) if (Path(c) / "review.json").exists()]
    def keyf(p):
        m = re.search(r"plates_review_(\d+)_([a-z0-9]+)_", Path(p).name)
        return (m.group(1), m.group(2)) if m else ("", "")
    return sorted(cands, key=keyf)[-1] if cands else None


def integrity_heights(slug):
    d = json.loads((A1 / "gate_table_scan_raw_v1.json").read_text(encoding="utf-8"))
    for r in d["rows"]:
        if r["slug"] == slug:
            gen = r["stages"]["integrity"]["generation"]
            # find the elev array in that gen folder
            cand = list((RF / gen).glob("*_elev_integrity.npy"))
            return cand[0] if cand else None
    return None


def main():
    etopo_cache = {}
    def ref_metrics(name, rel_min, s_km):
        key = (name, rel_min, round(s_km, 2))
        if key not in etopo_cache:
            met, _ = CM.etopo_window(name, s_km=s_km, rel_min=rel_min)
            etopo_cache[key] = met
        return etopo_cache[key]

    rows = []
    for slug in SHEETS:
        rev = latest_review(slug)
        hp = integrity_heights(slug)
        if rev is None or hp is None:
            print(f"!! {slug}: review={rev} heights={hp}")
            continue
        crops = json.loads((Path(rev) / "review.json").read_text(encoding="utf-8")).get("crops", [])
        for c in crops:
            parts = c.split("|")
            name = parts[0]; cy = int(parts[1]); cx = int(parts[2])
            ref_tag = parts[4] if len(parts) > 4 else "none"
            fam = family_of(name)
            if fam in ("basin",):
                continue
            rel_min = 150.0 if fam in ("plain", "river") else (250.0 if fam in ("fjord", "upland", "canyon", "plateau") else 400.0)
            try:
                met, _ = CM.model_window(hp, slug, cy, cx, rel_min=rel_min)
            except Exception as e:
                rows.append(dict(slug=slug, name=name, family=fam, error=str(e)[:150])); continue
            ref_name = None
            if ref_tag.startswith("etopo:"):
                ref_name = ref_tag.split(":", 1)[1]
            elif FAMILY_REF.get(fam):
                ref_name = FAMILY_REF[fam]
            ref = ref_metrics(ref_name, rel_min, met.get("_s_km", CM.ATLAS_S_KM)) if ref_name else None
            cs = met.get("comb_spectral") or {}
            axl = met["axis_lock"]; coh = met["coherence"][1] if met["coherence"] else None
            oent = met["orient_entropy"]
            axl_ref = ref["axis_lock"] if ref else None
            coh_ref = ref["coherence"][1] if (ref and ref["coherence"]) else None
            oent_ref = ref["orient_entropy"] if ref else None
            # excess vs the like reference (and vs the real-terrain ceiling for axis_lock)
            ax_excess = None
            if axl is not None:
                base = max(axl_ref if axl_ref is not None else 0.0, AXLOCK_REAL_CEIL)
                ax_excess = round(axl - base, 3)
            coh_excess = round(coh - coh_ref, 3) if (coh is not None and coh_ref is not None) else None
            ent_def = round(oent_ref - oent, 3) if (oent is not None and oent_ref is not None) else None
            # severity: raster-lock excess leads; corroborated by coherence excess & entropy deficit
            sev = 0.0
            if met["rough_share"] >= 0.12 and axl is not None:
                sev += max(0.0, (ax_excess or 0.0)) * 1.0
                if coh_excess and coh_excess > 0: sev += coh_excess * 0.8
                if ent_def and ent_def > 0: sev += ent_def * 0.6
                # a raster-locked narrow spectral peak adds
                if cs.get("prominence") and cs.get("angle_from_raster_deg") is not None:
                    if cs["prominence"] >= 1.8 and cs["angle_from_raster_deg"] <= 5.0 and (axl > AXLOCK_REAL_CEIL):
                        sev += 0.3
            rows.append(dict(slug=slug, name=name, family=fam, cy=cy, cx=cx, ref=ref_name,
                             axis_lock=axl, axis_lock_ref=axl_ref, ax_excess=ax_excess,
                             coh50=coh, coh50_ref=coh_ref, coh_excess=coh_excess,
                             orient_entropy=oent, oent_ref=oent_ref, ent_deficit=ent_def,
                             comb_prom=cs.get("prominence"), comb_lambda=cs.get("spacing_km"),
                             comb_ang=cs.get("angle_from_raster_deg"),
                             rough_share=met["rough_share"], rel_p50=met["rel_p50"],
                             native_step_km=met["_native_step_km"], s_km=met.get("_s_km"), severity=round(sev, 3)))
    # attach routing_qa grid-alignment per sheet
    gd = json.loads((A1 / "gate_table_scan_raw_v1.json").read_text(encoding="utf-8"))
    ga = {}
    for r in gd["rows"]:
        rq = r["stages"].get("routing_qa", {}).get("descriptive", {}) or {}
        ga[r["slug"]] = dict(grid_alignment_index=rq.get("grid_alignment_index"), raster_axis_share=rq.get("raster_axis_share"))
    (OUT / "defect_atlas_v1.json").write_text(json.dumps(dict(
        schema="cearoi_comb_defect_atlas_v1", footprint_km=CM.FOOTPRINT_KM, s_km=CM.ATLAS_S_KM,
        axis_lock_real_ceiling=AXLOCK_REAL_CEIL, routing_qa_grid_alignment=ga, rows=rows), indent=1), encoding="utf-8")

    # ---- summaries ----
    print("\n=== PER-SHEET SEVERITY (mean of flagged families + routing_qa grid-align) ===")
    print(f"{'sheet':18s} {'gridAlign':>9s} {'rasterSh':>8s} {'meanSev':>7s} {'maxSev':>6s} {'worstWindow'}")
    per = {}
    for r in rows:
        if "severity" not in r: continue
        per.setdefault(r["slug"], []).append(r)
    for slug in SHEETS:
        rs = per.get(slug, [])
        if not rs: continue
        sev = [x["severity"] for x in rs]
        worst = max(rs, key=lambda x: x["severity"])
        g = ga.get(slug, {})
        print(f"{slug:18s} {str(g.get('grid_alignment_index')):>9s} {str(g.get('raster_axis_share')):>8s} "
              f"{np.mean(sev):7.3f} {max(sev):6.3f} {worst['name'][:38]} (ax={worst['axis_lock']},sev={worst['severity']})")

    print("\n=== TOP 25 FLAGGED WINDOWS (artificial comb/orientation) ===")
    fl = sorted([r for r in rows if r.get("severity", 0) > 0], key=lambda x: -x["severity"])[:25]
    print(f"{'sheet':16s} {'family':8s} {'axlock':>6s} {'axref':>5s} {'axexc':>5s} {'cohx':>5s} {'entdf':>5s} {'prom':>4s} {'ang':>4s} {'sev':>5s}  window")
    for r in fl:
        print(f"{r['slug']:16s} {r['family']:8s} {str(r['axis_lock']):>6s} {str(r['axis_lock_ref']):>5s} {str(r['ax_excess']):>5s} "
              f"{str(r['coh_excess']):>5s} {str(r['ent_deficit']):>5s} {str(r['comb_prom']):>4s} {str(r['comb_ang']):>4s} {r['severity']:>5.2f}  {r['name'][:40]}")


if __name__ == "__main__":
    main()
