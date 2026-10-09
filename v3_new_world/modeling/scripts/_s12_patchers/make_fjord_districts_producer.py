"""Builds scripts/c1_fjord_districts_v1.py from worker_FDX's extraction (R122-1): identical logic, plus --out for a tracked run."""
import io, os, hashlib, sys
SRC = r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\worker_FDX\extract_fjord_districts_v1.py"
DST = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\c1_fjord_districts_v1.py"
t = io.open(SRC, encoding="utf-8").read()
reps = [
    ('r"""extract_fjord_districts_v1.py -- worker_FDX, Cearoi fjord-district extraction task.',
     'r"""c1_fjord_districts_v1.py (R122-1, 2026-10-02) -- the tracked producer of the author\'s fjord districts: worker_FDX\'s\n'
     'extract_fjord_districts_v1.py (sha256 recorded in the output json) with only --out added for c1_tracked_run_v2.\n'
     'Usage: python c1_fjord_districts_v1.py --out <rf1 generation dir>\n\nOriginal docstring follows.\n\n'
     'extract_fjord_districts_v1.py -- worker_FDX, Cearoi fjord-district extraction task.'),
    ('VERSION = "extract_fjord_districts_v1"', 'VERSION = "c1_fjord_districts_v1"'),
    ('''def main():
    only = sys.argv[1:] if len(sys.argv) > 1 else None
    slugs = [s for s in SHEETS if (only is None or s in only)]''',
     '''def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.mkdir(parents=True)
    only = None
    slugs = [s for s in SHEETS if (only is None or s in only)]'''),
    ('''    tag = "_".join(slugs) if only else "v1"
    npz_path = WORKSPACE / f"fjord_districts_{tag}.npz"''',
     '''    report["authority"] = "R121-6 (the author's circled images) + R122-1 (confirmed)"
    npz_path = out / "fjord_districts.npz"'''),
    ('json_path = WORKSPACE / f"fjord_districts_{tag}.json"', 'json_path = out / "fjord_districts.json"'),
]
for old, new in reps:
    n = t.count(old)
    assert n == 1, (n, old[:60])
    t = t.replace(old, new, 1)
if "--check" in sys.argv:
    print("CHECK_OK", hashlib.sha256(t.encode("utf-8")).hexdigest()); sys.exit(0)
assert not os.path.exists(DST), "DST exists"
io.open(DST, "w", encoding="utf-8", newline="").write(t)
print("wrote", DST, hashlib.sha256(t.encode("utf-8")).hexdigest())
