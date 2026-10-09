"""S13 W2 round 3 (R130) -- carve preview for L2-a1, same method as run_carves.py (one v7 run per feature,
elementwise-min combine against the real Stage D baseline, builder_P1/outD_b). L2-a1 has 268 features (71 trunks +
197 tributaries, author strokes + surviving L2-generated systems) -- at ~5.5 s/run that is ~24.6 min, under the
coordinator's ~45 min budget, so EVERY feature is carved (no 50% branch sampling needed; reported, not assumed).
"""
import json
import time

import numpy as np

import ws_common as C
import run_carves as RC   # reuse run_one() unchanged

OUT = C.WS / "carves_l2a1"
OUT.mkdir(exist_ok=True)


def main():
    geom = C.ETGeom()
    zD = np.load(C.OUTD_B / f"{C.SLUG}_lem.npy").astype(np.float32)
    design = json.loads((C.WS / "control_L2-a1_full.json").read_text(encoding="utf-8"))
    feats = [f for f in design["features"] if f["kind"] in ("trunk_valley", "tributary_valley")]
    n_trunks = sum(1 for f in feats if f["kind"] == "trunk_valley")
    n_tribs = len(feats) - n_trunks
    print(f"L2-a1: {n_trunks} trunks + {n_tribs} tributaries = {len(feats)} features to carve")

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

    out_path = OUT / "L2-a1_carved.npy"
    np.save(out_path, combined.astype(np.float32))
    info = dict(n_trunks=n_trunks, n_tribs=n_tribs, n_runs=len(feats), total_elapsed_s=round(total_elapsed, 1),
                carved_sha256=C.sha256_array(combined.astype(np.float32)),
                touched_px=int((combined != zD).sum()),
                runs=runs_meta)
    (OUT / "L2-a1_carve_summary.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print("DONE", "elapsed_s", info["total_elapsed_s"], "touched_px", info["touched_px"])


if __name__ == "__main__":
    main()
