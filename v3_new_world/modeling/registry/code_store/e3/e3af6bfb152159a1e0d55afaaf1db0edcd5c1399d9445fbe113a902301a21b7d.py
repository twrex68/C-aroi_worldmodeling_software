"""Fixtures for OP-NOISE v1 (anti-kron contract).

n1: determinism — same keys, same field, bit-exact; different keys differ.
n2: NO kron checkerboard — the max first-difference of our upsample is far
    below the kron step on the same block field, and interior C0 jumps are
    absent (kron's plateau edges are the checkerboard the audit flagged).
n3: value_noise normalization + octave stacking behave (zero mean, unit std,
    finer octaves add high-frequency energy).
n4: smooth_upsample clamps to the block range (no cubic overshoot) and hits
    the requested output shape exactly (partial edge blocks).
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_noise_v1 as N


def n1_determinism():
    a = N.value_noise((128, 96), 24.0, "lp", "test", octaves=3)
    b = N.value_noise((128, 96), 24.0, "lp", "test", octaves=3)
    c = N.value_noise((128, 96), 24.0, "lp", "other", octaves=3)
    assert np.array_equal(a, b)
    assert not np.array_equal(a, c)
    return "bit-exact reproducible; key-sensitive"


def n2_no_checkerboard():
    rng = np.random.default_rng(2)
    blocks = rng.uniform(0, 100, (6, 7))
    B = 32
    kron = np.kron(blocks, np.ones((B, B)))
    ours = N.smooth_upsample(blocks, B)
    kron_step = max(np.abs(np.diff(kron, axis=0)).max(),
                    np.abs(np.diff(kron, axis=1)).max())
    our_step = max(np.abs(np.diff(ours, axis=0)).max(),
                   np.abs(np.diff(ours, axis=1)).max())
    assert our_step < 0.2 * kron_step, (our_step, kron_step)
    return f"max pixel step {our_step:.2f} vs kron {kron_step:.2f}"


def n3_octaves():
    f1 = N.value_noise((256, 256), 64.0, "t", octaves=1)
    f4 = N.value_noise((256, 256), 64.0, "t", octaves=4)
    for f in (f1, f4):
        assert abs(float(f.mean())) < 1e-6 and abs(float(f.std()) - 1) < 1e-5
    hf = lambda f: float(np.abs(np.diff(f, axis=0)).mean())
    assert hf(f4) > 1.5 * hf(f1), (hf(f1), hf(f4))
    return "normalized; octaves add high-frequency energy"


def n4_clamp_and_shape():
    blocks = np.array([[0.0, 0.0, 0.0], [0.0, 10.0, 0.0], [0.0, 0.0, 0.0]])
    up = N.smooth_upsample(blocks, 16, out_shape=(50, 41))
    assert up.shape == (50, 41)
    assert up.min() >= 0.0 and up.max() <= 10.0
    return "range-clamped, exact partial-edge shape"


if __name__ == "__main__":
    for t in (n1_determinism, n2_no_checkerboard, n3_octaves,
              n4_clamp_and_shape):
        print(f"PASS {t.__name__}: {t()}")
    print("ALL 4 NOISE FIXTURES GREEN")
