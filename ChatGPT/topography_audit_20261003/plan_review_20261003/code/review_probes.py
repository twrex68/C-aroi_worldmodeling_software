"""Bounded, read-only source checks for the S13 plan review.

Writes only into this review package. Does not run the terrain engine.
The toy flood is an independent synthetic counterexample, not a production validator.
"""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import heapq
import json
import math
from collections import Counter
import numpy as np

OUT = Path(__file__).resolve().parents[1]
ROOT = OUT.parents[2]
RF = ROOT / "v3_new_world/modeling/intermediates/rf1"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def write(name, value):
    p = OUT / "evidence" / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def toy_flood(z, extra_seeds=()):
    h, w = z.shape
    done = np.zeros(z.shape, bool)
    f = z.copy()
    q = []
    seeds = {(y, x) for y in range(h) for x in range(w)
             if y in (0, h-1) or x in (0, w-1)} | set(extra_seeds)
    for y, x in seeds:
        done[y, x] = True
        heapq.heappush(q, (float(z[y, x]), y, x))
    while q:
        v, y, x = heapq.heappop(q)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                yy, xx = y+dy, x+dx
                if 0 <= yy < h and 0 <= xx < w and not done[yy, xx]:
                    done[yy, xx] = True
                    f[yy, xx] = max(v, z[yy, xx])
                    heapq.heappush(q, (float(f[yy, xx]), yy, xx))
    return f


def main():
    files = [
        "CEAROI_S13_FINAL_TERRAIN_PLAN_2026-10-03.md",
        "CEAROI_PROJECT_AND_GOALS.md", "CEAROI_S12_HANDOFF_MEDIUM_UPDATE_2026-10-03.md",
        "CEAROI_DISK_RETENTION_TRIAGE_2026-10-03.md",
        "AGENTS.md", "ChatGPT/AGENTS.md", ".claude/agents/cearoi-runner-sonnet5.md",
        "AUTHOR_RULINGS_2026-10-02_R117.md", "AUTHOR_RULINGS_2026-10-02_R119.md",
        "AUTHOR_RULINGS_2026-10-02_R124.md", "AUTHOR_RULINGS_2026-10-02_R125.md",
        "AUTHOR_RULINGS_2026-10-01_R108.md", "AUTHOR_RULINGS_2026-09-27_R104.md",
        "v3_new_world/modeling/scripts/c1_s13_basin_inventory_v1.py",
        "v3_new_world/modeling/scripts/l3_mountain_lem_v41.py",
        "v3_new_world/modeling/scripts/c1_etopo_windows_v1.py",
        "modeling/cearoi_model/SCOPE_AND_STOPPING.md",
    ]
    for tag in ("w1c2", "w1m2"):
        for name in ("summary.json", "basin_inventory.csv"):
            files.append(f"v3_new_world/modeling/intermediates/rf1/basin_inventory_20261003_{tag}_ela_tarem/{name}")
    manifest = []
    for rel in files:
        src = ROOT / rel
        target = OUT / "sources" / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        data = src.read_bytes()
        target.write_bytes(data)
        manifest.append({"source": str(src), "snapshot": str(target.relative_to(OUT)),
                         "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                         "source_mtime_utc": datetime.fromtimestamp(src.stat().st_mtime, timezone.utc).isoformat()})
    write("source_manifest.json", {"captured_utc": datetime.now(timezone.utc).isoformat(), "files": manifest})

    # Exactly the scalar pre-raise equation in v41, holding its other fields fixed.
    uplift = []
    for q in (0.25, 0.5, 0.9, 0.95, 1.0):
        f = lambda zs: zs + max(2500.0-zs, 0.0)*q
        uplift.append({"q": q, "z_start_m": 1200, "authored_valley_cut_m": 300,
                       "surviving_cut_m": f(1200)-f(900), "surviving_fraction": 1-q})
    # A mountain-rim basin with a wholly plain-class floor: an H3 false negative.
    z = np.zeros((9, 9), float)
    z[1:8, 1:8] = 1000
    z[2:7, 2:7] = 100
    cls = np.full((9, 9), 12)
    cls[1:8, 1:8] = 4
    cls[2:7, 2:7] = 12
    dep = toy_flood(z)-z > .5
    lake_dep = toy_flood(z, [(4, 4)])-z > .5
    result = {
        "scope": "Analytic and synthetic checks only; not production terrain reruns.",
        "pre_raise": uplift,
        "mountain_enclosed_plain_floor": {
            "cell_area_km2": 100, "closed_floor_area_km2": int(dep.sum())*100,
            "spill_depth_m": 900, "mountain_share_of_depression_floor": float(np.isin(cls[dep], (4,5,6,11)).mean()),
            "H3_floor_share_test_selects": bool(np.isin(cls[dep], (4,5,6,11)).mean() >= .5),
            "depressed_cells_ocean_boundary_only": int(dep.sum()),
            "depressed_cells_with_unverified_lake_seed_at_centre": int(lake_dep.sum()),
            "interpretation": "A 2500 km2 plain-floor basin enclosed by mountains is missed by mountain floor share. Treating its centre lake as a terminal hides the closed system, without proving any lake outflow or balance."
        },
        "outlet_dimensions": {
            "500_km_reach_drop_at_2_to_6_m_per_km_m": [1000,3000],
            "1000_m_cut_wall_run_at_30_deg_km": 1/math.tan(math.radians(30)),
            "plan_blend_width_for_0_5_km_half_width_km": 1,
            "illustrative_500_km_x_2_km_x_0_2_km_mean_cut_volume_km3": 500*2*.2,
        }
    }
    write("analytic_probes.json", result)

    datasets = {}
    arrays = {}
    for key, tag in (("baseline", "w1c2"), ("m2", "w1m2")):
        d = RF / f"basin_inventory_20261003_{tag}_ela_tarem"
        with (d / "basin_inventory.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        chosen = [r for r in rows if 10 <= float(r["area_km2"]) < 1000 and float(r["max_depth_m"]) > 100]
        datasets[key] = {"summary": json.loads((d/"summary.json").read_text()),
                         "small_deep_count_from_csv": len(chosen),
                         "small_deep_mountain_count_from_csv": sum(r["kind"] == "mountain" for r in chosen),
                         "selected_ids": [int(r["id"]) for r in chosen]}
        p = d / "ela_tarem_depression_labels.npz"
        with np.load(p) as n:
            arrays[key] = n["labels"]
        datasets[key]["labels_source_sha256"] = digest(p)
    a, b = arrays["baseline"], arrays["m2"]
    multiplier = int(b.max())+1
    overlap = Counter()
    m2size = np.zeros(multiplier, dtype=np.int64)
    for y in range(0, a.shape[0], 256):
        aa, bb = a[y:y+256], b[y:y+256]
        m2size += np.bincount(bb.ravel(), minlength=multiplier)
        mask = (aa > 0) & (bb > 0)
        pair, count = np.unique(aa[mask].astype(np.int64)*multiplier+bb[mask], return_counts=True)
        overlap.update({int(p): int(n) for p,n in zip(pair,count)})
    matches = {}
    for pair, n in overlap.items():
        old, new = divmod(pair,multiplier)
        matches.setdefault(new, []).append((old,n))
    selected = datasets["m2"]["selected_ids"]
    report = []
    for new in selected:
        parents = sorted(matches.get(new, []), key=lambda x: -x[1])
        report.append({"m2_id": new, "pixels": int(m2size[new]), "old_components_overlapped": len(parents),
                       "old_overlap_pixel_fraction": sum(n for _,n in parents)/int(m2size[new]),
                       "dominant_old_id": parents[0][0] if parents else None,
                       "dominant_old_pixel_fraction": parents[0][1]/int(m2size[new]) if parents else 0})
    write("inventory_reconciliation.json", {
        "datasets": datasets,
        "spatial_overlap_method": "Same-grid positive depression labels; pixel overlaps (not area-weighted). This identifies overlap, not causal births or physical basin identity. No-overlap is not proof a basin is new: boundaries can move. CSV thresholds are rounded producer values.",
        "m2_small_deep_with_any_baseline_overlap": sum(r["old_components_overlapped"] > 0 for r in report),
        "m2_small_deep_with_ge_50pct_baseline_overlap": sum(r["old_overlap_pixel_fraction"] >= .5 for r in report),
        "m2_small_deep_without_baseline_overlap": sum(r["old_components_overlapped"] == 0 for r in report),
        "matches": report
    })
    print(json.dumps({"snapshots": len(manifest), "small_deep_counts": {k:v["small_deep_count_from_csv"] for k,v in datasets.items()},
                      "m2_overlap": sum(r["old_components_overlapped"] > 0 for r in report),
                      "m2_no_overlap": sum(r["old_components_overlapped"] == 0 for r in report),
                      "toy": result["mountain_enclosed_plain_floor"]}, indent=2))


if __name__ == "__main__":
    main()
