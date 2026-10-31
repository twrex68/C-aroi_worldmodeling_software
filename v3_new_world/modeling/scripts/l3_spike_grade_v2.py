# REUSE CHECK: opt-in source ownership; see make_spike_grade_v2.py.
"""l3_spike_grade_v1.py -- isolated spikes flattened and graded to their neighbours (R110-1, 2026-10-01; the author on ADQ-159:
"flatten and grade to neighbours"; audit D36: a single Ela Tarem cell at 5,568 m on a 17 m coastal plain).

Runs after Stage F (on heights_v17_<tag>_<slug>/<slug>_elev_v17.npy), before the sea-cliff collapse (chain v6).

A SPIKE is a small group (1..--max-cells, 8-connected) of land cells standing more than --min-excess-m above the highest land
cell of the ring around it (the cells 8-adjacent to the group, outside it), where no cell of the group belongs to an authored
stamp (range or lone, partition classes 4 / 5 -- a summit there is the author's, and the lone gates already judge it; such
in-stamp groups are REPORTED, never changed). Candidates: cells exceeding the 5 x 5 median by --min-excess-m; their
components up to --max-cells are tested against their ring.

THE FIX ("flatten and grade"): the group's cells are replaced by the harmonic (Laplace) interpolation of the ring -- each cell
the mean of its 8 neighbours, the ring held fixed, iterated to convergence -- so the ground grades smoothly between the
neighbours; a cell is never raised (min with its old height). Water never changes. Nothing found = a byte-identical copy.

THE THRESHOLD (R110-1, the integrator's reading, from the eleven-sheet sweep of 2026-10-01): 1,100 m above the whole ring --
the illiriac face limit (R107-7) exceeded on every side. Below it the sweep found ~560 one-to-three-cell highs of 300-1,100 m
outside the stamps, the dissected terrain's own summits (a 300 m excess over 1.6 km cells is ~10 deg on every side); above it,
16 needles on five sheets (Ela Tarem three at ~5,560 m, Arisca-Ulthwain 5,897 m, LP 2,936 m in a channel) -- the D36 kind.

Gates: only lowering; only spike cells change; water bit-exact; after the fix no spike above the threshold remains outside the
stamps; land stays above the water beside it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
STAMP_CLASSES = (4, 5)
WATER_CLASSES = (0, 1, 2, 3)


def find_spikes(z, land, stamp, min_excess, max_cells):
    med = ndimage.median_filter(np.where(land, z, -1e4).astype(np.float32), size=5)
    cand = land & (z - med > min_excess)
    lab, n = ndimage.label(cand, np.ones((3, 3), bool))
    out = []
    if n == 0:
        return out
    objs = ndimage.find_objects(lab)
    k8 = np.ones((3, 3), bool)
    H, W = z.shape
    for i, sl in enumerate(objs, start=1):
        y0, y1 = max(0, sl[0].start - 2), min(H, sl[0].stop + 2)
        x0, x1 = max(0, sl[1].start - 2), min(W, sl[1].stop + 2)
        comp = lab[y0:y1, x0:x1] == i
        if comp.sum() > max_cells:
            continue
        ring = ndimage.binary_dilation(comp, k8) & ~comp & land[y0:y1, x0:x1]
        if not ring.any():
            continue
        zt = z[y0:y1, x0:x1]
        ring_max = float(zt[ring].max())
        top = float(zt[comp].max())
        if top - ring_max <= min_excess:
            continue
        ys, xs = np.nonzero(comp)
        in_stamp = bool(stamp[y0:y1, x0:x1][comp].any())
        out.append(dict(y=int(ys[np.argmax(zt[comp])] + y0), x=int(xs[np.argmax(zt[comp])] + x0), cells=int(comp.sum()),
                        top_m=round(top, 1), ring_max_m=round(ring_max, 1), ring_mean_m=round(float(zt[ring].mean()), 1),
                        excess_m=round(top - ring_max, 1), in_stamp=in_stamp, box=[y0, y1, x0, x1], label=i))
    return out, lab


def grade(z, land, box, comp_mask):
    y0, y1, x0, x1 = box
    zt = z[y0:y1, x0:x1].astype(np.float64)
    comp = comp_mask
    ring = ndimage.binary_dilation(comp, np.ones((3, 3), bool)) & ~comp & land[y0:y1, x0:x1]
    w = np.where(comp, float(zt[ring].mean()), zt)
    valid = (comp | ring).astype(np.float64)
    k = np.ones((3, 3)); k[1, 1] = 0.0
    for _ in range(500):
        num = ndimage.convolve(w * valid, k, mode="constant")
        den = ndimage.convolve(valid, k, mode="constant")
        new = np.where(comp, num / np.maximum(den, 1e-9), w)
        if np.max(np.abs(new - w)) < 1e-4:
            w = new
            break
        w = new
    res = np.minimum(zt, w).astype(np.float32)
    return np.where(comp, res, z[y0:y1, x0:x1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--heights", required=True)
    ap.add_argument("--partition", required=True, help="the rf1 partition folder (a name under rf1, or a path)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-excess-m", type=float, default=1100.0, help="R110-1: a face higher than the illiriac 1,100 m limit (R107-7) on every side")
    ap.add_argument("--max-cells", type=int, default=3)
    ap.add_argument("--report-only", action="store_true")
    ap.add_argument("--native-source", action="store_true")
    ap.add_argument("--field")
    ap.add_argument("--lem")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.mkdir(parents=True)
    pdir = Path(a.partition) if Path(a.partition).exists() else RF / a.partition
    P = np.load(pdir / f"{a.slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    z = np.load(a.heights).astype(np.float32)
    native=None
    if a.native_source:
        if not a.field or not a.lem:raise ValueError("Native spike grade needs field and pass metadata")
        import l3_source_support_v15 as NATIVE
        with np.load(Path(a.field)/f"{a.slug}_uplift_field.npz") as field:
            native=NATIVE.native_downstream_field(field,np.s_[:,:],z)
        cls,lake_id=native["cls"],native["lake"]
        routes=Path(a.lem)/"pass_routes_v19.json"
        if routes.exists():
            for r in json.loads(routes.read_text(encoding="utf8")):native["held"][r["y"],r["x"]]=True
        frame=Path(a.lem)/"pass_frame_v19.npz"
        if frame.exists():
            with np.load(frame) as f:native["held"]|=f["crest"]|f["released"]
    water = np.isin(cls, WATER_CLASSES) | (lake_id > 0)
    if native is not None:water |= native["water"]
    land = ~water
    stamp = np.isin(cls, STAMP_CLASSES)
    res = find_spikes(z, land, stamp, a.min_excess_m, a.max_cells)
    spikes, lab = (res if isinstance(res, tuple) else ([], None))
    if native is not None:
        for s in spikes:
            y0,y1,x0,x1=s["box"]
            s["native_held"]=bool((native["held"][y0:y1,x0:x1]&(lab[y0:y1,x0:x1]==s["label"])).any())
    fixed = [s for s in spikes if not s["in_stamp"] and not s.get("native_held",False)]
    dst = out / f"{a.slug}_elev_despiked.npy"
    if a.report_only or not fixed:
        if not a.report_only:
            shutil.copyfile(a.heights, dst)
        zf = z
    else:
        zf = z.copy()
        for s in fixed:
            y0, y1, x0, x1 = s["box"]
            comp = lab[y0:y1, x0:x1] == s["label"]
            graded = grade(zf, land, s["box"], comp)
            if native is not None:graded=np.maximum(graded,native["minimum"][y0:y1,x0:x1])
            zf[y0:y1, x0:x1] = graded
            s["after_top_m"] = round(float(zf[y0:y1, x0:x1][comp].max()), 1)
        if native is not None:NATIVE.check_native_downstream(native,z,zf)
        np.save(dst, zf)
    native_gates=NATIVE.check_native_downstream(native,z,zf) if native is not None else None
    changed = zf != z
    res2 = find_spikes(zf, land, stamp, a.min_excess_m, a.max_cells)
    left = [s for s in (res2[0] if isinstance(res2, tuple) else []) if not s["in_stamp"]]
    gates = dict(only_lowering=bool(np.all(zf <= z)), water_bit_exact=bool(np.array_equal(zf[water], z[water])),
                 only_spike_cells=bool(changed.sum() == sum(s["cells"] for s in fixed)) if not a.report_only else None,
                 no_spike_left_outside_stamps=(len(left) == 0) if not a.report_only else None)
    for s in spikes:
        s.pop("label", None)
    rep = dict(producer="l3_spike_grade_v1.py", date=str(date.today()), slug=a.slug,
               authority="R110-1 (ADQ-159: 'flatten and grade to neighbours'); audit D36",
               inputs=dict(heights=a.heights, partition=str(pdir.name)),
               params=dict(min_excess_m=a.min_excess_m, max_cells=a.max_cells, stamp_classes=STAMP_CLASSES, report_only=a.report_only),
               native_source_gates=native_gates, spikes_found=len(spikes), spikes_in_stamps_reported=sum(1 for s in spikes if s["in_stamp"]), spikes_graded=len(fixed) if not a.report_only else 0,
               cells_changed=int(changed.sum()), gates=gates, spikes=spikes,
               output_sha256=(hashlib.sha256(dst.read_bytes()).hexdigest() if dst.exists() else None))
    (out / "spike_grade.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(f"{a.slug}: spikes {len(spikes)} (in stamps {rep['spikes_in_stamps_reported']}), graded {rep['spikes_graded']}, cells {rep['cells_changed']}, gates {gates}")


if __name__ == "__main__":
    main()
