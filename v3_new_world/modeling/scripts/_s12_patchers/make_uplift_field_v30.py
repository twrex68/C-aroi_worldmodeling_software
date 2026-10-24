"""Add the exact verified-source review-window branch to Stage C.

REUSE CHECK: the prior review-only builder used a superseded sampled pack;
Stage C v29 and source-support v9 already bind the approved native source.
The new branch uses v10's exact tile overlay, while the v29 full import and
default terrain body remain unchanged. This does not release the held runner.
"""
import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_uplift_field_v29.py"
TARGET = HERE / "l3_uplift_field_v30.py"
EXPECTED = "aa3ee96757900470e346edb3ef43baeac535d570c527017315615c7ab148fc2a"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected Stage C patch point: " + old[:60])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: Stage C v29 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, "import l3_source_support_v9 as NATIVE_SOURCE\n",
                "import l3_source_support_v9 as NATIVE_SOURCE\nimport l3_source_support_v10 as WINDOW_SOURCE\n")
    body = once(body,
        '    ap.add_argument("--verified-native-source", default=None, help="Exact verified native Stage C source contract; opt-in import, no regeneration")',
        '''    ap.add_argument("--verified-native-source", default=None, help="Exact verified native Stage C source contract; opt-in import, no regeneration")
    ap.add_argument("--verified-native-window", default=None, help="review-only verified GROUP:TILE window; requires source and base field")
    ap.add_argument("--base-field", default=None, help="previous full Stage C field for review-window context")
    ap.add_argument("--base-field-sha256", default=None, help="exact base NPZ digest for review-window context")
    ap.add_argument("--max-window-output-bytes", type=int, default=None, help="required output cap for a review-window field")''')
    body = once(body,
        '''    a = ap.parse_args()
    if a.verified_native_source is not None:''',
        '''    a = ap.parse_args()
    if a.verified_native_window is not None and a.verified_native_source is None:
        raise SystemExit("REFUSED v30: review window needs verified native source")
    if a.verified_native_window is None and (a.base_field or a.base_field_sha256 or a.max_window_output_bytes is not None):
        raise SystemExit("REFUSED v30: review-window flags without selected window")
    if a.verified_native_source is not None:''')
    body = once(body,
        '''        allowed_native = {"--slug", "--part", "--out", "--verified-native-source"}''',
        '''        allowed_native = {"--slug", "--part", "--out", "--verified-native-source",
                          "--verified-native-window", "--base-field", "--base-field-sha256",
                          "--max-window-output-bytes"}''')
    body = once(body,
        '''        work = out.parent / f"_work_{out.name}_verified_native"
        retained_retry = NATIVE_SOURCE.prepare_verified_native_retry(''',
        '''        if a.verified_native_window is not None:
            if (not a.base_field or not a.base_field_sha256
                    or a.max_window_output_bytes is None or a.max_window_output_bytes <= 0):
                raise SystemExit("REFUSED v30: window needs pinned base field and output limit")
            base_dir = Path(a.base_field).resolve()
            base_npz = base_dir / f"{a.slug}_uplift_field.npz"
            base_table = base_dir / f"{a.slug}_uplift_table.json"
            if (not base_dir.is_relative_to(root) or not base_npz.is_file()
                    or not base_table.is_file()
                    or NATIVE_SOURCE._identity(base_npz) != a.base_field_sha256):
                raise SystemExit("REFUSED v30: base Stage C field identity")
            baseline = json.loads(base_table.read_text(encoding="utf-8"))
            if (baseline.get("inputs", {}).get("partition") != part_file.parent.name
                    or baseline.get("review_only_source_window")
                    or baseline.get("verified_native_window")):
                raise SystemExit("REFUSED v30: invalid review-window base table")
            try:
                group_text, tile_id = a.verified_native_window.split(":", 1)
                group_number = int(group_text)
                if not tile_id:
                    raise ValueError("empty tile ID")
            except ValueError as exc:
                raise SystemExit("REFUSED v30: expected GROUP:TILE") from exc
            work_window = out.parent / f"_work_{out.name}_verified_window"
            with np.load(part_file, allow_pickle=False) as partition:
                legacy_reference = np.load(ref_file, mmap_mode="r")
                window_import = WINDOW_SOURCE.assemble_verified_native_window_field(
                    reader, cfg, partition, legacy_reference, base_npz, work_window,
                    out / f"{a.slug}_uplift_field.npz", group_number, tile_id,
                    a.max_window_output_bytes)
            report = dict(producer=Path(__file__).name, slug=a.slug,
                          generation=out.name, date=str(date.today()),
                          inputs=dict(partition=part_file.parent.name,
                                      verified_native_profile=str(profile.relative_to(root)),
                                      verified_native_profile_sha256=NATIVE_SOURCE._identity(profile),
                                      base_field=str(base_npz.relative_to(root)),
                                      base_field_sha256=a.base_field_sha256),
                          verified_native_window=window_import,
                          source_pre_fit=True, review_only=True,
                          grown_raw_overlaid=False, whole_fits_complete=False,
                          terrain_complete=False)
            temporary = out / f"{a.slug}_uplift_table.json.tmp"
            with temporary.open("w", encoding="utf-8") as stream:
                json.dump(report, stream, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, out / f"{a.slug}_uplift_table.json")
            print("v30 verified native review window:",
                  {key: window_import[key] for key in
                   ("group_number", "tile_id", "window_yxhw", "field_bytes")},
                  flush=True)
            return
        work = out.parent / f"_work_{out.name}_verified_native"
        retained_retry = NATIVE_SOURCE.prepare_verified_native_retry(''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage C v30 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage C v30 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: Stage C v30 final readback")
    print("Stage C v30 sha256", hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
