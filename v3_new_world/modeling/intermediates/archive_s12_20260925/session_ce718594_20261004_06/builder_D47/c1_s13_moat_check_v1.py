#!/usr/bin/env python3
"""
c1_s13_moat_check_v1.py -- [PROPOSED, builder_D47 scratch candidate] the H13 moat detector (D47,
R129, plan CEAROI_S13_FINAL_TERRAIN_PLAN_2026-10-03 r2 sec 2.1 row H13).

For every range/lone/volcanic stamp component (partition cls in {4 range, 5 lone}) on a sheet's
final candidate, measures the ring-minimum profile 0-20 km [PROPOSED] outward from the stamp
(same landmass only, excluding other stamps and water) against the surrounding upland level (p50
of the 10-20 km annulus [PROPOSED]), and flags a component when the profile shows a TRUE ring: an
interior local minimum that the terrain RISES BACK from by >= --margin-m [PROPOSED, default 30 m]
before 20 km, sitting that same amount or more below the surrounding level.

This is NOT a simple near-vs-far comparison: an ordinary mountain-to-plain taper is also "lower
far away than near the peak" and is not a moat (see lib_moat_v1._moat_from_profile and the
builder's report for why the azimuthal-mean-only version of this test misses 2 of the 4 sites the
author named as clear examples, while the octant-stratified version below catches all 4). Because
several named stamps are long, bent ridges rather than domes, the test is run independently on 8
compass octants (direction taken from the EDT nearest-stamp-pixel, so it follows the stamp's own
outline, not one global centroid) and a component is flagged if ANY octant shows a true moat.

Usage:
    python c1_s13_moat_check_v1.py --slug alturasia \
        --candidate-dir drainage_integrity_20261001_c2_alturasia --elev-file alturasia_elev_integrity.npy \
        --partition-dir partition_20260924_v17d_alturasia --out <workspace>/detector_out_alturasia

Null-path / safety: READS ONLY from rf1 (never writes there); all output goes under --out, which
must be inside this builder's own scratch workspace (refuses otherwise). Thresholds marked
[PROPOSED] below are exactly the ones named in plan H13 ("within 20 km [PROPOSED]", "> 30 m
[PROPOSED] below the surrounding level"); min_px and margin_m are this builder's own proposals,
not ruled anywhere.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

WS = Path(__file__).resolve().parent
sys.path.insert(0, str(WS))
import lib_moat_v1 as M  # noqa: E402
from mem_probe_v1 import peak_working_set_mb  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--candidate-dir", required=True, help="rf1 directory holding the final elevation surface")
    ap.add_argument("--elev-file", required=True, help="filename within --candidate-dir")
    ap.add_argument("--partition-dir", required=True, help="rf1 partition directory name")
    ap.add_argument("--out", required=True, help="output directory (must be under this workspace)")
    ap.add_argument("--min-px", type=int, default=20, help="[PROPOSED] drop stamp components smaller than this (speck exemption, cf. H7)")
    ap.add_argument("--collar-km", type=float, default=20.0, help="[PROPOSED, H13] ring search radius")
    ap.add_argument("--ann-lo-km", type=float, default=10.0, help="[PROPOSED] surrounding-level annulus inner radius")
    ap.add_argument("--ann-hi-km", type=float, default=20.0, help="[PROPOSED] surrounding-level annulus outer radius")
    ap.add_argument("--margin-m", type=float, default=30.0, help="[PROPOSED, H13] recovery / depth threshold to flag")
    ap.add_argument("--min-octants", type=int, default=1,
                     help="[PROPOSED, builder's own addition -- NOT in H13] require the true-ring pattern in at least "
                          "this many of 8 compass octants before flagging; H13's literal wording is silent on this and "
                          "--min-octants 1 reproduces it -- see the report for why 1 saturates the sheet")
    ap.add_argument("--worst-n", type=int, default=15)
    a = ap.parse_args()

    out = Path(a.out)
    if not str(out.resolve()).startswith(str(WS.resolve())):
        raise SystemExit(f"REFUSED: --out must be inside the builder workspace {WS}, got {out}")
    out.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    elev_path = M.RF / a.candidate_dir / a.elev_file
    d = M.load_candidate(a.slug, elev_path, a.partition_dir)
    cls, elev, dy, dx = d["cls"], d["elev"], d["dy"], d["dx"]
    lab, keep_ids = M.stamp_components(cls, min_px=a.min_px)
    print(f"[{a.slug}] {len(keep_ids)} stamp components (>= {a.min_px} px) out of {lab.max()} labeled; "
          f"grid {cls.shape}, dy={dy:.3f} dx={dx:.3f} km/px")

    rows = []
    n_err = 0
    for i, cid in enumerate(keep_ids):
        try:
            rm = M.ring_metrics_for_component(elev, cls, lab, int(cid), dy, dx,
                                               collar_km=a.collar_km, ann_lo_km=a.ann_lo_km, ann_hi_km=a.ann_hi_km)
        except Exception as e:
            n_err += 1
            continue
        if not rm.get("ok"):
            continue
        # per component: rank octants by recovery-validated depth-below-surround; flag only if at
        # least --min-octants of them clear --margin-m (default 1/30 m reproduces H13's literal
        # wording; see the report for why that saturates the sheet, and why a stricter setting is
        # proposed for an actual accept/reject gate).
        oct_depths = []
        for name, v in rm["octant_profile"].items():
            if v is None or not v["moat"]["is_moat"]:
                continue
            oct_depths.append((v["far_p50_m"] - v["moat"]["min_m"], name))
        oct_depths.sort(reverse=True)
        qualifying = [od for od in oct_depths if od[0] >= a.margin_m]
        flagged = len(qualifying) >= a.min_octants
        worst_oct = oct_depths[0][1] if oct_depths else None
        worst_depth = oct_depths[0][0] if oct_depths else 0.0
        n_qualifying_octants = len(qualifying)
        comp_mask_size = int((lab == cid).sum())
        rows.append(dict(comp_id=int(cid), size_px=comp_mask_size, size_km2=round(comp_mask_size * dy * dx, 1),
                          flagged=bool(flagged), worst_octant=worst_oct, depth_below_surround_m=round(worst_depth, 1),
                          n_qualifying_octants=n_qualifying_octants,
                          ring_min_yx=rm.get("ring_min_abs_yx"), surrounding_upland_p50_m=round(rm["surrounding_upland_p50_m"], 1),
                          azimuthal_mean_is_moat=bool(rm["moat_azimuthal_mean"]["is_moat"])))
        if (i + 1) % 20 == 0:
            print(f"  ... {i + 1}/{len(keep_ids)} components processed")

    n_flagged = sum(r["flagged"] for r in rows)
    worst = sorted(rows, key=lambda r: -r["depth_below_surround_m"])[:a.worst_n]

    dt = time.perf_counter() - t0
    mem = peak_working_set_mb()
    report = dict(
        producer="c1_s13_moat_check_v1.py [PROPOSED]", slug=a.slug,
        candidate=str(elev_path), partition=a.partition_dir,
        params=dict(min_px=a.min_px, collar_km=a.collar_km, ann_lo_km=a.ann_lo_km, ann_hi_km=a.ann_hi_km,
                    margin_m=a.margin_m, min_octants=a.min_octants),
        n_components_total_labeled=int(lab.max()), n_components_checked=len(rows), n_components_errored=n_err,
        n_flagged=int(n_flagged), worst=worst, all_components=rows,
        elapsed_s=round(dt, 1), peak_working_set_mb=round(mem, 1) if mem else None,
    )
    (out / f"moat_check_{a.slug}.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    print(f"\n[{a.slug}] checked {len(rows)} components ({n_err} errored/skipped): {n_flagged} FLAGGED "
          f"(> {a.margin_m} m recovery-validated ring depth)")
    print(f"elapsed {dt:.1f} s, peak working set {mem:.1f} MB" if mem else f"elapsed {dt:.1f} s")
    print(f"wrote {out / f'moat_check_{a.slug}.json'}")
    print("\nworst", min(a.worst_n, len(worst)), "components:")
    for r in worst:
        print(f"  comp {r['comp_id']:>5}  size={r['size_km2']:>9.1f} km2  depth_below_surround={r['depth_below_surround_m']:>7.1f} m "
              f" octant={r['worst_octant']}  yx={r['ring_min_yx']}  flagged={r['flagged']}")


if __name__ == "__main__":
    main()
