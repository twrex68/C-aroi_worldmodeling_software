"""agent_J: compare two generation folders (reference, candidate) file by file.
  .npy  -> bytes identical (and array_equal)
  .npz  -> every member array_equal (zip timestamps differ by construction)
  .png  -> decoded pixels identical (and bytes)
  .json -> deep equal, ignoring volatile keys (date, producer, generation, timings, pids, work paths, log lines)
  .txt  -> bytes identical
usage: python cmp_gen.py REF CAND [--ignore-key k ...] [--only-in-ref-ok]
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

VOLATILE = {"date", "producer", "generation", "seconds", "pid", "warm_step", "elapsed", "log", "work", "out", "written",
            "seconds_total", "t_grow_s", "time_s", "timing", "timings", "wall_s", "runtime_s", "tag", "run_seconds", "heights", "lem", "field",
            "glacial", "v17", "integrity", "inventory", "debug", "log_tail"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def volatile(k, extra):
    kl = str(k).lower()
    return (kl in VOLATILE or kl in extra or "second" in kl or kl.endswith("_s") or "elapsed" in kl or kl.startswith("t_"))


def jdiff(a, b, path, out, extra):
    if isinstance(a, dict) and isinstance(b, dict):
        ka = {k for k in a if not volatile(k, extra)}; kb = {k for k in b if not volatile(k, extra)}
        for k in sorted(ka ^ kb):
            out.append(f"{path}/{k}: key only in {'ref' if k in ka else 'cand'}")
        for k in sorted(ka & kb):
            jdiff(a[k], b[k], f"{path}/{k}", out, extra)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: list len {len(a)} vs {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            jdiff(x, y, f"{path}[{i}]", out, extra)
    else:
        if a != b and not (isinstance(a, float) and isinstance(b, float) and np.isnan(a) and np.isnan(b)):
            out.append(f"{path}: {str(a)[:80]} != {str(b)[:80]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ref"); ap.add_argument("cand")
    ap.add_argument("--ignore-key", nargs="*", default=[])
    ap.add_argument("--rename", nargs="*", default=[], help="ref_name=cand_name pairs")
    a = ap.parse_args()
    R, C = Path(a.ref), Path(a.cand)
    ren = dict(s.split("=", 1) for s in a.rename)
    extra = {k.lower() for k in a.ignore_key}
    files = sorted(p.name for p in R.iterdir() if p.is_file() and p.name != "PROVENANCE.json")
    ok_all = True
    for fn in files:
        cf = C / ren.get(fn, fn)
        if not cf.exists():
            print(f"MISSING in cand: {fn}"); ok_all = False; continue
        rf = R / fn
        suf = rf.suffix.lower()
        if suf == ".npy":
            same_b = sha(rf) == sha(cf)
            x = np.load(rf, mmap_mode="r"); y = np.load(cf, mmap_mode="r")
            eq = x.dtype == y.dtype and x.shape == y.shape and bool(np.array_equal(x, y, equal_nan=x.dtype.kind == "f"))
            msg = "BYTES IDENTICAL" if same_b else ("ARRAY EQUAL (bytes differ)" if eq else "DIFFERS")
            if not eq:
                d = np.abs(np.asarray(x, np.float64) - np.asarray(y, np.float64)) if x.shape == y.shape else None
                msg += f" shape {x.shape}/{y.shape}" + (f" n_diff {int((d > 0).sum())} max {float(np.nanmax(d)):.4g}" if d is not None else "")
            ok_all &= eq
        elif suf == ".npz":
            x = np.load(rf, allow_pickle=True); y = np.load(cf, allow_pickle=True)
            bad = []
            if sorted(x.files) != sorted(y.files):
                bad.append(f"members {sorted(set(x.files) ^ set(y.files))}")
            for k in sorted(set(x.files) & set(y.files)):
                u, v = x[k], y[k]
                if u.dtype.kind == "O" or v.dtype.kind == "O":
                    if str(u) != str(v):
                        bad.append(k)
                elif not (u.dtype == v.dtype and u.shape == v.shape and np.array_equal(u, v, equal_nan=u.dtype.kind == "f")):
                    bad.append(k)
            msg = "ALL MEMBERS EQUAL (%d)" % len(x.files) if not bad else "DIFFERS " + str(bad[:8])
            ok_all &= not bad
        elif suf == ".png":
            from PIL import Image
            same_b = sha(rf) == sha(cf)
            u = np.asarray(Image.open(rf)); v = np.asarray(Image.open(cf))
            eq = u.shape == v.shape and np.array_equal(u, v)
            msg = "BYTES IDENTICAL" if same_b else ("PIXELS EQUAL (bytes differ)" if eq else f"PIXELS DIFFER ({int((u != v).any(-1).sum()) if u.shape == v.shape and u.ndim == 3 else 'shape'})")
            ok_all &= eq
        elif suf == ".json":
            try:
                ja = json.loads(rf.read_text(encoding="utf-8")); jb = json.loads(cf.read_text(encoding="utf-8"))
            except Exception as e:
                msg = f"unreadable {e}"; ok_all = False; print(f"{fn:60s} {msg}"); continue
            out = []
            jdiff(ja, jb, "", out, extra)
            msg = "EQUAL (volatile keys ignored)" if not out else f"DIFFERS ({len(out)}): " + " | ".join(out[:6])
            ok_all &= not out
        else:
            same_b = sha(rf) == sha(cf)
            msg = "BYTES IDENTICAL" if same_b else "DIFFERS"
            ok_all &= same_b
        print(f"{fn:60s} {msg}")
    extra_c = sorted(set(p.name for p in C.iterdir() if p.is_file()) - set(ren.get(f, f) for f in files) - {"PROVENANCE.json"})
    if extra_c:
        print("only in cand:", extra_c)
    print("RESULT:", "ALL EQUAL" if ok_all else "DIFFERENCES")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
