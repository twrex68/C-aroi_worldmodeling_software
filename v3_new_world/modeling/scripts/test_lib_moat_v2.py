"""H13 null regression and bounded-slice equivalence for the v2 helper.

REUSE CHECK: compare the existing lib_moat_v1 implementation directly with
its parent-pinned v2; no independent radial or octant math is introduced.
"""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

import lib_moat_v1 as old
import lib_moat_v2 as new

yy, xx = np.indices((141, 141))
rad = np.hypot((yy - 70) * 2.2, (xx - 70) * 1.1)
cls = np.full(rad.shape, 12, np.uint8)
cls[rad <= 15] = 5
elev = (500 + 900 * np.exp(-(rad / 18) ** 2)).astype(np.float32)
elev[(rad > 15) & (rad < 21) & (xx > 70)] -= 95
lab, n = ndimage.label(cls == 5, np.ones((3, 3), bool))
assert n == 1
sl = ndimage.find_objects(lab)[0]
a = old.ring_metrics_for_component(elev, cls, lab, 1, 2.2, 1.1)
b = new.ring_metrics_for_component(elev, cls, lab, 1, 2.2, 1.1)
c = new.ring_metrics_for_component(elev, cls, lab, 1, 2.2, 1.1, component_slice=sl)
assert json.dumps(a, sort_keys=True, allow_nan=True) == json.dumps(b, sort_keys=True, allow_nan=True)
assert json.dumps(b, sort_keys=True, allow_nan=True) == json.dumps(c, sort_keys=True, allow_nan=True)
assert old._moat_from_profile([0, 1, 2, 3], [100, 80, 50, 20]) == new._moat_from_profile([0, 1, 2, 3], [100, 80, 50, 20])
assert old._moat_from_profile([0, 1, 2, 3], [100, 20, 50, 80]) == new._moat_from_profile([0, 1, 2, 3], [100, 20, 50, 80])
project = Path(__file__).resolve().parents[3]
archived = project / "v3_new_world/modeling/intermediates/archive_s12_20260925/session_ce718594_20261004_06/builder_D47/site_measurements.json"
site = next(row for row in json.loads(archived.read_text(encoding="utf-8")) if row["row"] == 4)
saved = site["ring"]
profile = new._moat_from_profile(saved["radial_profile_bins_km"], saved["radial_profile_mean_m"])
assert profile == saved["moat_azimuthal_mean"]
print("H13 v1/v2 null and bounded-slice checks passed")
