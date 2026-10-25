"""Parent-pinned H7 v4 source-footprint support guard.

REUSE CHECK: H7 v3 already validates saved inputs and clips exterior collars;
its local v50 depth measures remain useful. Extend that same assessor line to
mark a component touching the saved window edge and hold a clear local screen.
No terrain arrays, H13 method or depth equation change.
"""
import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "c1_s13_lone_h7_v3.py"
TARGET = HERE / "c1_s13_lone_h7_v4.py"
EXPECTED = "8fc842c4f18102e4dc5338fee62ce1b38fb64e1d15627a7efabbb7b0cd06156f"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected H7 v3 patch point")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: H7 v3 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, '''PARENT_V2_SHA256 = "ad816fb1b53f3d5daa66448765211ce84495dacb8d00b92f0f4302bb25ef1c67"
SCHEMA = "cearoi_h7_saved_shape_v3"''', '''PARENT_V2_SHA256 = "ad816fb1b53f3d5daa66448765211ce84495dacb8d00b92f0f4302bb25ef1c67"
PARENT_V3_SHA256 = "8fc842c4f18102e4dc5338fee62ce1b38fb64e1d15627a7efabbb7b0cd06156f"
SCHEMA = "cearoi_h7_saved_shape_v4"''')
    body = once(body, '''    if hashlib.sha256(Path(__file__).with_name("c1_s13_lone_h7_v2.py").read_bytes()).hexdigest() != PARENT_V2_SHA256:
        raise ValueError("H7 v2 parent changed; requalify v3")''', '''    if hashlib.sha256(Path(__file__).with_name("c1_s13_lone_h7_v2.py").read_bytes()).hexdigest() != PARENT_V2_SHA256:
        raise ValueError("H7 v2 parent changed; requalify v4")
    if hashlib.sha256(Path(__file__).with_name("c1_s13_lone_h7_v3.py").read_bytes()).hexdigest() != PARENT_V3_SHA256:
        raise ValueError("H7 v3 parent changed; requalify v4")''')
    body = once(body, '''    origin = base["window"][:2]
    timings = []
    for row in rows:
        cid = row["lone"]
        if cid not in chosen:
            row["morphology_status"] = "not_measured"
            continue''', '''    origin = base["window"][:2]
    timings = []
    clipped_ids = set()
    for row in rows:
        cid = row["lone"]
        sll = objects[cid - 1]
        touches = [edge for edge, yes in (
            ("top", sll[0].start == 0), ("bottom", sll[0].stop == z.shape[0]),
            ("left", sll[1].start == 0), ("right", sll[1].stop == z.shape[1])) if yes]
        row["footprint_support"] = {
            "status": "window_clipped" if touches else "contained_in_saved_window",
            "touches_window_edges": touches,
            "local_footprint_cells": int(row["px"]),
            "full_component_shape_status": "not_measured" if touches else "bounded_by_saved_class"}
        if touches and row["px"] >= LEM.LONE_SMALL_PX:
            clipped_ids.add(cid)
        if cid not in chosen:
            row["morphology_status"] = "not_measured"
            continue''')
    body = once(body, '''        sll = objects[cid - 1]
        row["physical_geometry"]''', '''        row["physical_geometry"]''')
    body = once(body, '''        row["morphology_status"] = "measured_not_classified"''', '''        row["morphology_status"] = "measured_window_partial" if touches else "measured_not_classified"''')
    body = once(body, '''    base["schema"] = SCHEMA
    base["parent_schema"] = PARENT.SCHEMA''', '''    base["schema"] = SCHEMA
    base["parent_schema"] = PARENT.SCHEMA
    base["parent_shape_status"] = base["shape_status"]
    if clipped_ids:
        base["shape_status"] = "hold"''')
    body = once(body, '''    base["scope"] = "v1 identity/depth screen plus local physical morphology diagnostics; no automatic natural/artificial label"''', '''    base["scope"] = "v1 local identity/depth screen plus physical diagnostics; edge-touching footprints held; no automatic natural/artificial label"''')
    body = once(body, '''    base["morphology_coverage"] = {"measured": len(chosen), "total": len(rows),
                                   "exterior_window_clipped": sum(''', '''    base["morphology_coverage"] = {"measured": len(chosen), "total": len(rows),
                                   "footprints_window_clipped": len(clipped_ids),
                                   "exterior_window_clipped": sum(''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: H7 v4 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: H7 v4 temporary readback")
        os.replace(temporary, TARGET)
    print(hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
