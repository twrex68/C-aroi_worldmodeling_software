"""Synthetic fixtures for cearoi_shore_feather_v4 (Stage G). Run: python test_cearoi_shore_feather_v4.py

F1 zero amplitude -> bit-identical (the null regression of the new code path).
F2 a sea + a continent with an isthmus + a lake with three drawn islands (one tiny) + a second lake 4 px from
   the sea + a held "channel" strip: at 1x and 2x amplitude --
   * every body and land component keeps its area to the pixel quantum (<= 0.5% or <= 2 px);
   * the island count per lake is unchanged (none invented, none removed); topology gate green;
   * the held strip and every pixel inside the caller's hold are bit-identical;
   * the lake 4 px from the sea never touches it (8-adjacency) and its gap never narrows;
   * the shoreline is actually deformed (changed px > 0) and the lake's compactness falls.
F3 determinism: the same seed gives the same result twice.
"""
import numpy as np
from scipy import ndimage

import cearoi_seeds_v1 as SS
import cearoi_shore_feather_v4 as SF

STEP = (2.0, 2.0)


def fixture():
    H, W = 420, 520
    Y, X = np.mgrid[0:H, 0:W]
    body = np.zeros((H, W), np.int32)
    body[:, :60] = 1                                                   # sea (west)
    body[(X < 140) & (np.abs(Y - 210) > 3) & (X >= 60) & (Y < 330)] = 1   # a bay (north of y 330) leaving a 7-px isthmus at y=210
    body[(X >= 60) & (X < 140) & (np.abs(Y - 210) <= 3)] = 0
    lake = ((Y - 200) / 110.0) ** 2 + ((X - 330) / 150.0) ** 2 < 1.0  # a lobe lake
    lake &= ~(((Y - 170) ** 2 + (X - 300) ** 2) < 30 ** 2)             # island A (large)
    lake &= ~(((Y - 240) ** 2 + (X - 380) ** 2) < 14 ** 2)             # island B (medium)
    lake &= ~(((Y - 210) ** 2 + (X - 250) ** 2) < 2 ** 2)              # island C (tiny)
    body[lake] = 2
    lake2 = ((Y - 380) ** 2 + (X - 90) ** 2) < 26 ** 2                 # a small lake near the south-west sea
    body[:, :60][(Y[:, :60] > 330)] = 1
    body[lake2 & (X >= 64)] = 3                                        # 4 px of land between it and the sea
    hold = np.zeros((H, W), bool)
    hold[195:205, 180:215] = True                                      # a held "channel mouth" on the lake shore
    return body, hold


def noise_for(shape, seed_key):
    n, _ = SF.octave_noise(shape, STEP, 40.0, lambda lam: SS.rng(20260918, "test_shore", seed_key, int(round(lam * 1000))))
    return n


def areas(body):
    return {int(b): int((body == b).sum()) for b in np.unique(body)}


def land_comp_areas(body):
    lb, n = ndimage.label(body == 0, SF.S8)
    return sorted(np.bincount(lb.ravel())[1:].tolist(), reverse=True)


def run():
    body, hold = fixture()
    n = noise_for(body.shape, "f")
    # F1
    b0, r0 = SF.feather(body, hold, n, STEP, 0.0, 0.0, log=lambda *_: None)
    assert np.array_equal(b0, body), "F1 zero amplitude not identical"
    print("F1 zero amplitude: bit-identical  OK")
    a_in, l_in = areas(body), land_comp_areas(body)
    isl_in = SF.enclosed_islands(body == 2)
    for mult in (1.0, 2.0):
        a_rms = 2.015 * mult
        nb, rep = SF.feather(body, hold, n, STEP, a_rms, 2 * a_rms, log=lambda *_: None)
        a_out, l_out = areas(nb), land_comp_areas(nb)
        for k in a_in:
            d = a_out[k] - a_in[k]
            assert abs(d) <= max(0.005 * a_in[k], 2), (mult, "body", k, a_in[k], a_out[k])
        assert len(l_in) == len(l_out), (mult, "land comps", l_in, l_out)
        for p, q in zip(l_in, l_out):
            assert abs(p - q) <= max(0.005 * p, 2), (mult, "land comp area", p, q)
        isl_out = SF.enclosed_islands(nb == 2)
        assert len(isl_out) == len(isl_in), (mult, isl_in, isl_out)
        assert rep["topology_ok"], rep
        assert np.array_equal(nb[hold], body[hold]), "held pixels changed"
        sea_d = ndimage.binary_dilation(nb == 1, SF.S8)
        assert not (sea_d & (nb == 3)).any(), "lake 3 touches the sea"
        g_in = ndimage.distance_transform_edt(body != 1)[body == 3].min()
        g_out = ndimage.distance_transform_edt(nb != 1)[nb == 3].min()
        assert g_out >= g_in, (g_in, g_out)
        ch = int((nb != body).sum())
        c_in, c_out = SF.compactness(body == 2), SF.compactness(nb == 2)
        assert ch > 0 and c_out < c_in, (ch, c_in, c_out)
        print(f"F2 x{mult}: changed {ch} px, rounds {rep['rounds']}, islands {isl_in} -> {isl_out}, "
              f"lake compactness {c_in:.3f} -> {c_out:.3f}, lake-3 gap {g_in:.1f} -> {g_out:.1f} px, "
              f"areas {a_in} -> {a_out}  OK")
    # F3
    n2 = noise_for(body.shape, "f")
    x1, _ = SF.feather(body, hold, n, STEP, 2.015, 4.03, log=lambda *_: None)
    x2, _ = SF.feather(body, hold, n2, STEP, 2.015, 4.03, log=lambda *_: None)
    assert np.array_equal(x1, x2)
    print("F3 determinism: identical  OK")
    print("ALL FIXTURES GREEN")


if __name__ == "__main__":
    run()
