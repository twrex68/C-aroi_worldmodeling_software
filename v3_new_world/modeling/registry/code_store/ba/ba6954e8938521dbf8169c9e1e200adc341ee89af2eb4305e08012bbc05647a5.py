"""Integrity guard for expensive arrays (R-S4-2).

The VM intermittently corrupts process state under CPU contention (see
derivations/13_render_sigfpe.md): a numpy loop takes SIGFPE, an unrelated bash loop reported
"stack smashing detected". Everything observed so far CRASHES rather than corrupts silently, but
a 265 MB elevation field that fed L4-L9 is expensive enough to guard.

Every array written by the pipeline gets a sidecar <path>.integrity.json holding a SHA-256 of the
raw bytes plus a small stats block. verify() re-checks both on load and raises on a mismatch, so a
corrupted array is caught where it is read rather than where its climate looks wrong.

    from l3_integrity import stamp, verify, load_checked
    stamp("intermediates/rf1/cont_elev_lp_rf1.npy", h, note="...")   # after np.save
    h = load_checked("intermediates/rf1/cont_elev_lp_rf1.npy")        # raises IntegrityError

CLI:  python3 scripts/l3_integrity.py stamp  PATH [PATH ...]     stamp existing files
      python3 scripts/l3_integrity.py verify PATH [PATH ...]     check and report
"""
import sys, os, json, hashlib
import numpy as np

class IntegrityError(RuntimeError): pass

def _sha256(path, chunk=1 << 22):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()

def _stats(a):
    a = np.asarray(a)
    d = {"shape": list(a.shape), "dtype": str(a.dtype), "n": int(a.size)}
    if a.dtype.kind == "f":
        fin = np.isfinite(a)
        d["nan"] = int(np.isnan(a).sum()); d["inf"] = int(np.isinf(a).sum())
        if fin.any():
            v = a[fin]
            d["min"] = float(v.min()); d["max"] = float(v.max())
            d["mean"] = float(v.mean()); d["std"] = float(v.std())
    elif a.dtype.kind == "b":
        d["true"] = int(a.sum())
    else:
        d["min"] = int(a.min()); d["max"] = int(a.max()); d["sum"] = int(a.sum())
    return d

def sidecar(path): return f"{path}.integrity.json"

def _stats_any(path, arr=None):
    """Stats for a .npy (one block) or a .npz (one block per member)."""
    if arr is not None: return _stats(np.asarray(arr))
    if path.endswith(".npz"):
        with np.load(path) as z:
            return {k: _stats(z[k]) for k in z.files if z[k].dtype.kind in "fbiu"}
    return _stats(np.asarray(np.load(path, mmap_mode="r")))

def stamp(path, arr=None, note=""):
    """Write the sidecar for an already-saved file. arr avoids re-reading it."""
    rec = {"sha256": _sha256(path), "bytes": os.path.getsize(path),
           "stats": _stats_any(path, arr), "note": note}
    tmp = sidecar(path) + ".tmp"
    with open(tmp, "w") as f: json.dump(rec, f, indent=1)
    os.replace(tmp, sidecar(path))
    return rec

def verify(path, strict=True):
    """Return (ok, reason). strict=False skips the hash and checks stats only (fast)."""
    s = sidecar(path)
    if not os.path.exists(s): return False, "no sidecar"
    rec = json.load(open(s))
    if os.path.getsize(path) != rec["bytes"]:
        return False, f"size {os.path.getsize(path)} != recorded {rec['bytes']}"
    if strict and _sha256(path) != rec["sha256"]:
        return False, "sha256 mismatch"
    if path.endswith(".npz"):
        st = _stats_any(path)
        return (st == rec["stats"], "ok" if st == rec["stats"] else "npz member stats differ")
    st = _stats(np.load(path, mmap_mode="r"))
    for k in ("shape", "dtype", "nan", "inf"):
        if k in rec["stats"] and st.get(k) != rec["stats"][k]:
            return False, f"{k} {st.get(k)} != recorded {rec['stats'][k]}"
    for k in ("min", "max", "mean"):
        if k in rec["stats"] and k in st and not np.isclose(st[k], rec["stats"][k], rtol=1e-6, atol=1e-6):
            return False, f"{k} {st[k]} != recorded {rec['stats'][k]}"
    return True, "ok"

def load_checked(path, strict=True, mmap_mode=None):
    ok, why = verify(path, strict=strict)
    if not ok: raise IntegrityError(f"{path}: {why}")
    return np.load(path, mmap_mode=mmap_mode)

def save_checked(path, arr, note=""):
    """Atomic save + stamp. tmp + os.replace, per handoff 5.2."""
    tmp = path + ".tmp.npy"
    np.save(tmp, arr); os.replace(tmp, path)
    return stamp(path, arr, note=note)

if __name__ == "__main__":
    cmd, paths = sys.argv[1], sys.argv[2:]
    for p in paths:
        if cmd == "stamp":
            r = stamp(p); print(f"stamped {os.path.basename(p)}  {r['sha256'][:16]}  {r['stats']}")
        elif cmd == "verify":
            ok, why = verify(p); print(f"{'OK  ' if ok else 'FAIL'} {os.path.basename(p)}  {why}")
        else:
            sys.exit(f"unknown command {cmd}")
