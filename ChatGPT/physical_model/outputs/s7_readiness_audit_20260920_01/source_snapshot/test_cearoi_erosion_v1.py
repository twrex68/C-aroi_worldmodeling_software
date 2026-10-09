"""Fixture suite for cearoi_erosion_v1 — the audit's synthetic basins made permanent.

Anchored to `ChatGPT/physical_model/outputs/s5_audit_20260919_01/erosion_synthetic.json`:
the same 7x7 basin that exposed D1 (9 unrouted cells), a protected-mask deposition case
(D2: 15 cells changed, max 2.886 m in the defective code), and the exact droplet numbers
(v=1, dh=-10, g=9 -> 0.0 in the defective code). Run:
    python test_cearoi_erosion_v1.py
"""
import json
from pathlib import Path

import numpy as np

import cearoi_erosion_v1 as E

PROJECT = Path(__file__).resolve().parents[3]
AUDIT = PROJECT / "ChatGPT/physical_model/outputs/s5_audit_20260919_01"


def audit_basin():
    """The audit's 7x7 case: rim 10 m, central 3x3 at 1 m, ocean 0."""
    h = np.zeros((7, 7))
    h[1:6, 1:6] = 10.0
    h[2:5, 2:5] = 1.0
    land = h > 0
    return h, land


def t01_flats_route_after_fill():
    ref = json.loads((AUDIT / "erosion_synthetic.json").read_text(encoding="utf-8"))
    h, land = audit_basin()
    hf = E.fill_depressions(h, land)
    rec = E.d8_receivers(hf, land)
    n_un = E.unrouted_interior(rec, land)
    # the defective pipeline left 9; the repair leaves 0
    assert ref["unrouted_land_cells_after_fill"] == 9
    assert n_un == 0, n_un
    # the filled flat is strictly monotone: every interior cell strictly above its receiver
    flat = rec.ravel()
    for i in np.nonzero((flat >= 0))[0]:
        assert hf.ravel()[i] > hf.ravel()[flat[i]], (i, flat[i])


def t02_fill_preserves_and_raises_only():
    h, land = audit_basin()
    hf = E.fill_depressions(h, land)
    assert np.all(hf >= h - 1e-12)                    # fill never lowers
    assert np.all(hf[~land] == h[~land])              # ocean untouched
    assert abs(hf[3, 3] - 10.0) < 0.01                # basin raised to ~spill height


def t03_deposit_respects_protection():
    rng = np.random.default_rng(20260919)
    h = rng.uniform(0, 100, (20, 20))
    protected = np.zeros((20, 20), bool)
    protected[5:12, 5:12] = True
    amounts = rng.uniform(0, 3.0, (20, 20))
    h2, blocked = E.deposit(h, amounts, protected)
    assert np.array_equal(h2[protected], h[protected])          # ZERO protected change
    assert abs(blocked - amounts[protected].sum()) < 1e-9       # budget kept explicitly
    outside = ~protected
    assert np.allclose(h2[outside], (h + amounts)[outside])


def t04_droplet_speed_sign():
    ref = json.loads((AUDIT / "erosion_synthetic.json").read_text(encoding="utf-8"))
    ex = ref["droplet_speed_example"]
    assert ex["speed_after_code"] == 0.0              # the defect, recorded
    v = E.droplet_speed(ex["speed_before"], ex["dh_m"], ex["grav_in_code"])
    assert v > ex["speed_before"], v                  # downhill ACCELERATES
    assert abs(v - np.sqrt(1 + 2 * 9 * 10)) < 1e-9    # energy-consistent value (13.45)
    assert E.droplet_speed(5.0, +2.0, 9.0) < 5.0      # uphill decelerates
    assert E.droplet_speed(1.0, +100.0, 9.0) == 0.0   # stalls at zero, never NaN


def t05_accumulation_mass_balance():
    h, land = audit_basin()
    hf = E.fill_depressions(h, land)
    rec = E.d8_receivers(hf, land)
    acc = E.accumulate(rec, land)
    # on the repaired surface EVERY land cell routes; exits are the cells draining
    # directly into ocean, and their accumulations partition the land exactly once
    landf = land.ravel()
    exits = land & (rec >= 0) & ~landf[np.clip(rec, 0, rec.size - 1)]
    assert int((rec < 0)[land].sum()) == 0            # no unrouted land at all
    assert int(acc[exits].sum()) == int(land.sum()), (acc[exits].sum(), land.sum())


def t06_determinism():
    h, land = audit_basin()
    a = E.fill_depressions(h, land)
    b = E.fill_depressions(h.copy(), land.copy())
    assert np.array_equal(a, b)


if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items()
                            if k.startswith("t0") and callable(v)}.items()):
        fn()
        print(f"{name} ok")
    print("EROSION_FIXTURES_OK  (numba present:", E.HAVE_NUMBA, ")")
