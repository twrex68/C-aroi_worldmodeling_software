"""Small H7 v2 morphology fixture: shallow artificial pit stays unaccepted.

REUSE CHECK: v2 imports v1 and v50; this fixture checks the added measurement
at anisotropic spacing without substituting a second depression algorithm.
"""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy import ndimage

import c1_s13_lone_h7_v2 as gate
import l3_mountain_lem_v50 as lem

with TemporaryDirectory() as td:
    root = Path(td)
    part, stage = root / "partition_toy", root / "stage_toy"
    part.mkdir(); stage.mkdir()
    yy, xx = np.indices((61, 61))
    radius = np.hypot((yy - 30) * 2.2, (xx - 30) * 1.1)
    cls = np.full((61, 61), 12, np.uint8)
    cls[radius <= 16] = 5
    z = (1000 + 400 * np.exp(-(radius / 13) ** 2)).astype(np.float32)
    z[30, 30] = np.min(np.delete(z[29:32, 29:32].ravel(), 4)) - 1.0  # closed, <5 m artificial pit
    dom = np.ones_like(cls, bool)
    cp, hp, dp, rp = part / "toy_partition.npy", root / "final.npy", stage / "toy_lem_domain.npy", stage / "report.json"
    np.save(cp, cls); np.save(hp, z); np.save(dp, dom)
    lab, n = ndimage.label(cls == 5, lem.S8_)
    assert n == 1
    row = lem.lone_checks(z, z, cls, lab, 1, ndimage.find_objects(lab)[0], 2, 2.2, 1.1, dom=dom)
    assert row["shape_ok_dom"]
    rp.write_text(json.dumps({"slug": "toy", "window": [0, 0, 61, 61],
                              "partition": part.name, "field": "unused", "step_km": 1.65,
                              "lone_prominence_v19": {"all_rows": [row]}}), encoding="utf-8")
    report = gate.assess("toy", rp, cp, "cls", dp, hp, selected=[1], cell_km=[2.2, 1.1])
    one = report["lones"][0]
    assert report["shape_status"] == "screen_clear"
    assert report["h7_acceptance_status"] == "not_assessed"
    assert one["morphology_status"] == "measured_not_classified"
    assert one["closed_depressions"]["footprint"]["max_depth_m"] > 0
    assert one["physical_geometry"]["local_cell_area_km2"] == 2.42
print("H7 v2 synthetic shallow-pit measurement and acceptance hold passed")
