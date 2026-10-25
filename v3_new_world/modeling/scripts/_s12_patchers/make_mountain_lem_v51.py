"""Allow only an exact, fully verified composite review crop in Stage D.

REUSE CHECK: searched the code inventory, Stage D v50's review-only guard,
Stage C v33, and source-support v13. V50 already owns the exact-window gate;
v13 already proves selected Carry tile bytes. Extend that guard without a new
driver, source importer, runner, or terrain equation.
"""

import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v50.py"
TARGET = HERE / "l3_mountain_lem_v51.py"
EXPECTED = "59ab110d7a242ca691c7f36fc314cde1d07fa93bf6a5d176b0cff7e90194bc13"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected Stage D v50 patch point: " + old[:80])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: Stage D v50 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body, "#!/usr/bin/env python3\n",
        "#!/usr/bin/env python3\n"
        "# REUSE CHECK: Searched code inventory, generation registry, scripts, and latest handoff.\n"
        "# Closest: Stage D v50 owns exact-window guards; Stage C v33 selects Carry tiles;\n"
        "# source-support v13 verifies tile bytes. This extends Stage D v50's guard only.\n")
    old = '''    if field_table_guard.get("review_only"):
        single = field_table_guard.get("verified_native_window")'''
    new = '''    if "verified_native_composite_window" in field_table_guard:
        crop = field_table_guard["verified_native_composite_window"]
        reviews = field_table_guard.get("verified_native_windows")
        if (field_table_guard.get("review_only") is not True
                or field_table_guard.get("terrain_complete") is not False
                or "verified_native_window" in field_table_guard
                or not isinstance(crop, dict)
                or not isinstance(reviews, list) or len(reviews) < 2
                or crop.get("valid_only_for_exact_window") is not True
                or a.window is None or list(a.window) != crop.get("window_yxhw")):
            raise SystemExit("REFUSED v51: composite review requires exact registered crop")
        try:
            cy, cx, ch, cw = map(int, crop["window_yxhw"])
            if (ch <= 0 or cw <= 0 or cy < 0 or cx < 0
                    or list(crop["window_yxhw"]) != [cy, cx, ch, cw]):
                raise ValueError("crop dimensions")
            expected_tiles = [dict(group_number=r["group_number"],
                                   tile_id=r["tile_id"],
                                   native_bbox=r["native_bbox"])
                              for r in reviews]
            if crop["source_tiles"] != expected_tiles:
                raise ValueError("source tile registry")
            hashes = {r["field_sha256"] for r in reviews}
            if (len(hashes) != 1 or not next(iter(hashes))
                    or crop["field_sha256"] != next(iter(hashes))
                    or any(r["valid_only_for_exact_window"] is not True for r in reviews)):
                raise ValueError("source field identity")
            coverage = np.zeros((ch, cw), dtype=np.bool_)
            for r in reviews:
                y0, y1, x0, x1 = map(int, r["native_bbox"])
                if (y0 < 0 or x0 < 0 or y1 <= y0 or x1 <= x0
                        or r["window_yxhw"] != [y0, x0, y1-y0, x1-x0]):
                    raise ValueError("tile bounds")
                iy0, iy1 = max(cy, y0), min(cy+ch, y1)
                ix0, ix1 = max(cx, x0), min(cx+cw, x1)
                if iy0 >= iy1 or ix0 >= ix1:
                    raise ValueError("tile misses crop")
                piece = coverage[iy0-cy:iy1-cy, ix0-cx:ix1-cx]
                if np.any(piece):
                    raise ValueError("overlapping source tile ownership")
                piece[:] = True
            if not np.all(coverage):
                raise ValueError("unverified crop gap")
        except (KeyError, TypeError, ValueError) as exc:
            raise SystemExit("REFUSED v51: malformed composite review contract") from exc
        import hashlib as _v51_hashlib
        _v51_digest = _v51_hashlib.sha256()
        with (Path(a.field) / f"{slug}_uplift_field.npz").open("rb") as _v51_stream:
            while _v51_chunk := _v51_stream.read(1 << 20):
                _v51_digest.update(_v51_chunk)
        if _v51_digest.hexdigest() != next(iter(hashes)):
            raise SystemExit("REFUSED v51: composite review field identity changed")
    elif field_table_guard.get("review_only"):
        single = field_table_guard.get("verified_native_window")'''
    body = replace_once(body, old, new)
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage D v51 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage D v51 temporary readback")
        os.replace(temporary, TARGET)


if __name__ == "__main__":
    main()
