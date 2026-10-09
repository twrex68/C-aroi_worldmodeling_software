"""builder_RET STEP 4 driver -- carve preview batches, ONE PER DISTRICT, resumable (per-feature result files on
disk; rerunning this script skips features that already have a successful out_<id>/ dir -- matches builder_W2's
carve_l2a2_resume.py pattern, per the brief).

SCOPE, measured not assumed (see test_single_carve*.py / the report): a single v7 run costs ~5s / ~1 GB peak on
ET's cropped medium-chain window, but ~48s / ~12 GB peak on AU's FULL-SHEET Stage-D baseline (KE's is even larger:
8192x8156 vs AU's 4722x8192). Exhaustive per-feature carving (ET ~3,564 features, KE several thousand more, AU-F1/2/3
~250-330 each) would run 5-70+ hours depending on district -- categorically out of this session's budget. This
script therefore carves a BOUNDED, EVENLY-SAMPLED proof-of-pipeline batch per district (every run still goes
through the real installed script, nothing faked), sized to this session's remaining time, and leaves the rest
queued: rerunning with a larger N_TRUNKS/N_TRIB_PER_TRUNK (or no cap) resumes and extends the same batch.
"""
import json
import sys
from pathlib import Path

import numpy as np

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import carve_lib as CV

CONTROLS = RET / "controls"
OUT = RET / "carves"
OUT.mkdir(exist_ok=True)

# [PROPOSED] per-district sample budget, sized from the measured per-run cost above
SAMPLE_PLAN = {
    "ET": dict(n_trunks=15, n_trib_per_trunk=4),
    "KE": dict(n_trunks=3, n_trib_per_trunk=2),
    "AU-F1": dict(n_trunks=4, n_trib_per_trunk=2),
    "AU-F2": dict(n_trunks=4, n_trib_per_trunk=2),
    "AU-F3": dict(n_trunks=4, n_trib_per_trunk=2),
    # R135: windowed-baseline speedup measured at ~10.7s/run (KT cropped, vs ~48-55s full-sheet) -- ALL 91 KT
    # trunks fit the session budget; LP's crop is much less dramatic (its fjord zone spans nearly the full sheet
    # width) so LP is sampled, not exhaustive -- see the report for the measured per-run cost that drove this.
    "KT": dict(n_trunks=91, n_trib_per_trunk=1),
    "LP": dict(n_trunks=35, n_trib_per_trunk=1),
}


def evenly_sample(items, cap):
    n = len(items)
    if n <= cap:
        return list(range(n))
    idxs = np.linspace(0, n - 1, cap)
    return sorted(set(int(round(i)) for i in idxs))


def select_batch(control, plan):
    feats = control["features"]
    trunks = [f for f in feats if f["kind"] == "trunk_valley"]
    sel_idx = evenly_sample(trunks, plan["n_trunks"])
    sel_trunks = [trunks[i] for i in sel_idx]
    sel_ids = {f["id"] for f in sel_trunks}
    by_trunk = {}
    for f in feats:
        if f["kind"] == "tributary_valley" and f.get("joins") in sel_ids:
            by_trunk.setdefault(f["joins"], []).append(f)
    selected_tribs = []
    for tid in sel_ids:
        tribs = by_trunk.get(tid, [])
        tribs_sorted = sorted(tribs, key=lambda f: -len(f["centreline_native"]))
        selected_tribs.extend(tribs_sorted[:plan["n_trib_per_trunk"]])
    return sel_trunks + selected_tribs


def carve_district(district, control_name):
    control = json.loads((CONTROLS / control_name).read_text(encoding="utf-8"))
    mean_step = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
    plan = SAMPLE_PLAN[district]
    batch = select_batch(control, plan)
    run_dir = OUT / district
    run_dir.mkdir(parents=True, exist_ok=True)
    summary_path = run_dir / "carve_summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else dict(runs=[])
    done_ids = {r["feature_id"] for r in summary["runs"] if r.get("ok")}
    print(f"[{district}] batch={len(batch)} features (n_trunks={plan['n_trunks']}, "
          f"n_trib_per_trunk={plan['n_trib_per_trunk']}); {len(done_ids)} already done", flush=True)
    for i, feat in enumerate(batch, start=1):
        if feat["id"] in done_ids:
            continue
        print(f"  [{district}] {i}/{len(batch)} running {feat['id']} ({feat['kind']}) ...", flush=True)
        meta, glacial_path = CV.run_one(feat, district, run_dir, mean_step=mean_step)
        meta_small = {k: v for k, v in meta.items() if k != "log_tail"}
        summary["runs"].append(meta_small)
        summary_path.write_text(json.dumps(summary, indent=1), encoding="utf-8")
        print(f"    ok={meta['ok']} elapsed={meta['elapsed_seconds']}s peak={meta['peak_ws_gb']}GB", flush=True)
        if not meta["ok"]:
            print("    LOG TAIL:", meta.get("log_tail", "")[-500:], flush=True)

    # combine: elementwise MIN of every successful run's glacial.npy against the Stage-D baseline
    base = CV.DISTRICT_BASELINE[district]
    zD = np.load(base["lem_dir"] / f"{base['slug']}_lem.npy").astype(np.float32)
    combined = zD.copy()
    n_combined = 0
    for r in summary["runs"]:
        if not r.get("ok"):
            continue
        gp = run_dir / f"out_{r['feature_id']}" / f"{base['slug']}_glacial.npy"
        if gp.exists():
            z = np.load(gp)
            combined = np.minimum(combined, z)
            n_combined += 1
    out_path = run_dir / f"{district}_carved_sample.npy"
    np.save(out_path, combined)
    touched = int((combined != zD).sum())
    print(f"[{district}] combined {n_combined} successful runs; touched_px={touched}", flush=True)
    return dict(district=district, batch_size=len(batch), n_ok=sum(1 for r in summary["runs"] if r.get("ok")),
                n_failed=sum(1 for r in summary["runs"] if not r.get("ok")), n_combined=n_combined,
                touched_px=touched, carved_path=str(out_path))


DISTRICT_CONTROL = {
    "ET": "control_ETF-b1_full.json", "KE": "control_KEF-b1_full.json",
    "AU-F1": "control_AUF1-b1_full.json", "AU-F2": "control_AUF2-b1_full.json", "AU-F3": "control_AUF3-b1_full.json",
    "KT": "control_KTF-b1_full.json", "LP": "control_LPF-b1_full.json",
}


def main(districts):
    results = {}
    for d in districts:
        print(f"=== {d} ===", flush=True)
        cpath = CONTROLS / DISTRICT_CONTROL[d]
        if not cpath.exists():
            print(f"  SKIP {d}: control json not built yet ({cpath.name} missing)", flush=True)
            continue
        results[d] = carve_district(d, DISTRICT_CONTROL[d])
    (OUT / "all_districts_carve_summary.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    print("DONE", json.dumps(results, indent=1))


if __name__ == "__main__":
    which = sys.argv[1:] or list(SAMPLE_PLAN.keys())
    main(which)
