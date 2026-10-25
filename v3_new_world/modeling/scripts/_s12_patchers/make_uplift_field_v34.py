"""Register a verified multi-tile subwindow in the installed Stage C line.

REUSE CHECK: searched the code inventory, source-support v13, Stage C v33,
and Stage D v50. Source-support v13 already assembles adjacent verified tiles
with durable readback; Stage C v33 already selects them. Extend that branch's
registration, rather than writing another source builder or producer.
"""

import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_uplift_field_v33.py"
TARGET = HERE / "l3_uplift_field_v34.py"
EXPECTED = "cd754b7796c71f67d1d8087b5495c8fad8b0c9b57f734d90ef09ea8d07d8c465"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected Stage C v33 patch point: " + old[:80])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: Stage C v33 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body, "#!/usr/bin/env python3\n",
        "#!/usr/bin/env python3\n"
        "# REUSE CHECK: Searched code inventory, generation registry, scripts, and latest handoff.\n"
        "# Closest: source-support v13 assembles verified Carry tiles; Stage C v33 selects them;\n"
        "# Stage D v50 guards review windows. This extends Stage C v33's registration only.\n")
    body = replace_once(body,
        '    ap.add_argument("--verified-native-windows", action="append", default=[], help="repeat GROUP:TILE for one shared review-only field; at least two disjoint tiles")',
        '    ap.add_argument("--verified-native-windows", action="append", default=[], help="repeat GROUP:TILE for one shared review-only field; at least two disjoint tiles")\n'
        '    ap.add_argument("--verified-native-crop", nargs=4, type=int, metavar=("Y", "X", "H", "W"), default=None, help="one review crop completely covered by selected verified tiles")')
    body = replace_once(body,
        '    if a.verified_native_window is not None and a.verified_native_windows:',
        '    if a.verified_native_crop is not None and not a.verified_native_windows:\n'
        '        raise SystemExit("REFUSED v34: crop requires multiple verified tiles")\n'
        '    if a.verified_native_window is not None and a.verified_native_windows:')
    body = replace_once(body,
        '"--verified-native-window", "--verified-native-windows", "--base-field", "--base-field-sha256",',
        '"--verified-native-window", "--verified-native-windows", "--verified-native-crop", "--base-field", "--base-field-sha256",')
    marker = '''            work_windows = out.parent / f"_work_{out.name}_verified_windows"
'''
    crop_check = '''            crop_record = None
            if a.verified_native_crop is not None:
                cy, cx, ch, cw = a.verified_native_crop
                shape_y, shape_x = map(int, cfg["native_shape_yx"])
                if (cy < 0 or cx < 0 or ch <= 0 or cw <= 0
                        or cy + ch > shape_y or cx + cw > shape_x):
                    raise SystemExit("REFUSED v34: crop outside native sheet")
                coverage = np.zeros((ch, cw), dtype=np.bool_)
                source_tiles = []
                for group_number, tile_id in selections:
                    _, box = reader.read(group_number, tile_id, [cfg["native_roles"]["class"]])
                    y0, y1, x0, x1 = box
                    iy0, iy1 = max(cy, y0), min(cy + ch, y1)
                    ix0, ix1 = max(cx, x0), min(cx + cw, x1)
                    if iy0 >= iy1 or ix0 >= ix1:
                        raise SystemExit("REFUSED v34: selected tile misses crop")
                    sub = coverage[iy0 - cy:iy1 - cy, ix0 - cx:ix1 - cx]
                    if np.any(sub):
                        raise SystemExit("REFUSED v34: overlapping crop ownership")
                    sub[:] = True
                    source_tiles.append(dict(group_number=group_number,
                                             tile_id=tile_id, native_bbox=list(box)))
                if not np.all(coverage):
                    raise SystemExit("REFUSED v34: unverified gap inside crop")
                crop_record = dict(window_yxhw=[cy, cx, ch, cw],
                                   source_tiles=source_tiles,
                                   valid_only_for_exact_window=True)
'''
    body = replace_once(body, marker, crop_check + marker)
    marker = '''            temporary = out / f"{a.slug}_uplift_table.json.tmp"
'''
    # This marker occurs in both single and multiple paths. Restrict the patch
    # to the report stanza introduced by v33's multi-window branch.
    before, after = body.split('''        if a.verified_native_windows:''', 1)
    multi, rest = after.split('''        if a.verified_native_window is not None:''', 1)
    multi = replace_once(multi, marker,
        '''            if crop_record is not None:
                crop_record["field_sha256"] = multi_import["field_sha256"]
                report["verified_native_composite_window"] = crop_record
''' + marker)
    body = before + '''        if a.verified_native_windows:''' + multi + '''        if a.verified_native_window is not None:''' + rest
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage C v34 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage C v34 temporary readback")
        os.replace(temporary, TARGET)


if __name__ == "__main__":
    main()
