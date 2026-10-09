"""Null-path proof for l3_seam_grade_v6.py (Builder C2).

With all three flags off (--plateau-core-guard 0, no --range-apron, no --join-destripe) v6 runs v5's exact code path:
the plateau-guard `if` is skipped (no width change), _MI_JD["on"] is False (the foot line uses crop_noise unchanged),
and apron_frac is untouched. This test proves the two building blocks numerically; the DEFINITIVE full-sheet proof is
the installed-v5-vs-v6 graded-surface sha256 compare (recorded in the report: Ela Tarem bit-exact, sha c5c94f9b...).

Run: python test_seam_v6_null.py
"""
import sys, importlib.util, numpy as np
from pathlib import Path
PROJ = Path(__file__).resolve().parents[5] if False else Path(
    __import__("os").environ.get("CEAROI_PROJECT", r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"))
sys.path.insert(0, str(PROJ / "v3_new_world/modeling/scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


v5 = load(PROJ / "v3_new_world/modeling/scripts/l3_seam_grade_v5.py", "sg5")
v6 = load(Path(__file__).resolve().parent / "l3_seam_grade_v6.py", "sg6")

# 1) ramp_place (the numerical function nearest the change) is UNCHANGED -> identical over a wide input sweep
rng = np.random.default_rng(1)
N = 200000
w0 = rng.uniform(3.0, 120.0, N); room = rng.uniform(0.0, 300.0, N)
river = np.where(rng.random(N) < 0.5, np.inf, rng.uniform(0.0, 200.0, N))
for smax in (0.8, 0.6, 0.3333):
    r5 = v5.ramp_place(w0.copy(), room.copy(), river.copy(), v5.FOOT_ROOM, smax, 3.0)
    r6 = v6.ramp_place(w0.copy(), room.copy(), river.copy(), v6.FOOT_ROOM, smax, 3.0)
    ok = all(np.array_equal(a, b, equal_nan=True) for a, b in zip(r5, r6))
    print(f"ramp_place shift_max={smax}: v5==v6 bit-exact: {ok}")
    assert ok

# 2) the plateau-guard helpers exist and behave
assert hasattr(v6, "_mi_unit_width_km") and hasattr(v6, "_mi_join_destripe_noise") and hasattr(v6, "_MI_PLATEAU_CLASSES")
U = np.zeros((200, 200), np.int32); U[20:60, 20:180] = 7
w = v6._mi_unit_width_km(U, 7, 1.0, 1.0)
print(f"_mi_unit_width_km on a 40-cell strip (1 km cells) = {w:.1f} km (expect ~40)")
assert 25.0 < w < 55.0

# 3) join-destripe noise keeps amplitude, is finite, same shape (orientation decorrelated, not amplitude)
base = rng.standard_normal((80, 90)).astype(np.float64)
zc = np.cumsum(rng.standard_normal((80, 90)), axis=1)  # a sloped crop
out = v6._mi_join_destripe_noise(base, zc, 1.0, 1.0, 6.0)
print(f"_mi_join_destripe_noise: shape {out.shape}, finite {np.isfinite(out).all()}, std ratio {out.std()/base.std():.3f}")
assert out.shape == base.shape and np.isfinite(out).all() and 0.5 < out.std() / base.std() < 2.0

print("NULL-PATH building blocks OK; full-sheet v5==v6 (flags off) proven bit-exact by sha256 (see report).")
