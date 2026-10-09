"""
check_land_amplitude.py -- does the seasonal land solve reproduce EARTH's continental range?

L7 came back with 70-90 deg land reaching a +23.4 C summer and a 61.6 C annual range, which
is why the E class nearly vanished (E needs the warmest month below 10 C). Before touching a
constant, the standing convention applies: benchmark against Earth first. If the same solve
over-predicts Earth's continental amplitude, the land heat capacity is wrong. If it reproduces
Earth, then Cearoi's larger range is a real consequence of a 1.70x longer year and the fix has
to be somewhere else.
"""
import json
import numpy as np
from scipy.linalg import lu_factor, lu_solve

cfg = json.load(open("chain_v23/ebm_zonal_v23.json"))
B = 2.09
NT = 720
lat = np.degrees(np.arcsin(np.linspace(-1, 1, 181)))
x = np.sin(np.radians(lat)); dx = x[1] - x[0]

def diff_matrix(D):
    n = len(x); L = np.zeros((n, n))
    for i in range(n):
        if 0 < i < n - 1:
            cp = D * (1 - ((x[i] + x[i+1]) / 2) ** 2) / dx ** 2
            cm = D * (1 - ((x[i] + x[i-1]) / 2) ** 2) / dx ** 2
            L[i, i] += cp + cm; L[i, i+1] -= cp; L[i, i-1] -= cm
    for i in (0, n - 1):
        j = 1 if i == 0 else n - 2
        c = D * (1 - ((x[i] + x[j]) / 2) ** 2) / dx ** 2
        L[i, i] += c; L[i, j] -= c
    return L

def insol(obl, ecc, n=NT):
    p = np.radians(lat)[:, None]
    M = np.linspace(0, 2 * np.pi, n, endpoint=False); E = M.copy()
    for _ in range(60):
        E = E - (E - ecc * np.sin(E) - M) / (1 - ecc * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + ecc) * np.sin(E / 2), np.sqrt(1 - ecc) * np.cos(E / 2))
    r = (1 - ecc ** 2) / (1 + ecc * np.cos(nu))
    dec = np.arcsin(np.sin(np.radians(obl)) * np.sin(nu))[None, :]
    H0 = np.arccos(np.clip(-np.tan(p) * np.tan(dec), -1, 1))
    return (1 / np.pi) * (1.0 / r ** 2)[None, :] * (H0 * np.sin(p) * np.sin(dec)
                                                    + np.cos(p) * np.cos(dec) * np.sin(H0))

def run(S0, alb, A, D, obl, ecc, P_sec, C, n_orbits=20):
    S_t = S0 * insol(obl, ecc); dt = P_sec / NT
    lu = lu_factor(np.eye(len(x)) + (dt / C) * (B * np.eye(len(x)) + diff_matrix(D)))
    T = np.zeros(len(x)); rec = np.zeros((len(x), NT))
    for o in range(n_orbits):
        for k in range(NT):
            T = lu_solve(lu, T + (dt / C) * (S_t[:, k] * (1 - alb) - A))
            if o == n_orbits - 1:
                rec[:, k] = T
    return rec

def band(rec, lo, hi):
    m = (np.abs(lat) >= lo) & (np.abs(lat) < hi)
    r = rec[m]
    return float((r.max(1) - r.min(1)).mean()), float(r.max(1).mean()), float(r.min(1).mean())

EARTH_YR = 365.25 * 86400.0
CE_YR = cfg["period_earth_yr"] * EARTH_YR
print("=" * 78)
print("EARTH BENCHMARK of the seasonal LAND solve (C_land as used: 2.0e7 J/m2/K)")
print("=" * 78)
print("%-10s %10s %10s %10s   %s" % ("band", "range", "T_warm", "T_cold", "Earth observed"))
OBS = {"25-40": "18-22 C range, warm ~28", "40-55": "25-30 C range, warm ~22",
       "55-70": "30-35 C range, warm ~16", "70-90": "30-35 C range, warm ~5"}
for C_LAND in (2.0e7, 6.0e7, 1.2e8):
    rec = run(1361.2, 0.30, cfg["earth_A"], cfg["earth_D"], 23.44, 0.0167, EARTH_YR, C_LAND)
    print("\n  C_land = %.1e" % C_LAND)
    for lo, hi in ((25, 40), (40, 55), (55, 70), (70, 90)):
        rg, tw, tc = band(rec, lo, hi)
        print("  %-10s %10.1f %10.1f %10.1f   %s" % ("%d-%d" % (lo, hi), rg, tw, tc, OBS["%d-%d" % (lo, hi)]))
print("\n(Earth's zonal-mean LAND values: mid-latitude interiors run 25-35 C of annual range and")
print(" a July mean near 20-22 C at 50N; Arctic land peaks near +5 to +10 C in July, held down")
print(" by melting snow and ice, which a bare slab model has no way to represent.)")
