"""Check real parent descent and the legacy lower-bound blind spot without shaping a real panel."""
from pathlib import Path
import argparse
import hashlib
import json
import traceback

import numpy as np
from scipy.ndimage import minimum_filter
from world_model import network_first


def sha(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main(root, out):
    evidence = root/"ChatGPT/world_model/evidence"
    pre_path = evidence/"ja21/PREFLIGHT.json"
    refusal_path = evidence/"ja21/candidate_r1/out/D09_REFUSAL.json"
    assert sha(pre_path) == "9771b15f03a9a2b3367a24be0e23dd185e86bfa5ac71a97902ece6a0b59e0543"
    assert sha(refusal_path) == "d4f07fe81cda74bea31ab45cfc500988611015650d783018c30f2231c08c9e22"
    pre = read(pre_path)
    refusal = read(refusal_path)
    chart = evidence/"rc21/chart_r2/out/CHART.npz"
    prep = evidence/"jp21"/pre["prepared_file"]
    assert sha(chart) == pre["pinned"][chart.relative_to(root).as_posix()]
    assert sha(prep) == pre["prepared_sha256"]
    assert sha(Path(network_first.__file__)) == pre["pinned"]["ChatGPT/world_model/network_first.py"]
    with np.load(chart, allow_pickle=False) as z, np.load(prep, allow_pickle=False) as controls:
        parent = z["parent_halo_m"][1:-1, 1+pre["plain_first_col"]:-1].copy()
        fixed, ports = controls["context"], controls["ports"]
    assert parent.shape == fixed.shape == ports.shape and parent.size == 2281500
    min64 = network_first.interior_minima(parent, ports)
    base32 = parent.astype(np.float32)
    min32 = network_first.interior_minima(base32, ports)
    all_fixed = minimum_filter(fixed, size=3, mode="constant", cval=True)
    assert int(min64.sum()) == 0
    example = np.argwhere(min32 & fixed & all_fixed)[:8].tolist()

    # A strictly descending raw C2 neighbor exists for every nonport. Independently
    # trace a witness forest to its first declared port using only the original parent.
    h, w = parent.shape
    pad = np.pad(parent, 1, constant_values=np.inf)
    best = parent.copy()
    ids = np.arange(parent.size, dtype=np.int32).reshape(parent.shape)
    next_id = ids.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == dy == 0:
                continue
            other = pad[1+dy:1+dy+h, 1+dx:1+dx+w]
            take = (~ports) & (other < best)
            best[take] = other[take]
            next_id[take] = ids[take] + dy*w + dx
    assert np.all(best[~ports] < parent[~ports])
    labels = next_id.ravel()
    for _ in range(parent.size.bit_length()):
        after = labels[labels]
        if np.array_equal(after, labels):
            break
        labels = after
    assert np.all(ports.ravel()[labels])

    # Force a two-edge breach whose first edit crosses its lower bound, then
    # reaches a higher fixed receiver. The original routine has no lower-bound input.
    z = np.array([10, 11, 12], dtype=np.float32)
    lower = np.array([9., 10.5, 12.], dtype=np.float32)
    frozen = np.array([False, False, True])
    edits, blocked = network_first._breach(z, np.array([1, 2, -1]), frozen, np.array([0]))
    assert edits == blocked == 1 and z[1] < lower[1] and z[2] == 12
    result = dict(input_only=True, real_heights_generated=False, full_panel=parent.size, port_cells=int(ports.sum()),
                  exact_parent_nonport_cells_reaching_a_port=int((~ports).sum()),
                  native_nonport_minima=int(min64.sum()), float32_nonport_minima=int(min32.sum()),
                  float32_nonport_minima_at_fixed=int((min32 & fixed).sum()),
                  float32_minima_at_fixed_with_all_neighbors_fixed=int((min32 & fixed & all_fixed).sum()),
                  examples_in_plain_coordinates=example, complete_forest_witness=True,
                  original_real_refusal=refusal, refusal_sha256=sha(refusal_path), preflight_sha256=sha(pre_path),
                  chart_sha256=sha(chart), prepared_sha256=sha(prep),
                  synthetic_old_breach=dict(lowering_operations=edits, blocked_routes=blocked, lower_bound_m=float(lower[1]),
                                            resulting_stage_m=float(z[1]), fixed_exact=True))
    (out/"DIAGNOSIS.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        main(args.root.resolve(), args.out)
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
