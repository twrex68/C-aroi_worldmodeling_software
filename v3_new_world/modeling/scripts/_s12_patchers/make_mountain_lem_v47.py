"""Repair native review-window boundary outlets and admit registered tile sets.

Pinned v46 is retained. Ordinary and full-sheet paths keep their original
numerical inputs; the outlet correction applies only to source-positive
bounded windows and refuses any island outlet already present in source.

REUSE CHECK: searched installed driver versions, code inventory and the saved
v46 failure. Closest assets are v46's exact-Carry guard, v45's carried-class
path and v43's S13 driver. Extend v46's bounded outlet assignment and field
registration rather than create a second terrain driver.
"""

import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v46.py"
TARGET = HERE / "l3_mountain_lem_v47.py"
EXPECTED = "1e548ac022f03dde17a13981f07e542e173f666d250824feffa1dd17f6fd5fac"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected driver v46 patch point: " + old[:60])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: driver v46 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    old_guard = '''    if field_table_guard.get("review_only"):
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
        raise SystemExit("REFUSED v46: malformed review-only field marker")'''
    new_guard = '''    if field_table_guard.get("review_only"):
        single = field_table_guard.get("verified_native_window")
        multiple = field_table_guard.get("verified_native_windows")
        if isinstance(single, dict) and multiple is None:
            reviews = [single]
        elif single is None and isinstance(multiple, list) and len(multiple) >= 2:
            reviews = multiple
        else:
            raise SystemExit("REFUSED v47: malformed review-only window registry")
        allowed = [r for r in reviews if isinstance(r, dict)
                   and r.get("valid_only_for_exact_window") is True
                   and a.window is not None and list(a.window) == r.get("window_yxhw")]
        if len(allowed) != 1 or any(not isinstance(r, dict)
                                    or r.get("valid_only_for_exact_window") is not True
                                    for r in reviews):
            raise SystemExit("REFUSED v47: review-only field requires one registered exact global window")
        hashes = {r.get("field_sha256") for r in reviews}
        if len(hashes) != 1 or not next(iter(hashes)):
            raise SystemExit("REFUSED v47: inconsistent review field identity")
        import hashlib as _v47_hashlib
        _v47_digest = _v47_hashlib.sha256()
        with (Path(a.field) / f"{slug}_uplift_field.npz").open("rb") as _v47_stream:
            while _v47_chunk := _v47_stream.read(1 << 20):
                _v47_digest.update(_v47_chunk)
        if _v47_digest.hexdigest() not in hashes:
            raise SystemExit("REFUSED v47: review-only field identity changed")
    elif "verified_native_window" in field_table_guard or "verified_native_windows" in field_table_guard:
        raise SystemExit("REFUSED v47: malformed review-only field marker")'''
    body = replace_once(body, old_guard, new_guard)
    body = replace_once(body,
        '''    fam = F["family"][sw]; prot = F["protect"][sw].copy(); outl = F["outlets"][sw].copy()''',
        '''    fam = F["family"][sw]; prot = F["protect"][sw].copy(); outl = F["outlets"][sw].copy()
    source_outlets_before_window_edge = outl.copy() if a.window else None''')
    body = replace_once(body,
        '''        depth_native = F["source_water_depth_m"][sw]
        if (cls.shape != zs.shape or wet_native.dtype != np.bool_''',
        '''        depth_native = F["source_water_depth_m"][sw]
        if a.window:
            # The saved source must contain no island outlet. Only then undo
            # the artificial all-edge outlet rule on protected island cells.
            if np.any(source_outlets_before_window_edge[island_native]):
                raise SystemExit("REFUSED v47: source island already marked as outlet")
            outl[island_native] = False
        if (cls.shape != zs.shape or wet_native.dtype != np.bool_''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: driver v47 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: driver v47 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: driver v47 final readback")
    print("driver v47 sha256", hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
