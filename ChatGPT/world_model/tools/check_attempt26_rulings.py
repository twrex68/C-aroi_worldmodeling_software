"""Check the retained D-62 join against today's registry from inside a declared worker.

Run with python -m world_model.tools.check_attempt26_rulings --root CHECKOUT --out NEW.json
A completed diagnostic may contain ruling failures. Missing custody evidence exits 2.
"""
import argparse
from pathlib import Path

import numpy as np

from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry, read_json
from world_model.ruling_tests import FrontContact, TileEvidence, verify_tile
from world_model.safe_io import file_identity, write_new_json


PACKAGE = Path(__file__).resolve().parents[1]
ARCHIVE = PACKAGE / "evidence"
REPO = PACKAGE.parents[1]
PILOT_BBOX = [4048, 3734, 4113, 3764]
FRONT_SOURCE = "ChatGPT/world_model/evidence/ja21/candidate_r1/out/FRONT.npy"
CHART = "ChatGPT/world_model/evidence/rc21/chart_r2/out/CHART.npz"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_identity(path, expected):
    actual = file_identity(path)["sha256"]
    require(actual == expected, f"File identity mismatch for {path.name}")
    return actual


def read(root):
    root = Path(root)
    declared.require_inside("lp", PILOT_BBOX, root=root)
    history = ARCHIVE / "jn21"
    new_component = history / "candidate_r1/out"
    data = root / "ChatGPT/world_model/evidence/jn21/candidate_r1/out"
    pre = read_json(history / "PREFLIGHT.json")
    chart_doc = ARCHIVE / "rc21/chart_r2/out/CHART.json"
    saved = read_json(new_component / "GENERATION.json")
    receipt = read_json(new_component / "FRONT.json")
    old_receipt = ARCHIVE / "ja21/candidate_r1/out/FRONT.json"
    verify = read_json(history / "verify_r1/out/VERIFY.json")
    close = read_json(history / "checkpoint/CHECKPOINT.json")
    pinned = pre["pinned"]
    verify_identity(history / "PREFLIGHT.json", saved["preflight_sha256"])
    verify_identity(chart_doc, pinned["ChatGPT/world_model/evidence/rc21/chart_r2/out/CHART.json"])
    chart_info = read_json(chart_doc)
    y0, y1, x0, x1 = chart_info["native_window"]
    require([y0, x0, y1, x1] == PILOT_BBOX, "Unexpected archived native window")
    # These two sources establish the operator and how it consumed the saved toe.
    for code in ("ChatGPT/world_model/evidence/ja21/candidate.py", "ChatGPT/world_model/collision_front_v2.py",
                 "ChatGPT/world_model/evidence/jn21/candidate.py"):
        verify_identity(REPO / code, pinned[code])
    require(saved["attempt"] == verify["attempt"] == 26 and saved["d02"] == receipt,
            "Component receipt does not identify the saved generation")
    require(receipt["reused_attempt"] == 25 and receipt["recarved"] is False and receipt["enabled"] is True
            and receipt["district"] == "LP-E008" and saved["d09"]["district"] == "LP-E024",
            "Missing the archived operator, source attempt or district identity")
    require(receipt["source_file"] == FRONT_SOURCE, "Unexpected front source")
    old_hash = verify_identity(old_receipt, receipt["source_receipt_sha256"])
    require(old_hash == pinned[FRONT_SOURCE.replace(".npy", ".json")], "Prior front receipt is unbound")
    prior = read_json(old_receipt)
    require(all(receipt[k] == v for k, v in prior.items()), "Reused front metadata differs from source")
    front_hash = verify_identity(root / FRONT_SOURCE, pinned[FRONT_SOURCE])
    require(front_hash == saved["front_sha256"] == receipt["sha256"], "Front identity chain is inconsistent")
    verify_identity(data / "FRONT.npy", front_hash)
    terrain_hash = verify_identity(data / "TERRAIN.npy", close["terrain_sha256"])
    require(terrain_hash == saved["terrain_sha256"] == verify["terrain"]["file_sha256"],
            "Joined terrain identity chain is inconsistent")
    chart_hash = verify_identity(root / CHART, pinned[CHART])
    require(chart_hash == chart_info["chart_sha256"], "Chart identity chain is inconsistent")
    terrain = np.load(data / "TERRAIN.npy", mmap_mode="r", allow_pickle=False)
    front = np.load(data / "FRONT.npy", mmap_mode="r", allow_pickle=False)
    with np.load(root / CHART, allow_pickle=False) as chart:
        owner = chart["owner"]
        parent = chart["parent_halo_m"][1:-1, 1:-1]
    split = pre["plain_first_col"]
    frame = pre["full_frame"]
    sy, sx = chart_info["subdivisions"]
    require(terrain.shape == owner.shape == parent.shape == ((y1 - y0) * sy, (x1 - x0) * sx)
            == (frame["H"], frame["W"]) and terrain.dtype == np.float64 and np.isfinite(terrain).all(),
            "Terrain, ownership, parent or frame mismatch")
    require(0 < split < terrain.shape[1] and np.all(owner[:, :split] == 8) and np.all(owner[:, split:] == 24),
            "The saved owner mask does not support the two component footprints")
    require(front.shape == terrain[:, :split].shape and front.dtype == terrain.dtype
            and np.array_equal(front.view(np.uint64), terrain[:, :split].view(np.uint64)),
            "The front component is not bit-exact to the joined terrain")
    changed = int(np.count_nonzero(front != parent[:, :split]))
    toe = receipt["toe_col"]
    require(changed > 0 and changed == receipt["changed"] == verify["d02"]["fixed"]["edited_cells"]
            and verify["d02"]["local_producer_report_consistent"] is True
            and verify["d02"]["reuse"]["passed"] is True and toe == split - 1 == verify["d02"]["toe_chart_col"],
            "Front edits, saved toe or independent readback disagree")
    evidence = TileEvidence(terrain, frame, contacts={"LP-R05": FrontContact(owner, 8, 24, toe, changed)})
    result = verify_tile(Registry(str(root)), "lp", PILOT_BBOX, evidence)
    result.update(archive="jn21", attempt=26, terrain_sha256=terrain_hash, front_sha256=front_hash,
                  chart_sha256=chart_hash,
                  registry_sha256=file_identity(PACKAGE / "obligations/REGISTRY.json")["sha256"])
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args(argv)
    try:
        report = read(args.root)
    except (OSError, KeyError, ValueError, RuntimeError) as exc:
        write_new_json(args.out, dict(schema="terrain-ruling-checks-v1", attempt=26, status="untested",
                                      passed=False, reason=str(exc)))
        return 2
    write_new_json(args.out, report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
