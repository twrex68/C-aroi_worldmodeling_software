"""Bounded dry-bed erosion experiment on the previous side-canyon surface."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import distance_transform_edt, minimum_filter

HERE = Path(__file__).resolve().parent
WORLD = HERE.parents[1]
sys.path.insert(0, str(WORLD.parent))
from world_model.terrain_history import _route, _incise, _carry
from world_model.terrain_side_canyon import trunk_rows


def experiment():
    with np.load(HERE / "second-mouth.npz") as f:
        initial = f["height_m"]
        cy, cx = f["center_row_col"]
    with np.load(WORLD / "evidence/c01111/candidate_r1/out/LATEST-COMPLETE-50m.npz") as f:
        def crop(key):
            return f[key][cy-100:cy+101,cx-100:cx+101][::-1].copy()
        cover = np.maximum(0., initial - crop("bedrock_m"))
        datum, displacement, strength, cap, k, rain = map(crop, (
            "datum_m", "displacement_m", "strength", "cap_contact_m",
            "forcing_erodibility", "forcing_runoff_m_per_year"))
        material = json.loads(str(f["metadata"]))
    y, x = np.indices(initial.shape)
    trunk = trunk_rows((cy,cx), 0, initial.shape[1])
    major = np.interp(y, [103,114,122,130,136,143,149,155,162,169,177,185],
                         [95,93,92,89,87,83,77,77,71,70,73,72])
    notch = (y>=122)&(y<=175)&(x>=52)&(x<=major+6)
    active = (y>trunk)&(x>52)&(x<147)&(y<188)&~notch
    taper = np.minimum(distance_transform_edt(active)/8, 1.)
    fixed = ~active
    outlets = (x==0)|(y==0)|(x==200)|(y==200)
    wet = np.zeros_like(active)
    cover[fixed] = 0.
    rock = initial-cover
    solid = 1.-material["porosity"]
    exported = 0.
    pending = np.zeros_like(rock)
    initial_solid = rock + solid*cover
    for _ in range(24):
        z = rock+cover
        flow = _route(z, outlets, 50., rain)
        incised = _incise(z, rock, cover, displacement, datum, strength, cap,
            material["layer_spacing_m"], material["cap_thickness_m"], material["cap_strength"],
            solid, fixed, wet, *flow, k*taper, 2000., 40_000.)
        cut = np.maximum(0., z-incised)
        # Release material from faces newly oversteepened by adjacent incision.
        cross = np.array([[0,1,0],[1,1,1],[0,1,0]], dtype=bool)
        foot = minimum_filter(incised, footprint=cross, mode="nearest")
        excess = np.maximum(incised-foot-50.*0.8, 0.)
        undermining = minimum_filter(z, footprint=cross, mode="nearest")-foot
        cut += taper*np.minimum(excess, np.maximum(0., undermining))*.6
        loose = np.minimum(cut, cover)
        rock -= cut-loose
        cover -= loose
        supply = pending + (cut-loose+solid*loose)*2500.
        rec, frac, _, order, _, q = _route(rock+cover, outlets, 50., rain)
        dep, pending, lost = _carry(rock+cover, fixed, outlets, wet, rec, frac,
            order, q, supply, .03, 2500., solid)
        cover += dep/(2500.*solid)
        exported += lost
    result = rock+cover
    np.testing.assert_array_equal(result[fixed], initial[fixed])
    np.testing.assert_equal(np.isfinite(result).all(), True)
    net_loss = np.sum(initial_solid-rock-solid*cover)*2500.
    np.testing.assert_allclose(net_loss, exported+pending.sum(), rtol=1e-8, atol=.001)
    for file, digest in json.loads((HERE/"BASELINE.json").read_text())["files"].items():
        assert hashlib.sha256((HERE/file).read_bytes()).hexdigest() == digest
    np.savez_compressed(HERE/"second-flow.npz", height_m=result)
    print("changed", np.count_nonzero(result!=initial), "max cut", np.max(initial-result),
          "notch", notch.sum(), "opposite", (y<=trunk).sum(), "export m3", exported)


if __name__ == "__main__":
    experiment()

