"""Read the saved guide after the first worker stopped before writing its report."""
import argparse
import json
from pathlib import Path
import traceback

import numpy as np

import guide
from d09 import EVIDENCE, array_sha, read, sha


SAVED_SHA256 = "8a11cf2eb5c733b2eaa926fc30e4268200503be884a44a6103b1812c879727cb"
GUIDE_SHA256 = "9b685c8b73ba330d794b7fd0b8451e092cfa183913a3083ba19d25857952ea7b"


def native_json(value):
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    raise TypeError(f"Unsupported report value {type(value).__name__}")


def recover(root, out):
    evidence = root/EVIDENCE/"fc21"
    previous_owner = evidence/"fixtures_r2_owner.result.json"
    prior = evidence/"fixtures_r2/out/guided_all_seam.npz"
    assert read(previous_owner)["state"] == "WORKER_FAILURE"
    assert sha(Path(guide.__file__)) == GUIDE_SHA256 and sha(prior) == SAVED_SHA256
    saved = guide.pack(prior)
    assert saved["bounds"].dtype == np.int64 and saved["bounds"].tolist() == guide.BOUNDS
    analytical = guide.producer.carve_front_on_parent
    save = guide.np.savez_compressed
    load = guide.pack
    summarize = guide.write
    fixture = guide.Readback.fixture
    num_calls = 0
    intercepted_path = out/"guided_all_seam.npz"

    def use_saved_after_analytical_bound(*args, **kwargs):
        nonlocal num_calls
        num_calls += 1
        if num_calls == 1:
            return analytical(*args, **kwargs)
        assert num_calls == 2
        # The original orchestration has now rederived the same guide and
        # reference forest, and would ordinarily make the final producer call.
        parent = args[0]
        keep = args[3]
        assert parent.shape == saved["height"].shape
        assert np.array_equal(saved["height"][keep].view(np.uint64), parent[keep].view(np.uint64))
        assert np.all(saved["height"] >= parent)
        return saved["height"]

    def skip_duplicate(path, *, height, bounds):
        assert path == intercepted_path and height is saved["height"]
        np.testing.assert_array_equal(bounds, saved["bounds"])

    def read_existing(path):
        return load(prior if path == intercepted_path else path)

    def verify_existing(self, path, *args, **kwargs):
        assert path == intercepted_path
        return fixture(self, prior, *args, **kwargs)

    def report(path, value):
        assert num_calls == 2 and path == out/"GUIDE.json"
        value["fixture_artifact"] = prior.relative_to(root).as_posix()
        value["inputs"][previous_owner.relative_to(root).as_posix()] = sha(previous_owner)
        value["inputs"][prior.relative_to(root).as_posix()] = SAVED_SHA256
        value["inputs"][Path(guide.__file__).relative_to(root).as_posix()] = GUIDE_SHA256
        value["recovery"] = (
            "The first worker saved the final fixture and stopped before writing its report. "
            "This worker rederived the analytical ceiling and guide, reopened the exact saved fixture, "
            "and ran the independent raw D8 readback without rebuilding final heights."
        )
        path.write_text(json.dumps(value, indent=2, allow_nan=False, default=native_json)+"\n", encoding="utf8")

    guide.producer.carve_front_on_parent = use_saved_after_analytical_bound
    guide.np.savez_compressed = skip_duplicate
    guide.pack = read_existing
    guide.write = report
    guide.Readback.fixture = verify_existing
    try:
        guide.generate(root, out)
    finally:
        guide.producer.carve_front_on_parent = analytical
        guide.np.savez_compressed = save
        guide.pack = load
        guide.write = summarize
        guide.Readback.fixture = fixture


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for field in ("root", "work", "out"):
        parser.add_argument("--"+field, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        recover(args.root.resolve(), args.out)
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
