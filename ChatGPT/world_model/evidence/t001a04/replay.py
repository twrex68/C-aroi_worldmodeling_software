"""LP-T001A: replay one archived comparison through its original evidence code."""
import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import sys
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
from world_model.obligations import declared


ROUND = Path(__file__).resolve().parent
CASES = {"small": (1710, 2110, 540, 780), "large": (1500, 2150, 380, 780)}
EVIDENCE = Path("ChatGPT/world_model/evidence")


def check_window(root, size):
    y0, y1, x0, x1 = CASES[size]
    # rc21/C2: 45 x 39 subcells per native cell. The seam is chart column 390.
    def native(y0, x0, y1, x1):
        return [4048 + y0 // 45, 3734 + x0 // 39,
                4048 + (y1 + 44) // 45, 3734 + (x1 + 38) // 39]

    declared.require_inside("lp", native(y0, 312, y1, 390), root=root)
    declared.require_inside("lp", native(y0-1, 390+x0-1, y1+1, 390+x1+1), root=root)


class WestChart:
    """Read the original chart coordinates requested by bounded(), strip by strip."""

    def __init__(self, archive, key, halo, rows):
        self.archive, self.key, self.halo, self.rows = archive, key, halo, rows

    def __getitem__(self, index):
        rows, cols = index
        if (rows.start, rows.stop, cols.start, cols.stop) != (*self.rows, 312, 390):
            raise ValueError("Historical comparison requested a different west strip")
        with self.archive.open(self.key + ".npy") as stream:
            if np.lib.format.read_magic(stream) != (1, 0):
                raise ValueError("Unexpected chart member format")
            shape, fortran, dtype = np.lib.format.read_array_header_1_0(stream)
            if fortran or len(shape) != 2:
                raise ValueError("Expected a two-dimensional row-major chart")
            start = stream.tell()
            strip = np.empty((rows.stop-rows.start, cols.stop-cols.start), dtype=dtype)
            for i, row in enumerate(range(rows.start, rows.stop)):
                pos = (row + self.halo) * shape[1] + cols.start + self.halo
                stream.seek(start + pos * dtype.itemsize)
                strip[i] = np.frombuffer(stream.read(strip.shape[1]*dtype.itemsize), dtype=dtype)
        return strip


def compare_bits(field, actual, expected):
    if actual.dtype != expected.dtype or actual.shape != expected.shape:
        raise ValueError(f"{field} dtype/shape: {actual.dtype} {actual.shape} vs {expected.dtype} {expected.shape}")
    if actual.tobytes() != expected.tobytes():
        raw = np.dtype(f"V{actual.dtype.itemsize}")
        index = tuple(map(int, np.argwhere(actual.view(raw) != expected.view(raw))[0]))
        raise ValueError(f"{field} at local cell {index}: got {actual[index]!r}, expected {expected[index]!r}")
    return True


def replay(root, work, size):
    check_window(root, size)
    import hashlib
    sys.path.insert(0, str(ROUND.parent / "jn21"))
    import preflight as historical
    from world_model.manufactured_join import inputs

    evidence = root / EVIDENCE
    prior = historical.read(evidence / "jn21/PREFLIGHT.json")
    name = "east_" + size
    expected = prior["bounded_native_dispatch"][name]
    pr = evidence / "pr21"
    manifest = pr / "baseline_r1/out/FIXTURES.json"
    chart = evidence / "rc21/chart_r2/out/CHART.npz"
    binding = evidence / "rc21/bind_r1/out/C2.json"
    front = evidence / "ja21/candidate_r1/out/FRONT.npy"
    for path in (chart, binding, front, manifest, pr / "repair_r2/out/REPAIR.json",
                 pr / "verify_r2/out/VERIFY.json", pr / "verify.py",
                 evidence / "rc21/verify_r3/out/OUTSIDE.npz"):
        if historical.sha(path) != prior["pinned"][path.relative_to(root).as_posix()]:
            raise ValueError(f"Changed historical input {path.name}")
    record = historical.read(manifest)
    case, = [c for c in record["cases"] if c["name"] == name]
    y0, y1, x0, x1 = CASES[size]
    geo = historical.read(binding)
    if (case["bounds"] != [y0, y1, x0, x1] or geo["window"] != [4048, 4113, 3734, 3764]
            or geo["subdivisions"] != [45, 39] or prior["plain_first_col"] != 390):
        raise ValueError("Declared window differs from archived binding")
    original_read = historical.read
    def one_case(path):
        return dict(record, cases=[case]) if path == manifest else original_read(path)

    original_run = historical.run_plain
    def checked_run(*args, **kwargs):
        height, stages, report, graft = original_run(*args, **kwargs)
        receipt = original_read(pr / f"repair_r2/out/REPAIR_{name}.json")
        repair = pr / "repair_r2/out"
        compare_bits("PLAIN height", height, np.load(repair / receipt["height_file"], allow_pickle=False))
        with np.load(repair / receipt["limits_file"], allow_pickle=False) as limits:
            for key in ("lower", "upper"):
                compare_bits(key + "_m", stages[key + "_m"], limits[key])
        return height, stages, report, graft

    with ExitStack() as stack:
        archive = stack.enter_context(ZipFile(chart))
        fields = dict(split=390, binding=geo, cfg=inputs(root)["plain"],
                      base=WestChart(archive, "parent_halo_m", 1, (y0, y1)),
                      fixed=WestChart(archive, "fixed", 0, (y0, y1)))
        stack.enter_context(patch.multiple(historical, PR=pr, D=evidence / "jn21",
                                          read=one_case, run_plain=checked_run,
                                          same=lambda a, b: compare_bits("assembled or saved panel", a, b)))
        result = historical.bounded(root, work, prior, fields,
                                    np.load(front, mmap_mode="r", allow_pickle=False), {})[name]
    if result != expected:
        key = next(k for k in result.keys() | expected.keys() if result.get(k) != expected.get(k))
        raise ValueError(f"{key}: {result.get(key)!r} vs {expected.get(key)!r}")
    for order in ("forward", "reverse", "restart"):
        with (work / f"{name}_{order}/PLAIN.npy").open("rb") as saved:
            digest = hashlib.file_digest(saved, "sha256").hexdigest()
        if digest != result["reproduced_npy_sha256"]:
            with (work / f"{name}_{order}/PLAIN.npy").open("rb") as saved:
                compare_bits(f"{order} saved PLAIN", np.load(saved, allow_pickle=False),
                             np.load(pr / f"repair_r2/out/REPAIR_{name}_HEIGHT.npy", allow_pickle=False))
            raise ValueError(f"{order} PLAIN.npy serialization differs")
    return result


def main():
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--" + key, required=True, type=Path)
    args = parser.parse_args()
    size = args.out.parent.name.split("_")[0]
    try:
        result = replay(args.root.resolve(), args.work, size)
    except Exception as exc:
        (args.out / "RESULT.txt").write_text(f"FAIL east_{size}: {type(exc).__name__} {exc}\n", encoding="utf-8")
        raise
    (args.out / "RESULT.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    (args.out / "RESULT.txt").write_text(
        f"PASS east_{size}: {result['cells']} cells, {result['declared_exits_reproduced']} exits. "
        f"Both orders and interrupted restart agree.\nPLAIN.npy {result['reproduced_npy_sha256']}\n",
        encoding="utf-8")


if __name__ == "__main__":
    main()

