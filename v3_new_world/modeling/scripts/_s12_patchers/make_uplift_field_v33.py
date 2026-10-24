"""Select the v13 multi-window helper in the pinned Stage C producer.

The existing single-window, full-native and ordinary Stage C paths stay
unchanged. The new option is review-only and requires at least two exact tiles.

REUSE CHECK: searched the installed Stage C versions, source-support line and
code inventory. Closest assets are Stage C v32's exact single-window selector,
source support v12's one-tile builder and v9's full-native importer. Extend
Stage C v32 to select v13's multi-tile review builder; no second producer.
"""

import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_uplift_field_v32.py"
TARGET = HERE / "l3_uplift_field_v33.py"
EXPECTED = "34fdde1da139fe233debed21a8c545b0654f50507f72f93b24153aa0f0f5c4ca"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected Stage C v32 patch point: " + old[:60])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: Stage C v32 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body,
        "import l3_source_support_v12 as WINDOW_SOURCE",
        "import l3_source_support_v12 as WINDOW_SOURCE\nimport l3_source_support_v13 as MULTI_WINDOW_SOURCE")
    body = replace_once(body,
        '''    ap.add_argument("--verified-native-window", default=None, help="review-only verified GROUP:TILE window; requires source and base field")''',
        '''    ap.add_argument("--verified-native-window", default=None, help="review-only verified GROUP:TILE window; requires source and base field")
    ap.add_argument("--verified-native-windows", action="append", default=[], help="repeat GROUP:TILE for one shared review-only field; at least two disjoint tiles")''')
    body = replace_once(body,
        '''    if a.verified_native_window is not None and a.verified_native_source is None:
        raise SystemExit("REFUSED v30: review window needs verified native source")
    if a.verified_native_window is None and (a.base_field or a.base_field_sha256 or a.max_window_output_bytes is not None):
        raise SystemExit("REFUSED v30: review-window flags without selected window")''',
        '''    if a.verified_native_window is not None and a.verified_native_windows:
        raise SystemExit("REFUSED v33: choose single or multi review windows")
    has_window = a.verified_native_window is not None or bool(a.verified_native_windows)
    if has_window and a.verified_native_source is None:
        raise SystemExit("REFUSED v33: review windows need verified native source")
    if not has_window and (a.base_field or a.base_field_sha256 or a.max_window_output_bytes is not None):
        raise SystemExit("REFUSED v33: review-window flags without selected window")''')
    body = replace_once(body,
        '''                          "--verified-native-window", "--base-field", "--base-field-sha256",''',
        '''                          "--verified-native-window", "--verified-native-windows", "--base-field", "--base-field-sha256",''')
    marker = '''        if a.verified_native_window is not None:
            if (not a.base_field or not a.base_field_sha256'''
    new_branch = '''        if a.verified_native_windows:
            if (len(a.verified_native_windows) < 2 or not a.base_field
                    or not a.base_field_sha256
                    or a.max_window_output_bytes is None or a.max_window_output_bytes <= 0):
                raise SystemExit("REFUSED v33: multi-window field needs >=2 tiles, pinned base and output limit")
            base_dir = Path(a.base_field).resolve()
            base_npz = base_dir / f"{a.slug}_uplift_field.npz"
            base_table = base_dir / f"{a.slug}_uplift_table.json"
            if (not base_dir.is_relative_to(root) or not base_npz.is_file()
                    or not base_table.is_file()
                    or NATIVE_SOURCE._identity(base_npz) != a.base_field_sha256):
                raise SystemExit("REFUSED v33: base Stage C field identity")
            baseline = json.loads(base_table.read_text(encoding="utf-8"))
            if (baseline.get("inputs", {}).get("partition") != part_file.parent.name
                    or baseline.get("review_only_source_window")
                    or baseline.get("verified_native_window")
                    or baseline.get("verified_native_windows")):
                raise SystemExit("REFUSED v33: invalid multi-window base table")
            selections = []
            for selected in a.verified_native_windows:
                try:
                    group_text, tile_id = selected.split(":", 1)
                    group_number = int(group_text)
                    if group_number < 0 or not tile_id:
                        raise ValueError("invalid group or tile")
                except ValueError as exc:
                    raise SystemExit("REFUSED v33: expected GROUP:TILE") from exc
                selections.append((group_number, tile_id))
            work_windows = out.parent / f"_work_{out.name}_verified_windows"
            with np.load(part_file, allow_pickle=False) as partition:
                legacy_reference = np.load(ref_file, mmap_mode="r")
                multi_import = MULTI_WINDOW_SOURCE.assemble_verified_native_windows_field(
                    reader, cfg, partition, legacy_reference, base_npz, work_windows,
                    out / f"{a.slug}_uplift_field.npz", selections,
                    a.max_window_output_bytes)
            report = dict(producer=Path(__file__).name, slug=a.slug,
                          generation=out.name, date=str(date.today()),
                          inputs=dict(partition=part_file.parent.name,
                                      verified_native_profile=str(profile.relative_to(root)),
                                      verified_native_profile_sha256=NATIVE_SOURCE._identity(profile),
                                      base_field=str(base_npz.relative_to(root)),
                                      base_field_sha256=a.base_field_sha256),
                          verified_native_windows=multi_import["windows"],
                          verified_native_windows_summary={key: multi_import[key] for key in
                              ("schema", "field_sha256", "field_bytes", "seconds",
                               "source_pre_fit", "terrain_complete", "valid_only_for_registered_windows")},
                          source_pre_fit=True, review_only=True,
                          grown_raw_overlaid=False, whole_fits_complete=False,
                          terrain_complete=False)
            temporary = out / f"{a.slug}_uplift_table.json.tmp"
            with temporary.open("w", encoding="utf-8") as stream:
                json.dump(report, stream, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, out / f"{a.slug}_uplift_table.json")
            print("v33 verified native review windows:",
                  [(entry["group_number"], entry["tile_id"], entry["window_yxhw"])
                   for entry in multi_import["windows"]],
                  "field_bytes", multi_import["field_bytes"], flush=True)
            return
'''
    body = replace_once(body, marker, new_branch + marker)
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage C v33 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage C v33 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: Stage C v33 final readback")
    print("Stage C v33 sha256", hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
