"""S13 W2 round 4 (R131) -- carve preview for L2-a2 (443 features). Same method as carve_l2a1.py: one v7 run per
feature, elementwise-min combine against the real Stage D baseline. 443 x ~5.5s ~= 40.6 min, under the
coordinator's ~50 min budget -- every feature carved, no tertiary sampling needed (reported, not assumed).
"""
import json
import time

import numpy as np

import ws_common as C
import run_carves as RC

OUT = C.WS / "carves_l2a2"
OUT.mkdir(exist_ok=True)


def main():
    geom = C.ETGeom()
    zD = np.load(C.OUTD_B / f"{C.SLUG}_lem.npy").astype(np.float32)
    design = json.loads((C.WS / "control_L2-a2_full.json").read_text(encoding="utf-8"))
    feats = [f for f in design["features"] if f["kind"] in ("trunk_valley", "tributary_valley")]
    by_tier = {}
    for f in feats:
        by_tier.setdefault(f.get("provenance_tag", "?"), 0)
        by_tier[f.get("provenance_tag", "?")] += 1
    print(f"L2-a2: {len(feats)} features to carve; by tier: {by_tier}")

    combined = zD.copy()
    runs_meta = []
    t0 = time.time()
    for i, feat in enumerate(feats):
        meta, glacial_path = RC.run_one(feat, geom, OUT)
        runs_meta.append(meta)
        if glacial_path is not None:
            z = np.load(glacial_path)
            combined = np.minimum(combined, z)
        if (i + 1) % 20 == 0 or i == len(feats) - 1:
            print(f"{i+1}/{len(feats)} {feat['id']} ok={meta['ok']} elapsed_so_far={round(time.time()-t0,1)}s")
    total_elapsed = time.time() - t0

    out_path = OUT / "L2-a2_carved.npy"
    np.save(out_path, combined.astype(np.float32))
    n_fail = sum(1 for r in runs_meta if not r["ok"])
    info = dict(n_features=len(feats), by_tier=by_tier, n_runs=len(feats), n_fail=n_fail,
                total_elapsed_s=round(total_elapsed, 1),
                carved_sha256=C.sha256_array(combined.astype(np.float32)),
                touched_px=int((combined != zD).sum()), runs=runs_meta)
    (OUT / "L2-a2_carve_summary.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print("DONE", "elapsed_s", info["total_elapsed_s"], "touched_px", info["touched_px"], "n_fail", n_fail)


if __name__ == "__main__":
    main()
