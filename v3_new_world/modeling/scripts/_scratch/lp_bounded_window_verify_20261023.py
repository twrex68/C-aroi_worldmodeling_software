"""Independent saved-field readback for the 2026-10-23 LP bounded proof."""

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

import numpy as np


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("field_dir", type=Path)
    parser.add_argument("--group", type=int)
    parser.add_argument("--tile")
    parser.add_argument("--compare-first", type=Path)
    args = parser.parse_args()

    table_path = args.field_dir / "lp_uplift_table.json"
    field_path = args.field_dir / "lp_uplift_field.npz"
    table = json.loads(table_path.read_text(encoding="utf-8"))
    assert table["review_only"] is True
    assert table["terrain_complete"] is False
    reviews = (table["verified_native_windows"] if "verified_native_windows" in table
               else [table["verified_native_window"]])
    if args.group is not None or args.tile is not None:
        assert len(reviews) == 1 and args.group is not None and args.tile is not None
        assert reviews[0]["group_number"] == args.group
        assert reviews[0]["tile_id"] == args.tile
    field_hash = digest(field_path)
    for review in reviews:
        assert review["valid_only_for_exact_window"] is True
        assert review["field_bytes"] == field_path.stat().st_size
        assert review["field_sha256"] == field_hash
        y, x, height, width = review["window_yxhw"]
        assert height == 256 and width == 128
        if review["group_number"] == 53:
            assert [y, x, review["tile_id"]] == [1536, 4480, "tile_06_35"]
            assert [review["wet_cells"], review["island_cells"]] == [6877, 123]
        elif review["group_number"] == 68:
            assert [y, x, review["tile_id"]] == [2048, 3072, "tile_08_24"]
            assert [review["wet_cells"], review["bank_cells"]] == [423, 5461]
        else:
            raise AssertionError("unexpected source group")
    if args.compare_first is not None:
        old_table = json.loads((args.compare_first / "lp_uplift_table.json").read_text(encoding="utf-8"))
        old_review = old_table["verified_native_window"]
        assert old_review["group_number"] == reviews[0]["group_number"]
        assert old_review["tile_id"] == reviews[0]["tile_id"]
        assert old_review["selected_member_sha256"] == reviews[0]["selected_member_sha256"]
        assert digest(args.compare_first / "lp_uplift_field.npz") == old_review["field_sha256"]

    with zipfile.ZipFile(field_path) as archive:
        assert archive.testzip() is None
    expected = reviews[0]["selected_member_sha256"]
    with np.load(field_path, allow_pickle=False) as archive:
        assert set(archive.files) == set(expected)
        for name in sorted(expected):
            member = archive[name]
            assert member.shape == (7572, 8192), name
            for review in reviews:
                y, x, height, width = review["window_yxhw"]
                selected = np.ascontiguousarray(member[y:y + height, x:x + width])
                actual = hashlib.sha256(memoryview(selected).cast("B")).hexdigest()
                assert actual == review["selected_member_sha256"][name], name

    print(json.dumps({
        "schema": "lp-bounded-window-independent-field-check-v1",
        "status": "pass",
        "field_dir": str(args.field_dir),
        "windows": [{"group_number": r["group_number"], "tile_id": r["tile_id"],
                     "window_yxhw": r["window_yxhw"]} for r in reviews],
        "field_sha256": field_hash,
        "field_bytes": field_path.stat().st_size,
        "selected_fields_checked": len(expected),
        "prior_first_tile_matches": args.compare_first is not None,
        "zip_integrity": "pass",
    }, indent=2))


if __name__ == "__main__":
    main()
