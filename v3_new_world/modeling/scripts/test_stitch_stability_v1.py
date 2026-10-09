"""test_stitch_stability_v1.py -- the STABILITY PROOF of the base-stitch master tiles (WORLD_STITCH_INSTRUCTIONS §10
"tile independence", §11.4) (Agent N, 2026-10-01).

    python test_stitch_stability_v1.py --manifest <manifest dir> --work <scratch dir> --out <report.json> [--ty 4 --tx 8]

  A. SAME GEOGRAPHIC SAMPLES, FOUR WAYS, on a 2 x 2 block of master tiles at (ty, tx):
     normal tiles (2,048 cores) | one monolithic 4,096 x 4,096 window | windows SHIFTED by (+777, +1,234) px |
     each tile SUBDIVIDED into 4 x 4 cores of 512 -> every field bit-identical on every shared pixel (NaN-aware).
  B. INTERRUPT AND RESUME: the producer is hard-killed (os._exit) after a tile's attempt is written and before its commit;
     the rerun recomputes that tile, the interrupted attempt stays preserved in attempts/, never adopted; the new commit
     equals the uninterrupted result.
  C. CORRUPT / MISSING TILE REFUSED: one committed file has a byte flipped, another is deleted; the rerun refuses /
     notices both (ledger 'refused' / recompute), recomputes them, and the new decoded hashes equal the originals.
  D. CHANGED DEPENDENCY: with one tile's dependency digest altered in a copy of the manifest, that tile is not reused.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cearoi_world_stitch_lib_v1 as L  # noqa: E402

PROD = HERE / "c1_world_master_v1.py"


def eq(a, b):
    if a.dtype.kind == "f":
        return bool(np.array_equal(a, b, equal_nan=True))
    return bool(np.array_equal(a, b))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ty", type=int, default=4)
    ap.add_argument("--tx", type=int, default=8)
    a = ap.parse_args()
    work = Path(a.work)
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    man = json.loads((Path(a.manifest) / "stitch_input_manifest.json").read_text(encoding="utf-8"))
    deps = {d["tile_id"]: d for d in json.loads((Path(a.manifest) / "tile_dependencies.json").read_text(encoding="utf-8"))["master"]}
    alltiles = {(t["ty"], t["tx"]): t for t in L.tiles("master")}
    blk = [alltiles[(a.ty + i, a.tx + j)] for i in (0, 1) for j in (0, 1)]
    slugs = sorted(set(s for t in blk for s in deps[t["tile_id"]]["sources"]))
    srcs = L.load_sources(man, slugs=slugs)
    rep = dict(block=[t["tile_id"] for t in blk], sources=slugs)
    # A. four ways
    Y0, X0 = blk[0]["y0"], blk[0]["x0"]
    Y1, X1 = blk[3]["y1"], blk[3]["x1"]
    mono, _ = L.sample_block("master", Y0, Y1, X0, X1, srcs)
    normal = {k: np.empty_like(v) for k, v in mono.items()}
    for t in blk:
        f, _ = L.sample_block("master", t["y0"], t["y1"], t["x0"], t["x1"], srcs)
        for k, v in f.items():
            normal[k][t["y0"] - Y0:t["y1"] - Y0, t["x0"] - X0:t["x1"] - X0] = v
    sub = {k: np.empty_like(v) for k, v in mono.items()}
    for t in blk:
        for i in range(4):
            for j in range(4):
                ya, yb = t["y0"] + 512 * i, min(t["y1"], t["y0"] + 512 * (i + 1))
                xa, xb = t["x0"] + 512 * j, min(t["x1"], t["x0"] + 512 * (j + 1))
                f, _ = L.sample_block("master", ya, yb, xa, xb, srcs)
                for k, v in f.items():
                    sub[k][ya - Y0:yb - Y0, xa - X0:xb - X0] = v
    shifted = {}
    sy, sx = 777, 1234
    sh, _ = L.sample_block("master", Y0 + sy, Y0 + sy + 2048, X0 + sx, X0 + sx + 2048, srcs)
    resA = {}
    for k in mono:
        resA[k] = dict(normal_eq_mono=eq(normal[k], mono[k]), subdivided_eq_mono=eq(sub[k], mono[k]),
                       shifted_eq_mono=eq(sh[k], mono[k][sy:sy + 2048, sx:sx + 2048]))
    rep["A_tile_independence"] = resA
    rep["A_all_equal"] = all(all(v.values()) for v in resA.values())
    print("A:", rep["A_all_equal"], flush=True)
    # B. interrupt and resume (3 tiles of the block through the producer)
    ids = ",".join(t["tile_id"] for t in blk[:3])
    w2 = work / "prod"
    env = dict(os.environ, CEAROI_STITCH_TEST_KILL_AFTER_ATTEMPT=blk[1]["tile_id"])
    r1 = subprocess.run([sys.executable, str(PROD), "--manifest", a.manifest, "--work", str(w2), "--tiles", ids],
                        env=env, capture_output=True, text=True)
    led1 = L.ledger_read(w2 / "tile_ledger.jsonl")
    parts = sorted(p.name for p in (w2 / "attempts").glob("*.part"))
    r2 = subprocess.run([sys.executable, str(PROD), "--manifest", a.manifest, "--work", str(w2), "--tiles", ids],
                        capture_output=True, text=True)
    led2 = L.ledger_read(w2 / "tile_ledger.jsonl")
    parts2 = sorted(p.name for p in (w2 / "attempts").glob("*.part"))
    ok_b = (r1.returncode == 9 and blk[1]["tile_id"] not in led1 and blk[0]["tile_id"] in led1 and len(parts) == 1
            and blk[1]["tile_id"] in led2 and parts2 == parts)
    # the resumed commit equals the in-memory normal result
    f_b, _ = L.read_tile(w2 / led2[blk[1]["tile_id"]]["file"], [k for k, _ in L.MASTER_FIELDS])
    t = blk[1]
    same_b = all(eq(f_b[k], normal[k][t["y0"] - Y0:t["y1"] - Y0, t["x0"] - X0:t["x1"] - X0]) for k in f_b)
    rep["B_interrupt_resume"] = dict(first_run_exit=r1.returncode, killed_tile=blk[1]["tile_id"],
                                     committed_after_kill=sorted(led1), preserved_attempts=parts,
                                     committed_after_resume=sorted(led2), attempts_after_resume=parts2,
                                     resumed_equals_uninterrupted=same_b, ok=bool(ok_b and same_b))
    print("B:", rep["B_interrupt_resume"]["ok"], flush=True)
    # C. corrupt / missing refused
    h0 = {k: v["decoded_sha256"] for k, v in led2.items()}
    p_corrupt = w2 / led2[blk[0]["tile_id"]]["file"]
    b = bytearray(p_corrupt.read_bytes()); b[len(b) // 2] ^= 0xFF; p_corrupt.write_bytes(bytes(b))
    p_missing = w2 / led2[blk[2]["tile_id"]]["file"]
    p_missing.unlink()
    r3 = subprocess.run([sys.executable, str(PROD), "--manifest", a.manifest, "--work", str(w2), "--tiles", ids],
                        capture_output=True, text=True)
    led3 = L.ledger_read(w2 / "tile_ledger.jsonl")
    lines = [json.loads(x) for x in open(w2 / "tile_ledger.jsonl", encoding="utf-8")]
    refused = [x for x in lines if x.get("status") == "refused"]
    rejected = sorted(p.name for p in (w2 / "rejected").glob("*")) if (w2 / "rejected").exists() else []
    rep["C_corrupt_missing"] = dict(refused_lines=refused, rejected_files=rejected,
                                    recomputed_equal={k: led3[k]["decoded_sha256"] == h0[k] for k in h0},
                                    stdout_tail=r3.stdout[-600:],
                                    ok=bool(len(refused) >= 2 and all(led3[k]["decoded_sha256"] == h0[k] for k in h0)))
    print("C:", rep["C_corrupt_missing"]["ok"], flush=True)
    # D. changed dependency
    m2 = work / "manifest_changed"
    shutil.copytree(a.manifest, m2)
    td = json.loads((m2 / "tile_dependencies.json").read_text(encoding="utf-8"))
    for d in td["master"]:
        if d["tile_id"] == blk[0]["tile_id"]:
            d["dependency_digest"] = "0" * 64
    (m2 / "tile_dependencies.json").write_text(json.dumps(td), encoding="utf-8")
    r4 = subprocess.run([sys.executable, str(PROD), "--manifest", str(m2), "--work", str(w2), "--tiles", ids],
                        capture_output=True, text=True)
    led4 = L.ledger_read(w2 / "tile_ledger.jsonl")
    rep["D_changed_dependency"] = dict(stdout_tail=r4.stdout[-400:],
                                       recomputed=led4[blk[0]["tile_id"]]["dependency_digest"] == "0" * 64,
                                       others_reused=led4[blk[1]["tile_id"]]["attempt"] == led3[blk[1]["tile_id"]]["attempt"],
                                       ok=bool(led4[blk[0]["tile_id"]]["dependency_digest"] == "0" * 64
                                               and led4[blk[1]["tile_id"]]["attempt"] == led3[blk[1]["tile_id"]]["attempt"]))
    print("D:", rep["D_changed_dependency"]["ok"], flush=True)
    rep["ALL_OK"] = bool(rep["A_all_equal"] and rep["B_interrupt_resume"]["ok"] and rep["C_corrupt_missing"]["ok"]
                         and rep["D_changed_dependency"]["ok"])
    Path(a.out).write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    print("ALL_OK" if rep["ALL_OK"] else "FAILED")


if __name__ == "__main__":
    main()
