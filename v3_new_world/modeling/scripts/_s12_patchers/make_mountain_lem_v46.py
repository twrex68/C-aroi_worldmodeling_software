"""Fail closed on review-only native source windows before driver growth.

REUSE CHECK: Stage D v45 already accepts a global --window and the exact
source class/physical channels. Stage C v30 marks its review-only overlay in
the ordinary field table. Extend this same driver line with a table/field
identity guard; no terrain math or default non-review path changes.
"""
import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v45.py"
TARGET = HERE / "l3_mountain_lem_v46.py"
EXPECTED = "48fc0c6bdd5b7947be9a8191f0ca48bceac1770910f645dbf7244f20530721bf"


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: driver v45 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    old = '''    slug, out = a.slug, Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    work = Path(a.work) if a.work else out.parent / f"_work_{out.name}"'''
    new = '''    slug, out = a.slug, Path(a.out)
    # v46: a review-only field is valid only on its exact global source tile.
    # Check before creating scratch or starting terrain work.
    field_table_path = Path(a.field) / f"{slug}_uplift_table.json"
    field_table_guard = json.loads(field_table_path.read_text(encoding="utf-8"))
    if field_table_guard.get("review_only"):
        review = field_table_guard.get("verified_native_window")
        if (not isinstance(review, dict) or not review.get("valid_only_for_exact_window")
                or a.window is None or list(a.window) != review.get("window_yxhw")):
            raise SystemExit("REFUSED v46: review-only field requires its exact global window")
        import hashlib as _v46_hashlib
        _v46_digest = _v46_hashlib.sha256()
        with (Path(a.field) / f"{slug}_uplift_field.npz").open("rb") as _v46_stream:
            while _v46_chunk := _v46_stream.read(1 << 20):
                _v46_digest.update(_v46_chunk)
        if _v46_digest.hexdigest() != review.get("field_sha256"):
            raise SystemExit("REFUSED v46: review-only field identity changed")
    elif "verified_native_window" in field_table_guard:
        raise SystemExit("REFUSED v46: malformed review-only field marker")
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    work = Path(a.work) if a.work else out.parent / f"_work_{out.name}"'''
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected driver guard patch point")
    body = body.replace(old, new, 1)
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: driver v46 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: driver v46 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: driver v46 final readback")
    print("driver v46 sha256", hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
