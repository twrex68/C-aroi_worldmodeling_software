#!/usr/bin/env python3
# REUSE CHECK: Stage D v52/v53 already expose _grow and own the checkpoint;
# use that function directly with a tiny deterministic stand-in for E5.erode.
"""Synthetic command/stop contract check; never imported by production."""
import importlib.util
import tempfile
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, BASE / f"l3_mountain_lem_{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


v52, v53 = load("v52"), load("v53")
calls = []
real_erode = v52.E5.erode


def fake_erode(z, **kwargs):
    n = kwargs["params"]["n_steps"]
    calls.append(n)
    return z + n, {"lem": {"steps_run": n}, "seconds_warm_step": 0.0}


v52.E5.erode = fake_erode
v53.E5.erode = fake_erode
z = np.zeros((4, 4), np.float32)
args = (z, {}, np.zeros_like(z, np.uint8), np.zeros_like(z, bool),
        1.0, 1.0, 1.0, 1.0, np.ones_like(z, bool))
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    old, old_rep = v52._grow(*args, root / "old.npz", "old", 6, 100000, True)
    new, new_rep = v53._grow(*args, root / "new.npz", "new", 6, 100000, True)
    assert np.array_equal(old, new) and old_rep == new_rep
    first, rep = v53._grow(*args, root / "five.npz", "five", 600, 100000, True, None, 5)
    assert rep["lem"]["steps_run"] == 5 and np.array_equal(first, z + 5)
    short, rep = v53._grow(*args, root / "threehundred.npz", "threehundred", 300, 100000, True, None, 5)
    assert rep["lem"]["steps_run"] == 5 and np.array_equal(short, first)
    v53._savez_atomic(root / "resume.npz", z=z + 3, done=3, hist=np.array([]), sig="resume")
    resumed, rep = v53._grow(*args, root / "resume.npz", "resume", 600, 100000, True, None, 5)
    assert rep["lem"]["steps_run"] == 5 and np.array_equal(resumed, first)
    assert not (root / "resume.npz").exists() and calls[-1] == 2
    try:
        v53._grow(*args, root / "bad.npz", "bad", 300, 100000, True, None, 301)
    except RuntimeError as exc:
        assert "planned step count" in str(exc)
    else:
        raise AssertionError("overlong prefix accepted")
v52.E5.erode = real_erode
v53.E5.erode = real_erode
yy, xx = np.mgrid[:8, :8]
relief = (100.0 - 2.0 * yy - 3.0 * xx + 8.0 * np.exp(-((yy-3)**2+(xx-3)**2)/4)).astype(np.float32)
geo = v52.E5.geom_from_rows(1.0, 1.0, None, 8, 8)
outlets = np.zeros((8, 8), bool)
outlets[-1, :] = True
physical_args = (relief, geo, np.zeros((8, 8), np.uint8), outlets,
                 1e-4, 0.1, np.zeros((8, 8), np.float64), 1.0, np.ones((8, 8), bool))
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    prior, p_rep = v52._grow(*physical_args, root / "physical52.npz", "physical52", 3, 100000, True)
    current, c_rep = v53._grow(*physical_args, root / "physical53.npz", "physical53", 3, 100000, True)
    assert np.array_equal(prior, current), float(np.max(np.abs(prior-current)))
    for key in ("params", "spatial", "bed_connectivity", "lem", "diff_substeps"):
        assert p_rep[key] == c_rep[key], key
    for before, after in zip(p_rep["steps"], c_rep["steps"]):
        assert {k: v for k, v in before.items() if k != "seconds"} == {k: v for k, v in after.items() if k != "seconds"}
    v53.CHUNK_STEPS = 5
    v53.CHUNK_MIN_CELLS = 1
    observed = []
    save = v53._savez_atomic
    def capture(path, **items):
        if items.get("done") == 5:
            observed.append(items["z"].copy())
        return save(path, **items)
    v53._savez_atomic = capture
    five, _ = v53._grow(*physical_args, root / "p5.npz", "p5", 600, 100000, True, None, 5)
    six, _ = v53._grow(*physical_args, root / "p6.npz", "p6", 600, 100000, True, None, 6)
    v53._savez_atomic = save
    assert len(observed) == 1 and np.array_equal(five, observed[0])
    assert not np.array_equal(five, six)
print("v53 synthetic + physical: option-off bit parity; 600/300 prefix; partial resume; overlong refusal; N5=N6 step-5 PASS")
