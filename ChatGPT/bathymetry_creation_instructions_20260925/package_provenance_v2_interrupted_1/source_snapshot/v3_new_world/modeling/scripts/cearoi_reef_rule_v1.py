"""cearoi_reef_rule_v1.py -- the REEF ELIGIBILITY RULE (R107-12; Agent K PROPOSAL, 2026-10-01): which island coasts
can carry coral reefs, and of which type. A feature record for the marine stage, not heights.

Inputs (the pass-2 lever-C climate, freeze `climate_stage_freeze_20260924_exp_p2c_f7`):
  * `l4_ocean_ebm_couple_20260922_v3_p2c/coupled_v1.npz` -- SST (annual, C) and T_winter (= SST - the seasonal
    half-amplitude A_oc(lat) of the coupling's own overflow module: the coldest-season SST), 656 x 1312;
  * `l4_air2d_20260924_v5_p2c_loop/air2d_v1.npz` -- `land` (the climate grid's land mask).
Land cells of the climate grid take the value of the nearest ocean cell (an island coast at 1 km falls inside a 30-50 km
climate cell); cell centres at lat[i], lon (j + 0.5) * 360 / 1312 (the cearoi_metric convention).

RULE A (proposed): a coast is reef-eligible where T_winter >= 18.0 C -- the coldest-month limit of reef-building corals
(Kleypas, McManus & Menez 1999, Am. Zool. 39: 146-159: reef-building corals are limited by annual minimum temperatures
of ~18 C). RULE B (alternative): the canon reef band, annual SST 23-29 C (canon_final/03, R54-2).
RIVER MOUTHS (proposed): no reef within r = R0 * sqrt(Q / 1000 m3/s) km of a mouth with Q >= 1000 m3/s (R0 = 20 km:
1,000 -> 20 km, 10,000 -> 63 km, 150,000 -> 245 km); fresh water and sediment suppress reefs off large rivers (the
Amazon / Orinoco reef gap on Earth). A proposed constant, not an Earth fit.
TYPES (Darwin's subsidence sequence): fringing on young islands; barrier with a lagoon on older subsiding ones;
atolls only where an island has subsided away (none proposed on drawn land).
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(os.environ.get("CEAROI_PROJECT", str(Path(__file__).resolve().parents[3])))
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SST_PATH = RF / "l4_ocean_ebm_couple_20260922_v3_p2c/coupled_v1.npz"
LAND_PATH = RF / "l4_air2d_20260924_v5_p2c_loop/air2d_v1.npz"
T_MIN_C = 18.0
BAND_C = (23.0, 29.0)
Q_MIN_M3S = 1000.0
R0_KM = 20.0
R_KM = 10512.07

# Darwin stages by the island's age reading (R107-5 for the Farhold world islands)
STAGE = {
    "fringing": "fringing reef: attached to the shore, reef flat 0-2 m, 0.2-3 km wide; gaps (passes) at stream mouths",
    "fringing+barrier": "fringing reef with barrier segments across the larger bays (a lagoon 1-5 km wide)",
    "barrier": "barrier reef with a lagoon (2-10 km wide) along the eligible coast; fringing inside the embayments",
    "almost-atoll": "a barrier ring around a small residual island (Bora Bora / Maupiti stage)",
}


class SSTField:
    def __init__(self):
        z = np.load(SST_PATH)
        land = np.load(LAND_PATH)["land"].astype(bool)
        lat = z["lat"].astype(np.float64)
        sst, twin = z["SST"].astype(np.float64), z["T_winter"].astype(np.float64)
        ocean = ~land
        _, (iy, ix) = ndimage.distance_transform_edt(~ocean, return_indices=True)
        self.sst = sst[iy, ix]
        self.twin = twin[iy, ix]
        self.lat = lat
        self.H, self.W = sst.shape
        self.ocean = ocean
        self.paths = dict(sst=str(SST_PATH), land=str(LAND_PATH))

    def sample(self, lat, lon):
        lat = np.asarray(lat, np.float64); lon = np.asarray(lon, np.float64)
        order = np.argsort(self.lat)
        fr = np.interp(lat, self.lat[order], order.astype(np.float64))
        fc = (lon % 360.0) / (360.0 / self.W) - 0.5
        out = []
        for f in (self.twin, self.sst):
            fw = np.concatenate([f[:, -1:], f, f[:, :1]], axis=1)          # longitude wrap
            out.append(ndimage.map_coordinates(fw, [fr, fc + 1.0], order=1, mode="nearest"))
        return out[0], out[1]

    def eligible(self, lat, lon, rule="A"):
        tw, ta = self.sample(lat, lon)
        ok = (tw >= T_MIN_C) if rule == "A" else ((ta >= BAND_C[0]) & (ta <= BAND_C[1]))
        return ok, tw, ta


def gc_km(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dl = np.radians(np.asarray(lon2) - np.asarray(lon1))
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * R_KM * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def mouth_radius_km(q):
    return np.where(np.asarray(q) >= Q_MIN_M3S, R0_KM * np.sqrt(np.asarray(q) / 1000.0), 0.0)


def mouth_excluded(lat, lon, mouths):
    """mouths: iterable of (lat, lon, Q m3/s). True where a coast point lies inside a mouth's exclusion radius."""
    lat = np.asarray(lat, np.float64); lon = np.asarray(lon, np.float64)
    ex = np.zeros(lat.shape, bool)
    for (mla, mlo, q) in mouths:
        r = float(mouth_radius_km(q))
        if r <= 0:
            continue
        near = (np.abs(lat - mla) * 183.47 <= r + 5)
        if near.any():
            ex[near] |= gc_km(lat[near], lon[near], mla, mlo) <= r
    return ex
