"""agent_H2 (after agent_H/bitexact.py, stricter): bit-exact comparison of two driver window runs.
  arrays: every *.npy byte for byte (shape, dtype, bytes); every *.npz key; every other *.json parsed (volatile keys stripped);
  report.json: EVERY key compared except the identity/timing ones (producer, generation, date, tag, seconds) -- the v32 block
  and the tile ledger included (the ledger rows minus seconds / warm_step / pid: tile, bbox, sig, steps, iso_factor,
  resampled, ...); the work folders' tile checkpoints: z bytes and meta (minus the volatile keys).
python bitexact2.py RUN_A RUN_B [OUT.json]"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

AG = Path(__file__).resolve().parent
SKIP = {"producer", "generation", "date", "tag", "seconds"}
VOL = ("seconds", "warm_step", "pid", "elapsed")


def strip(d):
    if isinstance(d, dict):
        return {k: strip(v) for k, v in d.items() if k not in VOL}
    if isinstance(d, list):
        return [strip(v) for v in d]
    return d


def main():
    na, nb = sys.argv[1], sys.argv[2]
    a, b = AG / "runs" / na, AG / "runs" / nb
    res = dict(a=na, b=nb, arrays={}, npz={}, json={}, report={}, work_tiles={})
    fa = sorted(p.name for p in a.iterdir()); fb = sorted(p.name for p in b.iterdir())
    res["files_only_a"] = sorted(set(fa) - set(fb)); res["files_only_b"] = sorted(set(fb) - set(fa))
    for f in fa:
        if f not in fb:
            continue
        if f.endswith(".npy"):
            x, y = np.load(a / f), np.load(b / f)
            res["arrays"][f] = dict(equal=bool(x.shape == y.shape and x.dtype == y.dtype and x.tobytes() == y.tobytes()),
                                    sha_a=hashlib.sha256(x.tobytes()).hexdigest()[:16], sha_b=hashlib.sha256(y.tobytes()).hexdigest()[:16])
        elif f.endswith(".npz"):
            x, y = np.load(a / f), np.load(b / f)
            res["npz"][f] = bool(set(x.files) == set(y.files) and all(np.array_equal(x[k], y[k]) for k in x.files))
        elif f.endswith(".json") and f != "report.json":
            res["json"][f] = strip(json.loads((a / f).read_text(encoding="utf-8"))) == strip(json.loads((b / f).read_text(encoding="utf-8")))
    ra = json.loads((a / "report.json").read_text(encoding="utf-8")); rb = json.loads((b / "report.json").read_text(encoding="utf-8"))
    keys = sorted((set(ra) | set(rb)) - SKIP)
    diff = [k for k in keys if strip(ra.get(k)) != strip(rb.get(k))]
    res["report"] = dict(keys_compared=len(keys), differing=diff, only_a=sorted(set(ra) - set(rb)), only_b=sorted(set(rb) - set(ra)),
                         tile_ledger_rows=[len(ra.get("tile_ledger", [])), len(rb.get("tile_ledger", []))])
    res["tile_ledger"] = [dict(tile=t["tile"], sig_tail=t["sig"][-120:], steps=t["steps"], iso_factor=t.get("iso_factor"), resampled=t.get("resampled"))
                          for t in ra.get("tile_ledger", [])]
    wa, wb = AG / "work" / na, AG / "work" / nb
    for p in sorted(wa.glob("tile_*.npz")):
        q = wb / p.name
        if not q.exists():
            res["work_tiles"][p.name] = "missing in b"
            continue
        x, y = np.load(p), np.load(q)
        ma = strip(json.loads(str(x["meta"]))); mb = strip(json.loads(str(y["meta"])))
        res["work_tiles"][p.name] = dict(z_equal=bool(x["z"].tobytes() == y["z"].tobytes() and x["z"].shape == y["z"].shape),
                                         bbox_equal=bool(np.array_equal(x["bbox"], y["bbox"])), meta_equal=ma == mb)
    ok = (all(v["equal"] for v in res["arrays"].values()) and all(res["npz"].values()) and all(res["json"].values()) and not diff
          and not res["files_only_a"] and not res["files_only_b"]
          and all(isinstance(v, dict) and all(v.values()) for v in res["work_tiles"].values()))
    res["verdict"] = "ALL_BIT_EXACT" if ok else "DIFFERS"
    print(json.dumps(res, indent=1))
    if len(sys.argv) > 3:
        Path(sys.argv[3]).parent.mkdir(parents=True, exist_ok=True)
        Path(sys.argv[3]).write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
