"""Compare the bounded valley evaluator with the existing carver on two 50 m crop sizes."""

import os
import time
from pathlib import Path

import numpy as np

from world_model.evidence.ht35.landform import fine_fields
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

from world_model.evidence.lh37.carve import partition, plan_and_geography
from world_model.evidence.lh37.curve_bounds import conservative_curve_bounds
from world_model.evidence.lh37.plan import BOX


def main(args):
    root = Path(os.environ["CEAROI_ROOT"])
    declared.require_inside("lp", BOX.tolist(), root=root)
    store = Path(load_json(POLICY)["destination"])
    plan, source = plan_and_geography(store)
    declared.require_inside("lp", plan["bbox"], root=root)
    with np.load(source) as f:
        data = {name: f[name] for name in f.files}
    coords, marine = partition(data)
    local = tuple((coords - data["bbox"][:2]).T)
    groups = [np.flatnonzero(data[k][local]) for k in ("signed", "source_stamp", "lp8")]
    groups += [np.flatnonzero(~np.logical_or.reduce((data["signed"][local], data["lp8"][local], marine)))]
    fixtures = []
    ny, nx = map(int, data["subdivision"])
    for size in (7, 23):
        indices = np.unique(np.concatenate([v[np.linspace(0, len(v) - 1, size).astype(int)] for v in groups]))
        def compute():
            return fine_fields(coords, marine, data["hill_weight"], data["rough_weight"],
                               np.zeros_like(data["hill_weight"]), data["ordinary"], data["coast"],
                               data["step"], data["bbox"], ny, nx, indices)

        start = time.monotonic()
        old = compute()
        original_seconds = time.monotonic() - start
        start = time.monotonic()
        with conservative_curve_bounds():
            new = compute()
        bounded_seconds = time.monotonic() - start
        np.testing.assert_array_equal(old[0], new[0])
        np.testing.assert_array_equal(old[1], new[1])
        assert old[2] == new[2]
        for a, b in zip(old[3], new[3]):
            np.testing.assert_array_equal(a, b)
        fixtures.append(dict(native_cells=len(indices), actual_50m_samples=len(indices) * ny * nx,
                             exact_height=np.array_equal(old[0], new[0]), exact_lower_and_curve_controls=True,
                             original_seconds=original_seconds, bounded_seconds=bounded_seconds))
    code = Path(__file__).with_name("curve_bounds.py")
    write(args.out / "BOUNDS.json", dict(status="PASS", fixtures=fixtures, bounded_code=file_identity(code),
          input_geometry=plan["geography_identity"], registry=declared.record()["registry_sha256"]))


if __name__ == "__main__":
    dispatch(main)
