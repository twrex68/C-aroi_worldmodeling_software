"""Step 6 of the brief: determinism. Run the rebuild (run_build2.main) twice in this same process (clean,
re-importable state is not needed since the function is purely file-in/file-out and overwrites its own
outputs), hashing every output file after each run, and report whether all hashes are identical."""
import hashlib
import json
import runpy
from pathlib import Path

WORKDIR = Path(__file__).resolve().parent

OUTPUT_GLOBS = [
    "*_continent_ids.npy", "*_continent_ids.json", "continent_summary2.json", "run_report2.json",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def normalized_report_hash(path: Path) -> str:
    """run_report2.json legitimately varies run-to-run in wall-clock timing and peak working-set size; strip
    those two keys before hashing so the DATA content (sheets/sources) is what's actually being compared."""
    d = json.loads(path.read_text(encoding="utf-8"))
    d.pop("timing", None)
    d.pop("peak_mem_mb", None)
    return sha256_bytes(json.dumps(d, sort_keys=True, ensure_ascii=False).encode("utf-8"))


def snapshot():
    out = {}
    for pattern in OUTPUT_GLOBS:
        for p in sorted(WORKDIR.glob(pattern)):
            if p.name == "run_report2.json":
                out[p.name + " (content only, timing/peak_mem_mb excluded)"] = normalized_report_hash(p)
            else:
                out[p.name] = sha256_file(p)
    return out


def run_build_once():
    # run_build2.py's __main__ guard means we must invoke main() directly; run_name="__main__" would also
    # work but re-executing as __main__ twice in the same interpreter is fine since it's import-free of state
    mod = runpy.run_path(str(WORKDIR / "run_build2.py"), run_name="not_main")
    mod["main"]()


def main():
    run_build_once()
    snap1 = snapshot()
    run_build_once()
    snap2 = snapshot()
    same_keys = set(snap1) == set(snap2)
    diffs = {k: (snap1.get(k), snap2.get(k)) for k in set(snap1) | set(snap2) if snap1.get(k) != snap2.get(k)}
    report = dict(
        n_files_hashed=len(snap1), same_file_set=same_keys,
        all_identical=(same_keys and not diffs),
        differing_files=diffs,
        run1_hashes=snap1, run2_hashes=snap2,
    )
    with open(WORKDIR / "determinism_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("same file set:", same_keys)
    print("all identical:", report["all_identical"])
    if diffs:
        print("DIFFERENCES:", json.dumps(diffs, indent=2))


if __name__ == "__main__":
    main()
