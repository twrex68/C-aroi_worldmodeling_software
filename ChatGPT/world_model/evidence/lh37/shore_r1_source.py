"""Check the actual receiving shoreline at the construction and a finer pitch."""

import os
from pathlib import Path

import numpy as np

from world_model.evidence.wa33.common import POLICY, dispatch
from world_model.obligations import declared
from world_model.safe_io import load_json

from world_model.evidence.lh37.carve import check_coastal_geometry, partition, plan_and_geography
from world_model.evidence.lh37.plan import BOX


def main(args):
    root = Path(os.environ["CEAROI_ROOT"])
    declared.require_inside("lp", BOX.tolist(), root=root)
    store = Path(load_json(POLICY)["destination"])
    plan, path = plan_and_geography(store)
    declared.require_inside("lp", plan["bbox"], root=root)
    with np.load(path) as geography:
        coords, marine = partition(geography)
        ny, nx = map(int, geography["subdivision"])
        check_coastal_geometry(root, args.out, coords, marine, geography["step"], ny, nx)


if __name__ == "__main__":
    dispatch(main)
