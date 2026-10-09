"""S13 W2 round 4 (R131) -- RESUME carve_l2a2.py: the first launch was killed by the Bash tool's default 30-min
background limit at 322/443 features (not a v7 failure -- confirmed via each completed out_<id>/ dir's own
report.json). This script does NOT re-run v7 for any feature whose out_<id>/ already holds a valid
<slug>_glacial.npy (loads it straight from disk, no new subprocess), and only invokes run_one() for the remaining
features, so no compute already spent is lost and no output is silently dropped.
"""
import json
import time

import numpy as np

import ws_common as C
import run_carves as RC

OUT = C.WS / "carves_l2a2"


def main():
    geom = C.ETGeom()
    zD = np.load(C.OUTD_B / f"{C.SLUG}_lem.npy").astype(np.float32)
    design = json.loads((C.WS / "control_L2-a2_full.json").read_text(encoding="utf-8"))
    feats = [f for f in design["features"] if f["kind"] in ("trunk_valley", "tributary_valley")]
    by_tier = {}
    for f in feats:
        by_tier.setdefault(f.get("provenance_tag", "?"), 0)
        by_tier[f.get("provenance_tag", "?")] += 1
    print(f"L2-a2: {len(feats)} features total; by tier: {by_tier}")

    combined = zD.copy()
    runs_meta = []
    n_resumed = 0
    n_new = 0
    t0 = time.time()
    for i, feat in enumerate(feats):
        out_dir = OUT / f"out_{feat['id']}"
        glacial_path = out_dir / f"{C.SLUG}_glacial.npy"
        report_path = out_dir / "report.json"
        if glacial_path.exists() and report_path.exists():
            try:
                rep = json.loads(report_path.read_text(encoding="utf-8"))
                if rep.get("all_green"):
                    z = np.load(glacial_path)
                    combined = np.minimum(combined, z)
                    runs_meta.append(dict(feature_id=feat["id"], kind=feat["kind"], ok=True, resumed=True,
                                           elapsed_seconds=0.0, peak_ws_gb=0.0))
                    n_resumed += 1
                    continue
            except Exception:
                pass  # fall through to re-run if the existing output looks incomplete/corrupt
        meta, glacial_path2 = RC.run_one(feat, geom, OUT)
        meta["resumed"] = False
        runs_meta.append(meta)
        n_new += 1
        if glacial_path2 is not None:
            z = np.load(glacial_path2)
            combined = np.minimum(combined, z)
        if n_new % 20 == 0 or i == len(feats) - 1:
            print(f"{i+1}/{len(feats)} (resumed {n_resumed}, new {n_new}) {feat['id']} ok={meta['ok']} "
                  f"elapsed_so_far={round(time.time()-t0,1)}s")
    total_elapsed = time.time() - t0

    out_path = OUT / "L2-a2_carved.npy"
    np.save(out_path, combined.astype(np.float32))
    n_fail = sum(1 for r in runs_meta if not r["ok"])
    info = dict(n_features=len(feats), by_tier=by_tier, n_runs=len(feats), n_resumed=n_resumed, n_new_runs=n_new,
                n_fail=n_fail, total_elapsed_s_this_session=round(total_elapsed, 1),
                carved_sha256=C.sha256_array(combined.astype(np.float32)),
                touched_px=int((combined != zD).sum()), runs=runs_meta)
    (OUT / "L2-a2_carve_summary.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print("DONE", "resumed", n_resumed, "new", n_new, "fail", n_fail,
          "elapsed_this_session_s", info["total_elapsed_s_this_session"], "touched_px", info["touched_px"])


if __name__ == "__main__":
    main()
